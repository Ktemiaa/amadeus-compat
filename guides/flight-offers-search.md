# Amadeus Flight Offers Search → Ktemia flight search API

*Part of [amadeus-compat](../README.md). Every field: [MAPPING.md](../MAPPING.md#flight-offers-search-getpost-v2shoppingflight-offers).*

Amadeus Flight Offers Search (`GET /v2/shopping/flight-offers`) took a route, dates and travellers and returned up to 250 priced `flight-offer` objects. The replacement is the Ktemia [flight search API](https://www.ktemia.com/docs/api/flights/search/): one call to start the search, one per page of 20 itineraries.

## Before

```python
from amadeus import Client, ResponseError

amadeus = Client(client_id="...", client_secret="...")
try:
    response = amadeus.shopping.flight_offers_search.get(
        originLocationCode="MAD",
        destinationLocationCode="ATH",
        departureDate="2027-03-10",
        returnDate="2027-03-17",
        adults=2,
        travelClass="ECONOMY",
        nonStop="true",
        max=20,
    )
    print(response.data)
except ResponseError as error:
    print(error)
```

## After

```python
from _ktemia import KtemiaError, get, post   # examples/_ktemia.py

try:
    search = post("/flights/search", {
        "origin": "MAD",
        "destination": "ATH",
        "departureDate": "2027-03-10",
        "returnDate": "2027-03-17",
        "passengers": {"adults": 2},
        "cabin": "economy",
        "maxStops": 0,
        "sortBy": "price",
        "country": "ES",          # prices in EUR
    })
    page = get("/flights/results", token=search["searchToken"])
    print(page["flights"])        # 20 itineraries, every seller's price on each
except KtemiaError as error:
    print(error)
```

Runnable version: [examples/flight_offers_search.py](../examples/flight_offers_search.py).

## Parameter by parameter

| Amadeus | Ktemia | Note |
|---|---|---|
| `originLocationCode`, `destinationLocationCode` | `origin`, `destination` | Airport (`JFK`) and city (`NYC`) codes both work. Look them up with the [airport search API](https://www.ktemia.com/docs/api/flights/airports/). |
| `departureDate`, `returnDate` | `departureDate`, `returnDate` | `YYYY-MM-DD`. Omit `returnDate` for one-way. |
| `adults`, `children`, `infants` | `passengers.adults`, `.children`, `.infantsOnLap` | 9 travellers at most. An infant in its own seat counts as a child. |
| `travelClass` | `cabin` | `economy`, `premiumEconomy`, `business`, `first`. |
| `includedAirlineCodes` | `airlines` | Up to 20 IATA codes. Find a code with the [airline lookup](https://www.ktemia.com/docs/api/flights/airlines/). |
| `excludedAirlineCodes` | none | Filter the results yourself. |
| `nonStop` | `maxStops: 0` | `maxStops` also takes `1` and `2`. |
| `maxPrice` | `maxPrice` | Per traveller, whole number, market currency. |
| `currencyCode` | `country` | The market decides the currency; see the [59 markets](https://www.ktemia.com/docs/api/flights/search/). |
| `max` | pages of 20 | See below. |
| POST `originDestinations` | `legs` | Multi-city, 2 to 6 legs. |

Ktemia adds filters Amadeus did not have: `alliances` (`oneworld`, `skyteam`, `starAlliance`) and `bags`, which adds each seller's bag fees into the price, so a cheap fare with expensive bags stops looking cheap.

## Reading the result

An Amadeus offer had one price. A Ktemia itinerary has a `bookingOptions` list: one entry per seller (the airline itself, Expedia, Trip.com, and so on), each with `price` per person and `totalPrice` for the party. On a JFK–LAX one-way captured on 27 November 2026, the cheapest itinerary (one JetBlue nonstop) had 32 sellers, from $174 to $705 for the same seat. Across routes, Ktemia measured a [$970 median gap between sellers](https://www.ktemia.com/blog/flight-price-spread/).

To get an Amadeus `price.grandTotal`, take the lowest `totalPrice`. To show what Amadeus never could, show them all.

Durations are minutes (`385`), not ISO 8601 (`PT6H25M`). Times are local, without a zone, exactly like Amadeus `at`.

## The `max` parameter and your quota

Amadeus defaulted `max` to 250 and it cost nothing extra. On Ktemia every page of 20 costs a request: 250 offers would be 1 search + 13 pages = 14 requests, and most routes only have 100–160 reachable itineraries anyway (a JFK–LAX one-way returned 135). Fetch page 1, and follow `nextToken` only when the user scrolls.

| Offers | Requests |
|---|---|
| 20 | 2 |
| 60 | 4 |
| 100 | 6 |
| 250 | up to 14 |

On the Free plan (100 requests a month) that is the difference between 50 searches and 7. Plans: [Ktemia pricing](https://www.ktemia.com/pricing/).

## More

- [The Flight object](https://www.ktemia.com/docs/api/objects/flight/) and [the Booking option object](https://www.ktemia.com/docs/api/objects/booking-option/): every field.
- [Flight search API, explained](https://www.ktemia.com/blog/flight-search-api/): what a search API does and does not do.
- [Flight aggregator API](https://www.ktemia.com/blog/flight-aggregator-api/): one call across airlines and booking sites.
