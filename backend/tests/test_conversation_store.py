"""Offline tests: transactions, lifecycle, limits và subject isolation."""
import sys
import unittest
from dataclasses import asdict
from pathlib import Path
from threading import Event, Thread
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conversation.contracts import ConversationError
from conversation.store import ConversationStore, StoreLimits, json_bytes


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class ConversationStoreTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.store = ConversationStore(clock=self.clock)
        self.handle = self.store.create()

    def turn(self, *, handle=None, mid=None, revision=None, request=None, operation=None):
        h = handle or self.handle
        rev = self.store.snapshot(h.conversation_id, h.token).revision if revision is None else revision
        return self.store.execute(h.conversation_id, h.token,
            client_message_id=mid or str(uuid4()), expected_revision=rev,
            request=request or {'message': 'Xin chào'},
            operation=operation or (lambda state: {'answer': 'Chào bạn'}))

    def assert_code(self, code, operation):
        with self.assertRaises(ConversationError) as caught:
            operation()
        self.assertEqual(caught.exception.code, code)

    def test_create_reset_and_no_token_leak_in_repr(self):
        h = self.handle
        self.assertNotIn(h.token, repr(h))
        self.store.reset(h.conversation_id, h.token, 0)
        self.assert_code('conversation_unavailable', lambda: self.store.snapshot(h.conversation_id, h.token))

    def test_snapshot_and_return_values_are_detached(self):
        state = self.store.snapshot(self.handle.conversation_id, self.handle.token)
        state.patient.features['age'] = 91
        response = self.turn()
        response.response['answer'] = 'modified'
        actual = self.store.snapshot(self.handle.conversation_id, self.handle.token)
        self.assertEqual(actual.patient.features, {})
        self.assertEqual(actual.history[-1].text, 'Chào bạn')

    def test_two_conversations_isolated_and_wrong_token_rejected(self):
        other = self.store.create()
        self.turn()
        self.assertEqual(self.store.snapshot(other.conversation_id, other.token).history, [])
        self.assert_code('conversation_unavailable', lambda: self.store.snapshot(
            self.handle.conversation_id, other.token))

    def test_revision_conflict_prevents_operation(self):
        self.turn()
        calls = []
        self.assert_code('revision_conflict', lambda: self.turn(
            revision=0, operation=lambda state: calls.append(1)))
        self.assertEqual(calls, [])

    def test_idempotent_replay_precedes_revision_check(self):
        mid = str(uuid4())
        first = self.turn(mid=mid, revision=0)
        replay = self.turn(mid=mid, revision=0, operation=lambda _: self.fail('executed twice'))
        self.assertTrue(replay.replayed)
        self.assertEqual(first.response, replay.response)
        self.assertEqual(replay.revision, 1)
        self.assertEqual(len(self.store.snapshot(self.handle.conversation_id, self.handle.token).history), 2)
        self.assert_code('duplicate_message_conflict', lambda: self.turn(
            mid=mid, request={'message': 'different'}))

    def test_action_identity_ignores_json_key_order(self):
        mid = str(uuid4())
        self.turn(mid=mid, request={'action': {'name': 'confirm', 'token': 'demo'}})
        replay = self.turn(mid=mid.upper(), revision=0,
                           request={'action': {'token': 'demo', 'name': 'confirm'}})
        self.assertTrue(replay.replayed)

    def test_rollback_after_exception_sanitizes_error(self):
        secret = 'SENSITIVE_USER_VALUE'
        def fail(state):
            state.patient.features['age'] = 50
            raise RuntimeError(secret)
        self.assert_code('turn_execution_error', lambda: self.turn(operation=fail))
        state = self.store.snapshot(self.handle.conversation_id, self.handle.token)
        self.assertEqual((state.revision, state.patient.features, state.history), (0, {}, []))

    def test_idle_ttl_and_expired_capacity_reclaimed(self):
        self.clock.now = 1800
        self.assertEqual(self.store.cleanup(), 1)
        self.assert_code('conversation_unavailable', lambda: self.turn(revision=0))
        self.assertIsNotNone(self.store.create())

    def test_hard_lifetime_even_with_recent_turns(self):
        for current in range(1000, 7001, 1000):
            self.clock.now = current
            self.turn()
        self.clock.now = 7200
        self.assert_code('conversation_unavailable', lambda: self.turn(revision=7))

    def test_expiry_during_operation_cannot_resurrect_state(self):
        def expired(state):
            self.clock.now = 1800
            return {'answer': 'too late'}
        self.assert_code('conversation_unavailable', lambda: self.turn(operation=expired))

    def test_conversation_capacity(self):
        store = ConversationStore(StoreLimits(max_conversations=1))
        store.create()
        self.assert_code('capacity_exceeded', store.create)

    def test_history_eviction_retains_duplicate_receipt(self):
        self.store = ConversationStore(StoreLimits(history_turns=1), clock=self.clock)
        self.handle = self.store.create()
        mid = str(uuid4())
        self.turn(mid=mid)
        self.turn()
        state = self.store.snapshot(self.handle.conversation_id, self.handle.token)
        self.assertTrue(state.history_truncated)
        self.assertEqual(len(state.history), 2)
        self.assert_code('duplicate_response_expired', lambda: self.turn(mid=mid))

    def test_state_byte_limit_atomic(self):
        self.store = ConversationStore(StoreLimits(max_state_bytes=2000))
        self.handle = self.store.create()
        self.assert_code('state_too_large', lambda: self.turn(operation=lambda _: {'answer': 'x' * 3000}))
        self.assertEqual(self.store.snapshot(self.handle.conversation_id, self.handle.token).revision, 0)

    def test_store_bytes_limit(self):
        base = len(json_bytes(asdict(self.store.snapshot(self.handle.conversation_id, self.handle.token))))
        small = ConversationStore(StoreLimits(max_store_bytes=base + 100))
        small.create()
        self.assert_code('capacity_exceeded', small.create)

    def test_max_turn_count_and_invalid_requests(self):
        self.store = ConversationStore(StoreLimits(max_turns=1))
        self.handle = self.store.create()
        self.turn()
        self.assert_code('conversation_turn_limit', lambda: self.turn())
        self.assert_code('invalid_turn_request', lambda: self.turn(request={'message': 'x', 'prediction': 1}))
        self.assert_code('invalid_store_limits', lambda: StoreLimits(idle_ttl=True))
        self.assert_code('invalid_store_limits', lambda: StoreLimits.from_env({'CHAT_MAX_TURNS': 'secret'}))

    def test_busy_conversation_does_not_block_other_or_reset(self):
        started, release = Event(), Event()
        results, failures = [], []
        h = self.handle
        def work(state):
            started.set()
            if not release.wait(3):
                raise RuntimeError('test barrier timed out')
            return {'answer': 'done'}
        def run():
            try:
                results.append(self.turn(revision=0, operation=work))
            except Exception as exc:
                failures.append(exc)
        thread = Thread(target=run)
        thread.start()
        try:
            self.assertTrue(started.wait(2))
            self.assert_code('conversation_busy', lambda: self.turn(revision=0))
            self.assert_code('conversation_busy', lambda: self.store.reset(h.conversation_id, h.token, 0))
            other = self.store.create()
            self.turn(handle=other, revision=0)
        finally:
            release.set()
            thread.join(4)
        self.assertFalse(thread.is_alive())
        self.assertEqual(failures, [])
        self.assertEqual(len(results), 1)


if __name__ == '__main__':
    unittest.main()
