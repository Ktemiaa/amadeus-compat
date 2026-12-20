"""Check your plan and remaining quota. Free: GET /key is not metered.

    KTEMIA_API_KEY=... python3 key_status.py

Docs: https://www.ktemia.com/docs/api/key/
"""
from _ktemia import get


def main() -> None:
    status = get("/key")
    plan, usage = status["plan"], status["usage"]
    print(f"plan {plan['name']}: {usage['used']} of {plan['monthlyQuota']} requests used "
          f"in {usage['month']}, {usage['remaining']} left, resets {usage['resetsAt']}")
    print(f"rate limit {plan['requestsPerSecond']}/s, {plan['maxConcurrent']} at a time")


if __name__ == "__main__":
    main()
