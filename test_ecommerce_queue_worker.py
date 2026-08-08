import unittest
from unittest.mock import patch

from ecommerce_queue_worker import run_once


class FakeQueue:
    def __init__(self) -> None:
        self.acked: list[str] = []

    def consume(self, queue: str, max_messages: int, visibility_timeout: int) -> dict:
        self.request = (queue, max_messages, visibility_timeout)
        return {"messages": [{"message_id": "m-1", "payload": {"order_ref": "o-1"}}]}

    def ack(self, queue: str, message_id: str) -> dict:
        self.acked.append((queue, message_id))
        return {}


class WorkerTest(unittest.TestCase):
    @patch("ecommerce_queue_worker.time.sleep")
    def test_worker_consumes_and_acknowledges(self, _sleep: object) -> None:
        client = FakeQueue()
        self.assertEqual(run_once(client, "orders"), 1)
        self.assertEqual(client.request, ("orders", 2, 60))
        self.assertEqual(client.acked, [("orders", "m-1")])


if __name__ == "__main__":
    unittest.main()
