# Load test of one container (Lab 3.4, Step 1)

Image `churn-api:local` (champion v2), one uvicorn process, Docker Desktop on Windows 11.
Locust, `loadtest/locustfile.py`, 20 s per level, batches of 1 to 20 customers.

| Users | Requests/s | p50 (ms) | p95 (ms) | p99 (ms) | Failures |
|---|---|---|---|---|---|
| 10 | 27.2 | 61 | 94 | 200 | 0 |
| 20 | 53.9 | 63 | 130 | 180 | 0 |
| 40 | 99.6 | 74 | 200 | 260 | 0 |
| 80 | 133.7 | 250 | 410 | 470 | 0 |
| 160 | 130.0 | 780 | 970 | 1 000 | 0 |

**Saturation point: about 130 requests/s, reached between 40 and 80 users.** Up to 40 users the
rate grows with the users (Little's law: N / (0.3 s + R)) and p95 stays at or below 200 ms.
Beyond, one CPU core is saturated (one Python process, GIL): the rate stays flat and every extra
user only adds queueing time, so p95 doubles at 80 users and reaches about 1 s at 160 users.
No request failed at any level. To serve more, add replicas before 40 users per container.
