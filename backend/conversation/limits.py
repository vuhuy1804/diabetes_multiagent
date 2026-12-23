"""Quotas in-memory theo app, không persist dữ liệu hội thoại."""
from collections import deque
from threading import Lock
from time import monotonic
from conversation.contracts import ConversationError
from services.llm_service import TurnBudget, LLMError


class ChatLimits:
    def __init__(self, *, clock=monotonic, process_tokens=600000):
        self.clock, self.process_tokens = clock, process_tokens
        self._events, self._tokens, self._lock = {}, deque(), Lock()

    def take(self, key, maximum=30):
        now = self.clock()
        with self._lock:
            self._events = {k: q for k, q in self._events.items() if q and q[-1] > now - 900}
            queue = self._events.setdefault(key, deque())
            while queue and queue[0] <= now - 900:
                queue.popleft()
            if len(queue) >= maximum:
                raise ConversationError('chat_rate_limited')
            queue.append(now)

    def budget(self, settings):
        pool = self
        class SharedBudget(TurnBudget):
            def reserve(self, inputs, outputs):
                super().reserve(inputs, outputs)
                with pool._lock:
                    now = pool.clock()
                    while pool._tokens and pool._tokens[0][0] <= now - 3600:
                        pool._tokens.popleft()
                    if sum(value for _, value in pool._tokens) + inputs + outputs > pool.process_tokens:
                        self.blocked = True
                        raise LLMError('token_budget_exceeded')
                    pool._tokens.append((now, inputs + outputs))
        return SharedBudget(settings.max_calls_per_turn, settings.max_input_tokens, settings.max_output_tokens)
