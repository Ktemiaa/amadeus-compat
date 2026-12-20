"""Amadeus Flight Offers Price, on Ktemia flight details.

Before:

    amadeus.shopping.flight_offers.pricing.post(flights[0])

After: re-read one itinerary from the same search with /flights/details
(one extra request). You get the current live price from every seller and a
booking link for each. It is NOT a guaranteed fare: the seller confirms the
price on its own site, and the link is valid for one hour.

    KTEMIA_API_KEY=... python3 flight_offers_price.py JFK LAX 2027-03-10

Docs: https://www.ktemia.com/docs/api/flights/details/
"""
import sys

from _ktemia import get, post


def main() -> None:
    origin, destination, date = (sys.argv[1:4] + [None] * 3)[:3]
    if not (origin and destination and date):
        sys.exit("usage: flight_offers_price.py ORIGIN DESTINATION YYYY-MM-DD")

    search = post("/flights/search", {
        "origin": origin, "destination": destination, "departureDate": date, "sortBy": "price",
    })
    token = search["searchToken"]  # valid for 1 hour; details needs it
    flight = get("/flights/results", token=token)["flights"][0]

    details = get("/flights/details", token=token, resultId=flight["id"])
    names = {code: info["name"] for code, info in (details.get("providers") or {}).items()}

    for option in details["bookingOptions"]:
        bags = option.get("bagFees") or {}
        checked = ((bags.get("checked") or {}).get("firstBag") or {}).get("status", "unknown")
        print(f"{names.get(option['providerCode'], option['providerCode']):<24} "
              f"{option['formattedTotalPrice']:>10}  first checked bag: {checked}")
        print(f"    book on the seller's site: {option['providerUrl']}")


if __name__ == "__main__":
    main()
