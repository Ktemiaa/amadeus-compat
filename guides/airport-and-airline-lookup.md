# Amadeus Airport & City Search and Airline Code Lookup → Ktemia lookups

*Part of [amadeus-compat](../README.md). Every field: [MAPPING.md](../MAPPING.md#airport--city-search-get-v1reference-datalocations).*

Both Amadeus reference-data calls have a one-request Ktemia equivalent. Lookups cost 1 request each, so cache them: airport and airline codes don't change.

## Airport & City Search

### Before

```python
from amadeus import Client, Location

amadeus = Client(client_id="...", client_secret="...")
response = amadeus.reference_data.locations.get(keyword="LON", subType=Location.ANY)
for location in response.data:
    print(location["subType"], location["iataCode"], location["name"])
```

### After

```python
from _ktemia import get

for airport in get("/flights/airports", query="london")["airports"]:
    sub_type = "CITY" if airport["allAirports"] else "AIRPORT"
    print(sub_type, airport["code"], airport["name"])
```

Runnable: [examples/airport_city_search.py](../examples/airport_city_search.py). Reference: [airport code lookup API](https://www.ktemia.com/docs/api/flights/airports/).

### Mapping

| Amadeus | Ktemia |
|---|---|
| `keyword` | `query`: a name ("heathrow", "new york") or a code |
| `subType=CITY` / `AIRPORT` | `allAirports: true` is a city code (`LON`, `NYC`) covering every airport there; `false` is one airport |
| `countryCode` filter | filter on `countryCode` in the response |
| `iataCode` | `code` |
| `name`, `address.cityName`, `address.countryName`, `address.countryCode` | `name`, `city`, `country`, `countryCode` |
| `timeZoneOffset` | `timezone`, as an IANA name (`Europe/London`) |
| `geoCode` | not returned |
| `analytics.travelers.score` | not returned |

The `code` goes straight into a [flight search](https://www.ktemia.com/docs/api/flights/search/) as `origin` or `destination`. City codes are often the better choice: `LON` searches Heathrow, Gatwick, Stansted, Luton, City and Southend at once.

Not covered: Airport Nearest Relevant (search by latitude and longitude) and City Search.

## Airline Code Lookup

### Before

```python
response = amadeus.reference_data.airlines.get(airlineCodes="BA,U2")
for airline in response.data:
    print(airline["iataCode"], airline["businessName"])
```

### After

```python
for code in ("BA", "U2"):
    airlines = get("/flights/airlines", query=code)["airlines"]
    match = next((a for a in airlines if a["code"] == code), None)
    print(code, match["name"] if match else "not found")
```

Runnable: [examples/airline_code_lookup.py](../examples/airline_code_lookup.py). Reference: [airline code lookup API](https://www.ktemia.com/docs/api/flights/airlines/).

### Mapping

| Amadeus | Ktemia |
|---|---|
| `airlineCodes` (comma list) | one `query` per code; a name ("easyjet") works too |
| `iataCode` | `code`, 2 characters |
| `businessName`, `commonName` | `name` |
| `icaoCode` | not returned; 3-letter ICAO codes are not accepted as input |
| list every airline (no `airlineCodes`) | not available |

Use the code in `airlines` on a flight search to keep only that carrier's itineraries. Every airline and booking site Ktemia has seen, with the id to send, is on [providers](https://www.ktemia.com/providers/).
