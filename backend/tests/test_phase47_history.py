"""Temporary SQLite, capability boundaries, restart recovery and atomic failures."""
from contextlib import ExitStack, closing
import json
import os
from pathlib import Path
import socket
import sqlite3
import tempfile
import subprocess
import sys
from threading import Event, Thread
import unittest
from unittest.mock import patch
from uuid import uuid4

import test_chat_backend as fixtures
from conversation.contracts import ConversationError
from conversation.history_repository import ChatHistoryRepository
from conversation.store import ConversationStore, StoreLimits

ROOT = Path(__file__).resolve().parents[2]


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack(); self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(socket.socket, 'connect', side_effect=AssertionError('Network forbidden')))
        self.stack.enter_context(patch('socket.getaddrinfo', side_effect=AssertionError('DNS forbidden')))
        self.stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        self.stack.enter_context(patch.dict(os.environ, {'FLASK_HOST': '127.0.0.1', 'CHAT_LOCAL_DEMO': 'true'}))
        self.temp = self.stack.enter_context(tempfile.TemporaryDirectory(dir=ROOT / 'outputs'))
        self.path = Path(self.temp) / 'history.sqlite3'
        self.wall = [1700000000.0]
        self.base = fixtures.ChatBackendTests(); self.base.setUp()
        self.factory()
        created = self.client.post('/api/chat/workspaces', json={})
        self.assertEqual(created.status_code, 201, created.get_json())
        self.workspace = created.get_json()['payload']['workspace_token']
        self.headers = {'X-Workspace-Token': self.workspace}
        self.handle = self.new()
        self.revision = 0

    def factory(self):
        from app import create_app
        self.repo = ChatHistoryRepository(self.path, wall_clock=lambda: self.wall[0])
        self.app = create_app(chat_llm=self.base.llm, chat_coordinator=self.base.coordinator,
            chat_repository=self.repo, chat_store=ConversationStore(StoreLimits(idle_ttl=2, max_lifetime=10)))
        self.client = self.app.test_client()

    def new(self, headers=None, **body):
        response = self.client.post('/api/chat/conversations', json=body, headers=headers or self.headers)
        self.assertEqual(response.status_code, 201, response.get_json())
        return response.get_json()['payload']

    def send(self, message, *, mid=None, handle=None, revision=None, action=None):
        handle = handle or self.handle
        response = self.client.post('/api/chat', headers={**self.headers, 'X-Conversation-Token': handle['conversation_token']},
            json={'conversation_id': handle['conversation_id'], 'client_message_id': mid or str(uuid4()),
                  'expected_revision': self.revision if revision is None else revision,
                  **({'action': action} if action else {'message': message})})
        if response.status_code == 200 and handle is self.handle:
            self.revision = response.get_json()['payload']['revision']
        return response

    def details(self, handle=None):
        return self.client.get('/api/chat/conversations/' + (handle or self.handle)['conversation_id'], headers=self.headers)

    def test_F_restart_restores_messages_state_revision_and_followup(self):
        self.assertEqual(self.send('Một người 60 tuổi có nên đi khám tiểu đường không?').status_code, 200)
        self.factory()
        cid = self.handle['conversation_id']
        listing = self.client.get('/api/chat/conversations', headers=self.headers).get_json()['payload']['conversations']
        self.assertEqual(listing[0]['conversation_id'], cid)
        restored = self.client.post(f'/api/chat/conversations/{cid}/resume', json={}, headers=self.headers)
        self.assertEqual(restored.status_code, 200, restored.get_json())
        self.handle = restored.get_json()['payload']
        self.assertEqual(self.handle['patient_summary'], {'age': 60})
        self.assertEqual(len(self.handle['messages']), 2)
        p = self.send('Quay lại trường hợp lúc nãy.').get_json()['payload']
        self.assertEqual(p['patient_summary'], {'age': 60})
        self.assertEqual(p['revision'], 2)
        self.assertEqual(len(self.details().get_json()['payload']['messages']), 4)

    def test_G_multiple_conversations_are_isolated(self):
        self.send('Một người 60 tuổi có nên đi khám tiểu đường không?')
        first = self.handle
        second = self.new()
        response = self.send('Một người 25 tuổi có nên đi khám tiểu đường không?', handle=second, revision=0)
        self.assertEqual(response.get_json()['payload']['patient_summary'], {'age': 25})
        self.assertEqual(self.details(first).get_json()['payload']['patient_summary'], {'age': 60})
        self.assertEqual(self.details(second).get_json()['payload']['patient_summary'], {'age': 25})

    def test_H_list_rename_delete_and_ownership(self):
        self.assertEqual(self.client.get('/api/chat/conversations').status_code, 401)
        self.assertEqual(self.client.get('/api/chat/conversations/not-a-uuid', headers=self.headers).status_code, 400)
        self.assertEqual(self.client.get('/api/chat/conversations/' + str(uuid4()), headers=self.headers).status_code, 404)
        other = self.client.post('/api/chat/workspaces', json={}).get_json()['payload']['workspace_token']
        cid = self.handle['conversation_id']
        self.assertEqual(self.client.get(f'/api/chat/conversations/{cid}', headers={'X-Workspace-Token': other}).status_code, 404)
        p = self.send('HbA1c là gì?').get_json()['payload']
        self.assertEqual(p['revision'], 1)
        self.assertEqual(self.details().get_json()['payload']['title'], 'Ý nghĩa chỉ số HbA1c')
        renamed = self.client.patch(f'/api/chat/conversations/{cid}', headers=self.headers,
            json={'title': 'Kiến thức tổng hợp', 'expected_revision': 1})
        self.assertEqual(renamed.status_code, 200)
        deleted = self.client.delete(f'/api/chat/conversations/{cid}', headers=self.headers, json={'expected_revision': 1})
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.details().status_code, 404)
        self.assertEqual(self.client.post(f'/api/chat/conversations/{cid}/resume', headers=self.headers, json={}).status_code, 404)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM chat_messages').fetchone()[0], 0)
        self.handle, self.revision = self.new(), 0
        self.base.kg.mode = 'no_evidence'
        self.send('Insulin là gì?')
        self.assertEqual(self.details().get_json()['payload']['title'], 'Trao đổi kiến thức tiểu đường')

    def test_I_duplicate_conflict_and_atomic_failure(self):
        mid = str(uuid4())
        first = self.send('HbA1c là gì?', mid=mid)
        generated = len(self.base.transport.calls)
        replay = self.send('HbA1c là gì?', mid=mid, revision=0)
        self.assertEqual(len(self.base.transport.calls), generated)
        self.assertEqual(first.get_json(), replay.get_json())
        self.assertEqual(self.send('Nội dung khác', mid=mid, revision=0).status_code, 409)
        before = self.details().get_json()['payload']
        with patch.object(self.repo, 'check_capacity', side_effect=ConversationError('history_storage_unavailable')):
            failed = self.send('Tiểu đường là gì?')
            self.assertEqual(failed.status_code, 503)
        after = self.details().get_json()['payload']
        self.assertEqual(before['messages'], after['messages'])
        self.assertEqual(before['revision'], after['revision'])

    def test_idle_session_expiry_does_not_delete_history(self):
        self.send('Một người 60 tuổi có nên đi khám tiểu đường không?')
        self.wall[0] += 20
        self.assertEqual(self.send('Quay lại trường hợp lúc nãy.').status_code, 404)
        self.assertEqual(len(self.details().get_json()['payload']['messages']), 2)
        resumed = self.client.post(f"/api/chat/conversations/{self.handle['conversation_id']}/resume", headers=self.headers, json={})
        self.assertEqual(resumed.status_code, 200)
        self.assertNotEqual(resumed.get_json()['payload']['conversation_token'], self.handle['conversation_token'])

    def test_D_original_messages_persist_but_provider_privacy_and_capabilities_stay_separate(self):
        self.assertEqual(self.send('Thầy Quế năm nay 60 tuổi.').status_code, 200)
        before = self.details().get_json()['payload']['patient_summary']
        self.assertEqual(before, {'age': 60})
        sent_before = len(self.base.transport.calls)
        blocked = self.send('Bệnh nhân thật có email user@example.org và 0901234567, 70 tuổi.').get_json()['payload']
        self.assertIn('privacy_guard', blocked['warnings'])
        self.assertEqual(len(self.base.transport.calls), sent_before)
        after = self.details().get_json()['payload']
        self.assertEqual(after['patient_summary'], before)
        raw = self.path.read_bytes()
        with closing(sqlite3.connect(self.path)) as db:
            payload = '\n'.join(str(row) for table in ('chat_conversations', 'chat_messages', 'chat_receipts')
                for row in db.execute('SELECT * FROM ' + table))
        for local_text in ('Quế', 'user@example.org', '0901234567'):
            self.assertIn(local_text, payload)
        for forbidden in (self.workspace, self.handle['conversation_token']):
            self.assertNotIn(forbidden, payload)
            self.assertNotIn(forbidden.encode(), raw)

    def test_E_demo_default_authorization_is_not_explicit_consent(self):
        self.assertTrue(self.handle['external_processing'])
        store = self.app.extensions['chat_runtime']['history_store']
        state = store.snapshot(self.handle['conversation_id'], self.handle['conversation_token'], owner=self.repo.owner(self.workspace))
        self.assertIsNone(state.consent)
        self.assertIsNotNone(state.demo_authorization)
        p = self.send(None, action={'type': 'set_ai_mode', 'enabled': False}).get_json()['payload']
        self.assertFalse(p['ai_mode'])
        self.base.transport.calls.clear()
        p = self.send('HbA1c là gì?').get_json()['payload']
        self.assertEqual(self.base.transport.calls, [])
        self.assertIn('ai_disabled', p['warnings'])

    def test_J_confirmation_is_not_executable_after_restart(self):
        self.send(fixtures.FEATURE_TEXT)
        response = self.send('Phân tích nguy cơ từ dữ liệu giả lập này.').get_json()['payload']
        self.assertTrue(response['confirmation_required'])
        token = response['confirmation']['token']
        with closing(sqlite3.connect(self.path)) as db:
            self.assertNotIn(token, repr(list(db.execute('SELECT state FROM chat_conversations'))))
            self.assertNotIn(token, repr(list(db.execute('SELECT response FROM chat_receipts'))))
        self.factory()
        resumed = self.client.post(f"/api/chat/conversations/{self.handle['conversation_id']}/resume", headers=self.headers, json={}).get_json()['payload']
        self.handle = resumed
        result = self.send(None, action={'type': 'confirm_assessment', 'confirmation_token': token})
        self.assertEqual(result.status_code, 409)
        self.assertEqual(self.base.dl.calls, [])

    def test_loopback_and_origin_gate(self):
        self.assertEqual(self.client.get('/api/chat/conversations', headers={**self.headers, 'Origin': 'https://evil.example'}).status_code, 401)
        self.assertEqual(self.client.post('/api/chat/workspaces', headers={'Host': 'evil.example'}, json={}).status_code, 401)

    def test_unknown_migration_version_is_preserved(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('PRAGMA user_version=999')
            db.commit()
        self.assertEqual(self.client.get('/api/chat/conversations', headers=self.headers).status_code, 503)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0], 999)

    def test_E_non_synthetic_local_history_has_no_provider_permission_and_optout_respected(self):
        local = self.client.post('/api/chat/conversations', headers=self.headers, json={'synthetic_data_only': False})
        self.assertEqual(local.status_code, 201)
        self.assertFalse(local.get_json()['payload']['external_processing'])
        opted_out = self.new(external_llm_consent=False)
        self.assertFalse(opted_out['external_processing'])
        self.assertEqual(opted_out['authorization_source'], 'none')
        explicit_off = self.new(ai_mode=False, external_llm_consent=True, synthetic_data_only=True)
        self.assertFalse(explicit_off['external_processing'])
        self.assertFalse(explicit_off['ai_mode'])
        self.assertEqual(explicit_off['authorization_source'], 'none')

    def test_E_backend_disabled_cannot_be_overridden(self):
        from dataclasses import replace
        self.base.llm.settings = replace(self.base.llm.settings, enabled=False)
        self.handle = self.new(ai_mode=True)
        self.assertFalse(self.handle['external_processing'])
        self.base.transport.calls.clear()
        p = self.send('HbA1c là gì?').get_json()['payload']
        self.assertEqual(self.base.transport.calls, [])
        self.assertIn('not_configured', p['warnings'])

    def test_invalid_llm_configuration_does_not_crash_factory(self):
        from app import create_app
        with patch.dict(os.environ, {'LLM_ENABLED': 'invalid', 'GEMINI_API_KEY': 'SYNTHETIC_ONLY'}):
            app = create_app(chat_repository=self.repo)
        self.assertEqual(app.test_client().post('/api/chat/conversations', json={}).status_code, 503)

    def test_D_real_data_declaration_quarantines_followups_after_restore(self):
        self.send('Bệnh nhân thật có email user@example.org.')
        self.factory()
        self.handle = self.client.post(f"/api/chat/conversations/{self.handle['conversation_id']}/resume",
            headers=self.headers, json={}).get_json()['payload']
        self.assertFalse(self.handle['external_processing'])
        self.revision = self.handle['revision']
        self.base.transport.calls.clear()
        p = self.send('Người này 70 tuổi.').get_json()['payload']
        self.assertEqual(self.base.transport.calls, [])
        self.assertEqual(p['patient_summary'], {})
        self.assertIn('privacy_guard', p['warnings'])
        self.assertEqual(self.details().get_json()['payload']['messages'][-2]['text'], 'Người này 70 tuổi.')
        self.assertEqual(p['user_message_display'], 'Người này 70 tuổi.')

    def test_D_sensitive_identifier_forms_persist_locally_but_are_never_sent(self):
        for text, identifier in (('Email user@example.org', 'user@example.org'),
                ('Số điện thoại 0901234567', '0901234567'), ('Địa chỉ nhà 123 đường ABC', '123 đường ABC'),
                ('CCCD 123456789012', '123456789012'), ('Mã bệnh nhân BN12345', 'BN12345'), ('MRN-ABC123', 'MRN-ABC123')):
            with self.subTest(kind=text.split()[0]):
                self.handle = self.new(); self.revision = 0
                before = len(self.base.transport.calls)
                p = self.send(text).get_json()['payload']
                self.assertIn('privacy_guard', p['warnings'])
                self.assertEqual(len(self.base.transport.calls), before)
                self.assertEqual(self.details().get_json()['payload']['messages'][0]['text'], text)
                self.assertEqual(p['user_message_display'], text)
                self.assertNotIn(identifier, json.dumps(self.base.transport.calls, ensure_ascii=False))

    def test_J_correction_and_expiry_invalidate_runtime_confirmation(self):
        self.send(fixtures.FEATURE_TEXT)
        first = self.send('Phân tích nguy cơ từ dữ liệu giả lập này.').get_json()['payload']['confirmation']['token']
        corrected = self.send('Tuổi sửa lại là 55 tuổi.').get_json()['payload']
        second = corrected['confirmation']['token']
        self.assertNotEqual(first, second)
        self.assertEqual(self.send(None, action={'type': 'confirm_assessment', 'confirmation_token': first}).status_code, 409)
        active_store = self.app.extensions['chat_runtime']['history_store']
        original_clock = active_store._clock
        active_store._clock = lambda: original_clock() + 301
        self.assertEqual(self.send(None, action={'type': 'confirm_assessment', 'confirmation_token': second}).status_code, 409)
        self.assertEqual(self.base.dl.calls, [])

    def test_J_historical_assessment_restores_without_rerunning_dl(self):
        self.send(fixtures.FEATURE_TEXT)
        p = self.send('Phân tích nguy cơ từ dữ liệu giả lập này.').get_json()['payload']
        p = self.send(None, action={'type': 'confirm_assessment', 'confirmation_token': p['confirmation']['token']}).get_json()['payload']
        self.assertEqual(len(self.base.dl.calls), 1)
        self.assertIn('dl_prediction', p['agent_results'])
        self.factory()
        self.handle = self.client.post(f"/api/chat/conversations/{self.handle['conversation_id']}/resume",
            headers=self.headers, json={}).get_json()['payload']
        self.revision = self.handle['revision']
        self.assertEqual(len(self.base.dl.calls), 1)
        self.assertFalse(self.handle['messages'][-1]['payload']['confirmation_required'])
        self.send('HbA1c là gì?')
        self.assertEqual(len(self.base.dl.calls), 1)

    def test_quota_failure_does_not_delete_existing_history(self):
        self.send('HbA1c là gì?')
        before = self.details().get_json()['payload']
        self.repo.max_bytes = 1
        self.assertEqual(self.send('Tiểu đường là gì?').status_code, 429)
        after = self.details().get_json()['payload']
        self.assertEqual(before['messages'], after['messages'])
        self.assertEqual(before['revision'], after['revision'])

    def test_I_read_snapshot_keeps_messages_and_revision_consistent(self):
        self.send('HbA1c là gì?')
        original = self.repo.summary
        fired = []
        def commit_between_reads(row):
            if not fired:
                fired.append(True)
                self.assertEqual(self.send('Tiểu đường là gì?').status_code, 200)
            return original(row)
        with patch.object(self.repo, 'summary', side_effect=commit_between_reads):
            during = self.details().get_json()['payload']
        self.assertEqual(during['revision'], 1)
        self.assertEqual(len(during['messages']), 2)
        after = self.details().get_json()['payload']
        self.assertEqual(after['revision'], 2)
        self.assertEqual(len(after['messages']), 4)

    def test_migration_refuses_unrelated_database_without_changing_it(self):
        from hashlib import sha256
        path = Path(self.temp) / 'unrelated.sqlite3'
        with closing(sqlite3.connect(path)) as db:
            db.execute('CREATE TABLE audit_fixture (metadata TEXT)')
            db.execute("INSERT INTO audit_fixture VALUES ('metadata_only')")
            db.commit()
        before = sha256(path.read_bytes()).hexdigest()
        other = ChatHistoryRepository(path)
        with self.assertRaises(ConversationError) as caught:
            other.create_workspace()
        self.assertEqual(caught.exception.code, 'history_schema_unavailable')
        self.assertEqual(sha256(path.read_bytes()).hexdigest(), before)

    def test_F_separate_process_can_reopen_without_plaintext_server_tokens(self):
        self.send('Một người 60 tuổi có nên đi khám tiểu đường không?')
        code = """import json,sys,socket
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path.cwd()/'backend'))
with patch.object(socket.socket,'connect',side_effect=AssertionError('Network forbidden')):
 from conversation.history_repository import ChatHistoryRepository
 args=json.load(sys.stdin); repo=ChatHistoryRepository(args['path']); owner=repo.owner(args['workspace'])
 data=repo.details(args['cid'],owner)
 print(json.dumps({'age_preserved':data['patient_summary'].get('age')==60,'messages':len(data['messages']),'revision':data['revision']}))
"""
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, input=json.dumps({
            'path': str(self.path), 'workspace': self.workspace, 'cid': self.handle['conversation_id']}),
            text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'age_preserved': True, 'messages': 2, 'revision': 1})

    def test_I_process_crash_rolls_back_uncommitted_write(self):
        self.send('HbA1c là gì?')
        before = self.details().get_json()['payload']
        code = """import json,sqlite3,sys,os
args=json.load(sys.stdin); db=sqlite3.connect(args['path']); db.execute('BEGIN IMMEDIATE')
db.execute('INSERT INTO chat_messages VALUES (?,?,?,?,?,?,?)',('uncommitted',args['cid'],999,'user','UNCOMMITTED_SYNTHETIC',0,None))
os._exit(17)
"""
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, input=json.dumps({
            'path': str(self.path), 'cid': self.handle['conversation_id']}), text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 17)
        self.factory()
        after = self.details().get_json()['payload']
        self.assertEqual(before['messages'], after['messages'])
        self.assertEqual(before['revision'], after['revision'])

    def test_I_concurrent_turn_does_not_run_second_generation(self):
        entered, release = Event(), Event()
        original = self.base.transport.generate
        def blocked(*args, **kwargs):
            entered.set(); release.wait(4)
            return original(*args, **kwargs)
        result = []
        with patch.object(self.base.transport, 'generate', side_effect=blocked):
            thread = Thread(target=lambda: result.append(self.send('HbA1c là gì?')))
            thread.start()
            try:
                self.assertTrue(entered.wait(2))
                response = self.send('Tiểu đường là gì?', revision=0)
                self.assertEqual(response.status_code, 409)
            finally:
                release.set(); thread.join(5)
        self.assertEqual(result[0].status_code, 200)
        self.assertEqual(len(self.details().get_json()['payload']['messages']), 2)


if __name__ == '__main__':
    unittest.main()
