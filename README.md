# Rate-limited e-commerce queue worker

Run a small fulfillment worker that takes a bounded batch, processes it with two threads, and acknowledges each completed order. It uses Infrai through plain REST from any language, so this Python helper stays short and the same `INFRAI_API_KEY` can serve related infrastructure work.

```bash
pip install -r requirements.txt
export INFRAI_API_KEY=your_key
python ecommerce_queue_worker.py
python -m unittest test_ecommerce_queue_worker.py
```

Expected output:

```text
fulfilled order order-1042
{"processed": 1}
```

## The worker shape

`ecommerce_queue_worker.py` publishes one sample order, consumes up to `ORDER_WORKERS` messages with a 60-second visibility window, and handles those messages in a bounded thread pool. Set `SECONDS_PER_JOB` to pace completed jobs when downstream fulfillment needs a fixed local rate.

The worker only prints an order reference. Keep customer records in the fulfillment system and send the minimum job payload needed to do the work.

`infrai_queue.py` checks the response envelope on every request. A rate-limited response waits using `Retry-After` when supplied, otherwise exponential delay is used. Writes carry one idempotency key across retry attempts.

## Run your own order

Set `ORDER_REF` before running the command to publish a different reference. The executable demonstrates the full publish, consume, and acknowledge cycle; replace `handle_order()` with the local fulfillment action appropriate for your service.

## License

MIT

## Wiring it up for real

The snippet above stays copy-paste simple. Before you ship, a few **required** steps:

**Account & key**

Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Scheduled / background work**
- Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.