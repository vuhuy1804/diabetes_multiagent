"""Revision contract: local originals are immutable; provider data stays sanitized."""
from contextlib import closing
from dataclasses import asdict
import json
import sqlite3
import unittest

from conversation.context_builder import ContextBuilder
from test_chat_context import SCHEMA
import test_phase47_history as history_fixtures
from test_predeployment_hotfix import LECTURER


def sql_originals(history, cid=None):
    cid = cid or history.handle['conversation_id']
    with closing(sqlite3.connect(history.path)) as db:
        rows = db.execute("SELECT id,position,text FROM chat_messages WHERE conversation=? AND role='user' ORDER BY position", (cid,)).fetchall()
        state = json.loads(db.execute('SELECT state FROM chat_conversations WHERE id=?', (cid,)).fetchone()[0])
        return {'schema_version': db.execute('PRAGMA user_version').fetchone()[0],
                'rows': [{'id': row[0], 'position': row[1], 'text': row[2]} for row in rows],
                'state_user_history': [item['text'] for item in state['history'] if item['role'] == 'user']}


class OriginalMessagesTests(unittest.TestCase):
    def setUp(self):
        self.h = history_fixtures.HistoryTests(); self.h.setUp(); self.addCleanup(self.h.doCleanups)

    def resume(self):
        h = self.h
        response = h.client.post('/api/chat/conversations/' + h.handle['conversation_id'] + '/resume', json={}, headers=h.headers)
        self.assertEqual(response.status_code, 200, response.get_json())
        h.handle = response.get_json()['payload']
        h.revision = h.handle['revision']
        return h.handle

    def assert_originals(self, expected):
        h = self.h
        response = h.client.get('/api/chat/conversations/' + h.handle['conversation_id'] + '/messages', headers=h.headers)
        self.assertEqual(response.status_code, 200)
        api = [m['text'] for m in response.get_json()['payload']['messages'] if m['role'] == 'user']
        self.assertEqual(api, expected)
        persisted = sql_originals(h)
        self.assertEqual([row['text'] for row in persisted['rows']], expected)
        # State history is a bounded active-subject context window; the local
        # chat_messages table/API is the complete immutable transcript.
        for text in persisted['state_user_history']:
            self.assertIn(text, expected)
        self.assertEqual(persisted['schema_version'], 1)

    def test_lecturer_persists_exactly_across_restart_resume_rename_and_followup(self):
        h = self.h; replies = []
        for text in LECTURER[:3]:
            response = h.send(text); self.assertEqual(response.status_code, 200)
            p = response.get_json()['payload']; replies.append(p)
            self.assertEqual(p['user_message_display'], text)
            self.assertNotIn('Subject_', p['answer'])
        self.assertEqual(len({p['subject_id'] for p in replies}), 1)
        self.assertEqual(replies[-1]['patient_summary']['age'], 60)
        self.assertNotIn('có triệu chứng gì', replies[1]['answer'])
        self.assert_originals(LECTURER[:3])
        cid = h.handle['conversation_id']; h.factory(); self.resume()
        self.assertEqual(h.handle['subject_id'], replies[0]['subject_id'])
        self.assertEqual(h.handle['patient_summary']['age'], 60)
        renamed = h.client.patch('/api/chat/conversations/' + cid, headers=h.headers,
                                 json={'title': 'Hội thoại kiểm thử', 'expected_revision': h.revision})
        self.assertEqual(renamed.status_code, 200)
        self.resume(); self.assert_originals(LECTURER[:3])
        p = h.send(LECTURER[3]).get_json()['payload']
        self.assertEqual(p['subject_id'], replies[0]['subject_id'])

    def test_exact_unicode_punctuation_multiline_and_valid_whitespace(self):
        expected = ['  Thầy Quế 60 tuổi.  ', '\nThầy Quế: Chưa có triệu chứng!\n  Dòng thứ hai?\t ',
                    'Cô Lân 40 tuổi; dấu câu: “Có thể?”', '  Dấu tổ hợp e\u0301 và dòng CRLF\r\n\t nguyên văn.  ']
        for text in expected:
            response = self.h.send(text); self.assertEqual(response.status_code, 200, response.get_json())
            self.assertEqual(response.get_json()['payload']['user_message_display'], text)
        self.assert_originals(expected)
        self.h.factory(); self.resume(); self.assert_originals(expected)

    def test_multiple_named_subjects_and_conversations_keep_originals_isolated(self):
        h = self.h; teacher = LECTURER[1]; other = 'Cô Lan 40 tuổi, hay khát nước.'
        a = h.send(teacher).get_json()['payload']; b = h.send(other).get_json()['payload']
        c = h.send(LECTURER[2]).get_json()['payload']
        self.assertNotEqual(a['subject_id'], b['subject_id']); self.assertEqual(a['subject_id'], c['subject_id'])
        self.assertEqual(c['subject_label'], 'Thầy Quế'); self.assertEqual(c['patient_summary']['age'], 60)
        self.assert_originals([teacher, other, LECTURER[2]])
        first = h.handle; second = h.new(); h.send('Cô Mai 35 tuổi.', handle=second, revision=0)
        h.handle = second; self.resume(); self.assert_originals(['Cô Mai 35 tuổi.'])
        h.handle = first; self.resume(); self.assert_originals([teacher, other, LECTURER[2]])

    def test_raw_history_labels_never_cross_provider_boundary_even_for_direct_builder(self):
        h = self.h; h.send(LECTURER[0]); h.send(LECTURER[1]); h.send(LECTURER[2])
        store = h.app.extensions['chat_runtime']['history_store']
        state = store.snapshot(h.handle['conversation_id'], h.handle['conversation_token'], owner=h.repo.owner(h.workspace))
        before = asdict(state)
        # Direct builder callers cannot accidentally forward newly verbatim history.
        built = ContextBuilder().build(state, LECTURER[1], SCHEMA, intent='PROVIDE_INFORMATION')
        self.assertEqual(asdict(state), before)
        for serialized in (built.request.data, json.dumps(h.base.transport.calls, ensure_ascii=False)):
            self.assertNotIn('Quế', serialized)
            self.assertNotIn('subject_display_labels', serialized)
            self.assertNotIn('subject_aliases', serialized)
            self.assertIn('Subject_1', serialized)
        self.assert_originals(LECTURER[:3])

    def test_private_or_real_data_is_local_only_and_hold_survives_restore(self):
        h = self.h; h.send(LECTURER[0]); previous = len(h.base.transport.calls)
        restricted = 'Bệnh nhân thật có email synthetic@example.org và 0901234567.'
        p = h.send(restricted).get_json()['payload']
        self.assertEqual(p['user_message_display'], restricted); self.assertIn('privacy_guard', p['warnings'])
        self.assertEqual(len(h.base.transport.calls), previous)
        self.assertIsNone(p['subject_label'])
        self.assert_originals([LECTURER[0], restricted])
        h.factory(); self.resume(); h.send('Thầy Quế 60 tuổi, chưa có triệu chứng.')
        self.assertEqual(len(h.base.transport.calls), previous)
        self.assert_originals([LECTURER[0], restricted, LECTURER[1]])

    def test_legacy_alias_text_is_readable_without_inventing_names(self):
        h = self.h; legacy = 'Subject_1 có nên đi khám tiểu đường không?'
        h.send(legacy)
        # Simulate additive-field absence in a temporary legacy state only.
        with closing(sqlite3.connect(h.path)) as db:
            raw = json.loads(db.execute('SELECT state FROM chat_conversations WHERE id=?', (h.handle['conversation_id'],)).fetchone()[0])
            raw.pop('subject_display_labels', None)
            db.execute('UPDATE chat_conversations SET state=? WHERE id=?', (json.dumps(raw), h.handle['conversation_id']))
            db.commit()
        h.factory(); restored = self.resume(); self.assert_originals([legacy])
        self.assertNotIn('Quế', json.dumps(restored, ensure_ascii=False))

    def test_whitespace_only_and_oversize_input_rejected_without_rewriting(self):
        for text in (' \n\t ', ' ' * 2000 + 'X'):
            response = self.h.send(text)
            self.assertEqual(response.status_code, 400)
        self.assert_originals([])

    def test_provider_internal_alias_is_filtered_instead_of_rewritten_in_medical_text(self):
        h = self.h
        h.base.transport.override = {'segments': [{'kind': 'general', 'text': 'Subject_1 muốn hỏi gì?', 'support_ids': []}]}
        p = h.send(LECTURER[0]).get_json()['payload']
        self.assertNotIn('Subject_', p['answer']); self.assertEqual(p['subject_label'], 'Thầy Quế')
        self.assert_originals([LECTURER[0]])

    def test_local_storage_does_not_require_synthetic_assertion_or_grant_provider_access(self):
        h = self.h
        h.handle = h.new(synthetic_data_only=False, external_llm_consent=True, ai_mode=True)
        h.revision = 0
        self.assertFalse(h.handle['external_processing'])
        self.assertFalse(h.handle['ai_mode'])
        previous = len(h.base.transport.calls)
        h.send(LECTURER[0]); self.assert_originals([LECTURER[0]])
        p = h.send(None, action={'type': 'set_ai_mode', 'enabled': True}).get_json()['payload']
        self.assertFalse(p['ai_mode'])
        p = h.send(None, action={'type': 'set_external_llm_consent', 'granted': True, 'synthetic_data_only': True}).get_json()['payload']
        self.assertFalse(p['ai_mode'])
        h.send(LECTURER[1]); self.assertEqual(len(h.base.transport.calls), previous)
