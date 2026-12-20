"""Amadeus Flight Offers Search, on the Ktemia flight search API.

Before (Amadeus Self-Service, keys disabled 17 July 2026):

    response = amadeus.shopping.flight_offers_search.get(
        originLocationCode="JFK", destinationLocationCode="LAX",
        departureDate="2027-03-10", adults=1, max=5)

After: two requests, a search and its first page of 20 itineraries.
Each itinerary lists every seller's price, cheapest first.

    KTEMIA_API_KEY=... python3 flight_offers_search.py JFK LAX 2027-03-10

Docs: https://www.ktemia.com/docs/api/flights/search/
Field mapping to Amadeus flight-offer JSON: ../MAPPING.md
"""
import json
import sys

from _ktemia import get, post


def iso_duration(minutes: int) -> str:
    hours, mins = divmod(minutes, 60)
    return f"PT{hours}H{mins}M" if mins else f"PT{hours}H"


def to_amadeus_offer(flight: dict, number: int) -> dict:
    """The subset of an Amadeus flight-offer that Ktemia fills. See MAPPING.md."""
    cheapest = min(flight["bookingOptions"], key=lambda option: option["totalPrice"])
    segment_id = 0
    itineraries = []
    for leg in flight["legs"]:
        segments = []
        for seg in leg["segments"]:
            segment_id += 1
            segments.append({
                "id": str(segment_id),
                "departure": {"iataCode": seg["origin"], "at": seg["departure"]},
                "arrival": {"iataCode": seg["destination"], "at": seg["arrival"]},
                "carrierCode": seg["airline"],
                "number": seg["flightNumber"],
                "duration": iso_duration(seg["duration"]),
            })
        itineraries.append({"duration": iso_duration(leg["duration"]), "segments": segments})
    total = str(cheapest["totalPrice"])
    return {
        "type": "flight-offer",
        "id": str(number),
        "itineraries": itineraries,
        "price": {"currency": cheapest["currency"], "total": total, "grandTotal": total},
    }


def main() -> None:
    origin, destination, date = (sys.argv[1:4] + [None] * 3)[:3]
    if not (origin and destination and date):
        sys.exit("usage: flight_offers_search.py ORIGIN DESTINATION YYYY-MM-DD")

    search = post("/flights/search", {
        "origin": origin,
        "destination": destination,
        "departureDate": date,
        "passengers": {"adults": 1},
        "sortBy": "price",  # Amadeus returned cheapest first
        "country": "US",    # the market decides the currency
    })
    page = get("/flights/results", token=search["searchToken"])

    offers = [to_amadeus_offer(flight, i + 1) for i, flight in enumerate(page["flights"][:5])]
    print(json.dumps({"meta": {"count": len(offers)}, "data": offers}, indent=2))

    # What Amadeus could not show you: every seller on the cheapest itinerary.
    names = {code: info["name"] for code, info in (page.get("providers") or {}).items()}
    print("\nSellers on the cheapest itinerary:")
    for option in page["flights"][0]["bookingOptions"]:
        print(f"  {names.get(option['providerCode'], option['providerCode']):<24} {option['formattedTotalPrice']}")


if __name__ == "__main__":
    main()
