"""Small Infrai queue client for a privacy-conscious order worker."""
import os
import time
import uuid
from typing import Any

import requests


BASE_URL = "https://api.infrai.cc"


class InfraiQueue:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def _post(self, path: str, payload: dict[str, Any], write: bool = False) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        if write:
            headers["Idempotency-Key"] = str(uuid.uuid4())
        for attempt in range(4):
            response = requests.request(
                method="POST", url=f"{BASE_URL}{path}", json=payload,
                headers=headers, timeout=30,
            )
            if response.status_code == 429 and attempt < 3:
                delay = float(response.headers.get("Retry-After", 2 ** attempt))
                time.sleep(delay)
                continue
            response.raise_for_status()
            body = response.json()
            if not body.get("ok"):
                raise RuntimeError(str(body.get("error")))
            return body.get("data", {})
        raise RuntimeError("rate limit retry attempts exhausted")

    def publish(self, queue: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._post(
            "/v1/queue/publish", {"queue": queue, "payload": payload}, write=True,
        )

    def consume(
        self, queue: str, max_messages: int, visibility_timeout: int,
    ) -> dict[str, Any]:
        return self._post(
            "/v1/queue/consume",
            {
                "queue": queue,
                "max_messages": max_messages,
                "visibility_timeout": visibility_timeout,
            },
        )

    def ack(self, queue: str, message_id: str) -> dict[str, Any]:
        return self._post(
            "/v1/queue/ack", {"queue": queue, "message_id": message_id}, write=True,
        )
