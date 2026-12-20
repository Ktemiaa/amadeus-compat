# Amadeus Self-Service closed: get your search working again

*20 December 2026. Part of [amadeus-compat](../README.md).*

If your app called `test.api.amadeus.com` or `api.amadeus.com` with a Self-Service key, it has been failing since **17 July 2026**. Amadeus disabled every Self-Service key, closed the developer portal and archived the official SDKs (`amadeus-python`, `amadeus-node`, `amadeus-java`) that same day. Only contract-based Enterprise access remains.

This guide is for developers who used Self-Service for **search**: flight prices, hotel prices, airport and airline lookups. If you issued real tickets through Flight Create Orders, you need a booking provider or an Amadeus Enterprise contract, not a search API. Read [GDS vs booking engine vs a search API](https://www.ktemia.com/blog/search-api-vs-gds-booking-engine/) first.

## What you need in its place

Most Self-Service projects (AI travel agents, price trackers, comparison sites, student projects) used three or four calls:

| You called | You wanted | Use instead |
|---|---|---|
| `shopping.flight_offers_search.get` | Prices for a route and date | A [flight search API](https://www.ktemia.com/docs/api/flights/search/) |
| `reference_data.locations.get` | "London" → `LON`, `LHR` | An [airport code lookup](https://www.ktemia.com/docs/api/flights/airports/) |
| `reference_data.airlines.get` | `BA` → British Airways | An [airline code lookup](https://www.ktemia.com/docs/api/flights/airlines/) |
| `locations.hotels.by_city.get` + `shopping.hotel_offers_search.get` | Hotel prices in a city | A [hotel search API](https://www.ktemia.com/docs/api/hotels/search/) |

Ktemia covers all four with one key and one header. It is a search and compare API: every flight and hotel comes back with the price from each airline and booking site that sells it, and a link to book on that seller's site. That is also the one big difference from Amadeus: there is no booking call, because the traveller books with the seller.

## Two minutes to a working search

```bash
export KTEMIA_API_KEY=your-key   # free at https://app.ktemia.com, no card
git clone https://github.com/Ktemiaa/amadeus-compat && cd amadeus-compat/examples
python3 flight_offers_search.py MAD ATH 2027-03-10
```

The output is Amadeus-shaped `flight-offer` JSON (`itineraries`, `segments`, `carrierCode`, `price.grandTotal`), so code that reads `response.data` keeps most of its parsing. Exactly which fields are filled, and which are not, is in [MAPPING.md](../MAPPING.md).

## The three differences that bite

**1. Search is two calls, not one.** `POST /flights/search` runs the search and returns a `searchToken` (valid 1 hour). `GET /flights/results?token=` returns 20 itineraries a page with a `nextToken`. The pattern is the same for hotels and cars; see [pagination](https://www.ktemia.com/docs/api/#pagination).

**2. The market sets the currency.** There is no `currencyCode`. Send `country: "GB"` for GBP prices, `DE` for EUR, `US` (the default) for USD. 59 markets are supported. Prices are never converted, because a converted price is not one any seller will charge.

**3. Quota is per request.** Amadeus Self-Service had a generous free test tier. Ktemia's Free plan is 100 requests a month: a search plus its first page is 2, so roughly 50 searches. Don't ask for 250 offers if you show 10. Compare plans on [Ktemia pricing](https://www.ktemia.com/pricing/), or see what every vendor charges per search in [travel API pricing compared](https://www.ktemia.com/blog/travel-api-pricing/).

## Call by call

- [Flight Offers Search](flight-offers-search.md): parameters, paging, the `max` question
- [Airport & City Search and Airline Code Lookup](airport-and-airline-lookup.md)
- [Hotel List and Hotel Search](hotel-search.md): why you skip the hotel-id step
- [Flight Offers Price and booking](pricing-and-booking.md): live prices and the seller handoff

## Other Amadeus alternatives

Ktemia is not the only option, and the right one depends on the gate you can open. Skyscanner needs a partnership review, Kiwi Tequila needs registration, and Expedia Rapid and Booking.com need a partner application. The comparison, by who will actually give you a key, is in [best travel APIs in 2026](https://www.ktemia.com/blog/best-travel-api/), and the head-to-head is [Amadeus API vs Skyscanner API](https://www.ktemia.com/blog/amadeus-api-vs-skyscanner-api/).
