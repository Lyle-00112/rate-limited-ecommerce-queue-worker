"""Consume a small batch of order work at a fixed local pace."""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from infrai_queue import InfraiQueue


WORKERS = int(os.environ.get("ORDER_WORKERS", "2"))
SECONDS_PER_JOB = float(os.environ.get("SECONDS_PER_JOB", "0.5"))
QUEUE_NAME = os.environ.get("QUEUE_NAME", "ecommerce-orders")


def handle_order(payload: dict[str, Any]) -> None:
    """Run the local fulfillment step without logging customer data."""
    order_ref = payload.get("order_ref", "unknown")
    print(f"fulfilled order {order_ref}")


def process_message(client: InfraiQueue, queue: str, message: dict[str, Any]) -> None:
    handle_order(message["payload"])
    client.ack(queue, message["message_id"])
    time.sleep(SECONDS_PER_JOB)


def run_once(client: InfraiQueue, queue: str = QUEUE_NAME) -> int:
    batch = client.consume(queue, max_messages=WORKERS, visibility_timeout=60)
    messages = batch.get("messages", [])
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        list(pool.map(lambda message: process_message(client, queue, message), messages))
    return len(messages)


if __name__ == "__main__":
    client = InfraiQueue()
    sample = {"order_ref": os.environ.get("ORDER_REF", "order-1042")}
    client.publish(QUEUE_NAME, sample)
    count = run_once(client, QUEUE_NAME)
    print(json.dumps({"processed": count}))
