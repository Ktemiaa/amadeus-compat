"""Amadeus Airport & City Search, on the Ktemia airport lookup.

Before:

    amadeus.reference_data.locations.get(keyword="LON", subType=Location.ANY)

After: one request. A row with allAirports=true is a city code (Amadeus
subType CITY); the others are airports (subType AIRPORT).

    KTEMIA_API_KEY=... python3 airport_city_search.py london

Docs: https://www.ktemia.com/docs/api/flights/airports/
"""
import sys

from _ktemia import get


def main() -> None:
    keyword = " ".join(sys.argv[1:]) or sys.exit("usage: airport_city_search.py KEYWORD")
    for airport in get("/flights/airports", query=keyword)["airports"]:
        sub_type = "CITY" if airport["allAirports"] else "AIRPORT"
        print(f"{sub_type:<8} {airport['code']:<4} {airport['name']}, {airport['city']}, "
              f"{airport['countryCode']} ({airport['timezone']})")


if __name__ == "__main__":
    main()
