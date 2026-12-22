"""One shared request gate for paid Agnes 2.5 Flash traffic.

A call reserves a slot immediately before any POST or status-poll GET. Keeping both
methods on the same gate caps aggregate API traffic and honors Retry-After/capacity
cooldowns across the producer and poll workers.
"""
import threading
import time


class BudgetExhausted(RuntimeError):
    pass


class RequestGate:
    def __init__(self, minimum_interval=12.1, clock=None, sleep=None):
        if minimum_interval < 12.1:
            raise ValueError("Agnes requests must be spaced at least 12.1 seconds apart")
        self.interval = float(minimum_interval)
        self.clock = clock or time.monotonic
        self.sleep = sleep or time.sleep
        self._next_request = 0.0
        # 提交和查询分两条道：日额度用完后提交会被限到 5 分钟一次，不能把查询也一起堵住。
        self._blocked = {"create": 0.0, "poll": 0.0}
        self._lock = threading.Lock()

    def acquire(self, deadline=float("inf"), lane="create"):
        """Wait for and reserve one shared POST/GET request slot."""
        while True:
            with self._lock:
                now = self.clock()
                ready = max(self._blocked[lane], self._next_request)
                if now >= deadline or max(now, ready) >= deadline:
                    raise BudgetExhausted(
                        "Provider cooldown would exceed the generation budget; saved tasks can be resumed"
                    )
                delay = max(0.0, ready - now)
                if delay <= 0:
                    self._next_request = now + self.interval
                    return
            # Short sleeps let another worker extend the shared Retry-After cooldown.
            self.sleep(min(10.0, delay))

    def acquire_creation(self, deadline):
        """Compatibility alias; creates and polls reserve from the same request timeline."""
        self.acquire(deadline, "create")

    def wait_unblocked(self, deadline):
        """Compatibility callback for poll_task; reserve one GET on the shared timeline."""
        self.acquire(deadline, "poll")

    def defer(self, seconds, lane=None):
        """推迟一条道；不指定就两条一起推迟。"""
        with self._lock:
            until = self.clock() + max(0.0, float(seconds))
            for name in ([lane] if lane else list(self._blocked)):
                self._blocked[name] = max(self._blocked[name], until)
