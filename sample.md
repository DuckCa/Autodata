# Retry Logic with Exponential Backoff

## Purpose
This module handles retrying failed HTTP requests to external APIs.
Designed for environments with strict rate limits (100 req/min)
and an SLA requiring 99.9% success rate.

## Context & Constraints
- External API returns HTTP 429 when rate limit is exceeded,
  with no Retry-After header
- The system runs 50 concurrent worker threads; if all retry
  simultaneously, it creates a thundering herd
- Maximum timeout for a single request chain is 30 seconds
- Constraint: cannot use existing retry libraries because
  custom logic is required per error code

## Design Details
Uses exponential backoff with random jitter:

  wait = min(cap, base * 2^attempt) + random(0, 1)

- base = 0.5s, cap = 10s, max_attempts = 4
- Retry only on: 429, 500, 502, 503, 504
- Do not retry on: 400, 401, 403, 404 (client errors)
- Each attempt is logged with a correlation_id for tracing

## Design Decisions
**Why exponential instead of fixed interval?**
Fixed interval with 50 workers creates a synchronized spike
after each interval. Exponential + jitter spreads retries
over time, reducing peak load by 73% in internal stress tests.

**Why cap at 10s instead of a larger value?**
30s timeout budget / 4 attempts = ~7.5s per attempt.
A 10s cap keeps the total time under the timeout threshold
even in the worst case (all 4 attempts fail).

**Why not use the tenacity/backoff library?**
We need to track retry counts per endpoint to emit metrics
to Prometheus. Existing libraries do not expose hooks
granular enough for this use case.

## Usage Example
```python
result = retry_request(
    fn=lambda: api_client.post("/ingest", data=payload),
    retry_on=[429, 500, 502, 503, 504],
    max_attempts=4,
    correlation_id=request_id
)
```

## Edge Cases
- If attempt 4 still fails: raise RetryExhausted with the full
  attempt history so the caller can decide how to proceed
- If the server returns 429 with a Retry-After header (rare):
  override the backoff time with the header value
- Circuit breaking is handled separately outside this module —
  the caller is responsible for wrapping at a higher layer