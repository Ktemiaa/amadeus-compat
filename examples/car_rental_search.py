"""Rental car search on the Ktemia car rental API.

Amadeus Self-Service never had a self-drive car rental API (Transfer Search
was chauffeured rides, not rentals). If your Amadeus app sent travellers
elsewhere for the car, this is the missing piece on the same key.

Three requests: location lookup, search, first page of 20 cars.

    KTEMIA_API_KEY=... python3 car_rental_search.py LAX 2027-03-10 2027-03-14

Docs: https://www.ktemia.com/docs/api/cars/search/
"""
import sys

from _ktemia import get, post


def main() -> None:
    place, pickup, dropoff = (sys.argv[1:4] + [None] * 3)[:3]
    if not (place and pickup and dropoff):
        sys.exit("usage: car_rental_search.py PLACE YYYY-MM-DD YYYY-MM-DD")

    locations = get("/cars/locations", query=place, type="all")["locations"]
    if not locations:
        sys.exit(f"No pickup location matches {place!r}")
    location = locations[0]

    search = post("/cars/search", {
        "pickupLocation": location["locationId"],
        "pickupDate": pickup,
        "dropoffDate": dropoff,
        "sortBy": "price",
    })
    page = get("/cars/results", token=search["searchToken"])

    print(f"{location['name']}: {len(page['cars'])} cars on page 1\n")
    for car in page["cars"][:10]:
        vehicle, agency = car.get("car") or {}, car.get("agency") or {}
        best = car.get("bestOption") or {}
        total = (best.get("price") or car.get("price") or {}).get("formatted", "n/a")
        per_day = (best.get("perDay") or {}).get("formatted", "")
        print(f"{total:>10} ({per_day}/day)  {agency.get('name', ''):<12} "
              f"{vehicle.get('class', '')}: {vehicle.get('name', '')}")


if __name__ == "__main__":
    main()
