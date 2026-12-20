"""Amadeus Hotel List + Hotel Search, on the Ktemia hotel search API.

Before: two Amadeus calls, a list of hotel ids, then offers for those ids.

    hotels = amadeus.reference_data.locations.hotels.by_city.get(cityCode="PAR")
    offers = amadeus.shopping.hotel_offers_search.get(
        hotelIds="RTPAR001", checkInDate="2027-03-10", checkOutDate="2027-03-12", adults=2)

After: one city search returns hotels already priced, with every booking
site's price. Three requests: location lookup, search, first page.

    KTEMIA_API_KEY=... python3 hotel_search.py Paris 2027-03-10 2027-03-12

Docs: https://www.ktemia.com/docs/api/hotels/search/
"""
import sys

from _ktemia import get, post


def main() -> None:
    city, checkin, checkout = (sys.argv[1:4] + [None] * 3)[:3]
    if not (city and checkin and checkout):
        sys.exit("usage: hotel_search.py CITY YYYY-MM-DD YYYY-MM-DD")

    places = get("/hotels/locations", query=city)["locations"]
    place = next((p for p in places if p["locationType"] == "city"), places[0] if places else None)
    if place is None:
        sys.exit(f"No location matches {city!r}")

    search = post("/hotels/search", {
        "location": place["locationId"], "checkin": checkin, "checkout": checkout,
        "adults": 2, "rooms": 1, "sortBy": "price",
    })
    page = get("/hotels/results", token=search["searchToken"])

    print(f"{place['name']}: {len(page['hotels'])} hotels on page 1\n")
    for hotel in page["hotels"][:10]:
        best = hotel.get("bestOption") or {}
        price = (best.get("totalPrice") or best.get("price") or {}).get("formatted", "n/a")
        # hotel["id"] is also the hotelId for /hotels/price, reviews and monitors.
        print(f"{hotel['id']:>12}  {price:>10}  {best.get('provider', ''):<18} {hotel['name']}")


if __name__ == "__main__":
    main()
