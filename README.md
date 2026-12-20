# amadeus-compat

**Your Amadeus Self-Service search code, working again: change one import.**

Amadeus switched off its Self-Service APIs on 17 July 2026. Keys were disabled, the portal closed, and the official SDKs were archived. This repository maps every Self-Service search call to the [Ktemia travel search API](https://www.ktemia.com/docs/api/), field by field, so flight search, hotel search and airport lookups work again.

> **Status, 20 December 2026.** The field mapping ([MAPPING.md](MAPPING.md)), the migration guides and the runnable examples are ready to use today against the Ktemia REST API. The drop-in Python library (`pip install amadeus-compat`, same method paths as the Amadeus SDK) is in development in this repository; watch the repo for the first release.

Not affiliated with, endorsed by, or sponsored by Amadeus IT Group SA. "Amadeus" is used only to describe which API this replaces.

## What works and what does not

| Amadeus Self-Service API | Status | Ktemia endpoint |
|---|---|---|
| Flight Offers Search (GET and POST) | Works | [`POST /flights/search`](https://www.ktemia.com/docs/api/flights/search/) + [`GET /flights/results`](https://www.ktemia.com/docs/api/flights/results/) |
| Airport & City Search | Works | [`GET /flights/airports`](https://www.ktemia.com/docs/api/flights/airports/) |
| Airline Code Lookup | Works | [`GET /flights/airlines`](https://www.ktemia.com/docs/api/flights/airlines/) |
| Flight Offers Price | Works: re-checks the live price from every seller, with bag fees and a booking link; the seller confirms the final price at checkout | [`GET /flights/details`](https://www.ktemia.com/docs/api/flights/details/) |
| Hotel List (by city) and Hotel Search (offers) | Works | [`GET /hotels/locations`](https://www.ktemia.com/docs/api/hotels/locations/), [`POST /hotels/search`](https://www.ktemia.com/docs/api/hotels/search/), [`GET /hotels/price`](https://www.ktemia.com/docs/api/hotels/price/) |
| Flight Cheapest Date Search, Flight Inspiration Search | Later, if users ask | needs several searches per call |
| Flight Create Orders, Flight Order Management, Hotel Booking | **Not supported: hands off to the seller** | every offer carries the seller's own booking link |
| Transfer Search and Booking | Not supported | Ktemia has no chauffeur or shuttle search; for self-drive see car rentals below |
| Trip Parser, Points of Interest, Tours and Activities, analytics | Not supported | |
| *Car rentals (Amadeus Self-Service never had these)* | **Works** | [`GET /cars/locations`](https://www.ktemia.com/docs/api/cars/locations/), [`POST /cars/search`](https://www.ktemia.com/docs/api/cars/search/), [`GET /cars/details`](https://www.ktemia.com/docs/api/cars/details/) |

Ktemia is a search and compare API, not a GDS. It returns live prices for flights, hotels and rental cars from 100+ airlines, booking sites and rental companies, each with a link to book on the seller's own site. It never issues a ticket, takes payment, or creates a PNR. Why that matters: [GDS vs booking engine vs a search API](https://www.ktemia.com/blog/search-api-vs-gds-booking-engine/).

## Quickstart (2 minutes)

1. Get a free key at [app.ktemia.com](https://app.ktemia.com). No card. The Free plan includes 100 requests a month.
2. Set it:
   ```bash
   export KTEMIA_API_KEY=your-key
   ```
3. Run a flight search. Python 3.9+, no dependencies:
   ```bash
   git clone https://github.com/Ktemiaa/amadeus-compat && cd amadeus-compat/examples
   python3 flight_offers_search.py JFK LAX 2027-03-10
   ```

It prints the five cheapest itineraries as Amadeus-shaped `flight-offer` JSON, then every seller's price on the cheapest one.

## Before and after

```diff
- from amadeus import Client
- amadeus = Client(client_id=AMADEUS_KEY, client_secret=AMADEUS_SECRET)
- response = amadeus.shopping.flight_offers_search.get(
-     originLocationCode="JFK", destinationLocationCode="LAX",
-     departureDate="2027-03-10", adults=1)
- offers = response.data
+ from _ktemia import get, post   # examples/_ktemia.py, standard library only
+ search = post("/flights/search", {
+     "origin": "JFK", "destination": "LAX",
+     "departureDate": "2027-03-10", "passengers": {"adults": 1}, "sortBy": "price"})
+ offers = get("/flights/results", token=search["searchToken"])["flights"]
```

Once the library ships, the diff shrinks to the import and the key:

```diff
- from amadeus import Client
- amadeus = Client(client_id=AMADEUS_KEY, client_secret=AMADEUS_SECRET)
+ from amadeus_compat import Client
+ amadeus = Client(api_key=KTEMIA_API_KEY)
```

## Limits

- **Quota.** Free is 100 requests a month, 2 a second, 2 at a time. A flight search costs 2 requests (search + first page of 20). Each further page, each details call and each lookup costs 1. Check what is left with [`GET /key`](https://www.ktemia.com/docs/api/key/), which is free. More: [Ktemia pricing](https://www.ktemia.com/pricing/), from $29.99 for 20,000 requests a month.
- **Results per search.** Amadeus defaulted `max` to 250. Ktemia returns 20 a page and most routes run out at 100–160 reachable itineraries, so 250 costs up to 14 requests. Fetch only what you show.
- **Markets.** 59 countries. The country decides the currency (`US` → USD, `GB` → GBP, `DE` → EUR). There is no currency parameter and prices are never converted.
- **Prices are live.** They come from many sellers and change minute to minute. Search tokens and booking links last 1 hour. A search usually answers in 2–5 seconds and can take up to 40.
- **Errors.** `401 MISSING_API_KEY`, `400 UNSUPPORTED_COUNTRY`, `429 RATE_LIMIT_EXCEEDED` (wait for `Retry-After`, then retry), `429 QUOTA_EXCEEDED` (stop; retrying cannot help). Full list in the [API introduction](https://www.ktemia.com/docs/api/#errors).

## Migration guides

- [Amadeus Self-Service closed: get your search working again](guides/amadeus-self-service-shutdown.md)
- [Flight Offers Search → Ktemia flight search API](guides/flight-offers-search.md)
- [Airport & City Search and Airline Code Lookup → Ktemia lookups](guides/airport-and-airline-lookup.md)
- [Hotel List and Hotel Search → Ktemia hotel search API](guides/hotel-search.md)
- [Flight Offers Price and booking → live prices and seller handoff](guides/pricing-and-booking.md)
- [Car rentals: the API Amadeus Self-Service never had](guides/car-rentals.md)
- [MAPPING.md](MAPPING.md): every Amadeus field, what fills it, and what is left out

## Examples

| Script | Replaces | Requests |
|---|---|---|
| [flight_offers_search.py](examples/flight_offers_search.py) | `shopping.flight_offers_search.get` | 2 |
| [flight_offers_price.py](examples/flight_offers_price.py) | `shopping.flight_offers.pricing.post` | 3 |
| [airport_city_search.py](examples/airport_city_search.py) | `reference_data.locations.get` | 1 |
| [airline_code_lookup.py](examples/airline_code_lookup.py) | `reference_data.airlines.get` | 1 per code |
| [hotel_search.py](examples/hotel_search.py) | `locations.hotels.by_city.get` + `shopping.hotel_offers_search.get` | 3 |
| [car_rental_search.py](examples/car_rental_search.py) | (no Amadeus equivalent) | 3 |
| [key_status.py](examples/key_status.py) | (no Amadeus equivalent) | 0 |

## Other ways in

- AI agents: the [Ktemia MCP server](https://www.ktemia.com/docs/mcp/) for Claude, Cursor and Codex, and [LangChain](https://www.ktemia.com/docs/langchain/) and [Vercel AI SDK](https://www.ktemia.com/docs/vercel-ai-sdk/) tools.
- Every endpoint as [OpenAPI 3.1](https://www.ktemia.com/openapi.json).

## Further reading

Choosing an Amadeus alternative:

- [Amadeus API vs Skyscanner API for flight search](https://www.ktemia.com/blog/amadeus-api-vs-skyscanner-api/): what closed in July 2026 and which doors are still open
- [Best travel API in 2026](https://www.ktemia.com/blog/best-travel-api/): Amadeus, Skyscanner, Kiwi, Booking.com, Expedia, Sabre and Ktemia compared by who gives you a key
- [Travel API pricing in 2026](https://www.ktemia.com/blog/travel-api-pricing/): the real cost per 1,000 searches
- [GDS vs booking engine vs a search API](https://www.ktemia.com/blog/search-api-vs-gds-booking-engine/): why Amadeus could book and a search API does not

Flights:

- [Flight search API](https://www.ktemia.com/blog/flight-search-api/): compare fares for a route, with a dated live response
- [Flight aggregator API](https://www.ktemia.com/blog/flight-aggregator-api/): search multiple airlines and booking sites in one call
- [Flight price comparison across 57 sites](https://www.ktemia.com/blog/flight-price-spread/): 1,703 flights, and how far apart sellers price the same seat
- [Google Flights API](https://www.ktemia.com/blog/google-flights-api/), [KAYAK API](https://www.ktemia.com/blog/kayak-api/) and [Kiwi Tequila API](https://www.ktemia.com/blog/kiwi-tequila-api/): what each offers developers in 2026

Hotels:

- [Hotel price API](https://www.ktemia.com/blog/hotel-price-api/): every booking site's price in one call
- [Hotel price drop alerts](https://www.ktemia.com/blog/hotel-price-drop-alerts/): track one stay over time
- [Google Hotels API](https://www.ktemia.com/blog/google-hotels-api/) and [Booking.com API](https://www.ktemia.com/blog/booking-com-api/): what you can and cannot call

Car rentals:

- [Car rental API and car hire API](https://www.ktemia.com/blog/car-rental-api/): compare vehicles, rental companies and booking sites
- [Car rental aggregator API](https://www.ktemia.com/blog/car-rental-aggregator-api/): many providers, one call
- [How to compare car rental deals across providers](https://www.ktemia.com/blog/compare-car-rental-deals/)

AI travel agents:

- [Travel MCP server](https://www.ktemia.com/blog/travel-mcp-server/) and [flights MCP for Cursor and Claude](https://www.ktemia.com/blog/flights-mcp/)
- [How AI finds flight, hotel and car deals](https://www.ktemia.com/blog/ai-travel-deal-finder/)

## Contributing

Issues and pull requests are welcome, especially an Amadeus code sample that does not migrate cleanly. The library will take a small provider interface, so other data sources can plug in next to Ktemia.

## License

MIT. See [LICENSE](LICENSE). The Amadeus OpenAPI specifications this mapping is checked against are MIT-licensed by Amadeus IT Group SA; see [NOTICE](NOTICE).
