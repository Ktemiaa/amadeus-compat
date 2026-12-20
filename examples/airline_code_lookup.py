"""Amadeus Airline Code Lookup, on the Ktemia airline lookup.

Before:

    amadeus.reference_data.airlines.get(airlineCodes="BA,U2")

After: one request per code (or per name: "easyjet" works too). Ktemia
returns 2-letter IATA codes and names; it has no ICAO codes.

    KTEMIA_API_KEY=... python3 airline_code_lookup.py BA U2

Docs: https://www.ktemia.com/docs/api/flights/airlines/
"""
import sys

from _ktemia import get


def main() -> None:
    codes = sys.argv[1:] or sys.exit("usage: airline_code_lookup.py CODE [CODE ...]")
    for code in codes:
        airlines = get("/flights/airlines", query=code)["airlines"]
        exact = [a for a in airlines if a["code"].upper() == code.upper()] or airlines[:1]
        for airline in exact:
            print(f"{airline['code']}  {airline['name']}")
        if not exact:
            print(f"{code}  (not found)")


if __name__ == "__main__":
    main()
