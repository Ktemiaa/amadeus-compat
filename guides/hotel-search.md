# Amadeus Hotel List and Hotel Search → Ktemia hotel search API

*Part of [amadeus-compat](../README.md). Every field: [MAPPING.md](../MAPPING.md#hotel-list-get-v1reference-datalocationshotelsby-city).*

Amadeus hotel search was a two-step job. Hotel List (`by_city`) gave you up to hundreds of 8-character hotel ids with no prices. Then Hotel Search (`hotel_offers_search`, v3) priced the ids you passed. Ktemia's [hotel search API](https://www.ktemia.com/docs/api/hotels/search/) does both at once: search a city for your dates, and every hotel comes back already priced by every booking site that sells it.

## Before

```python
from amadeus import Client

amadeus = Client(client_id="...", client_secret="...")
hotels = amadeus.reference_data.locations.hotels.by_city.get(cityCode="PAR")
ids = ",".join(h["hotelId"] for h in hotels.data[:20])
offers = amadeus.shopping.hotel_offers_search.get(
    hotelIds=ids, checkInDate="2027-03-10", checkOutDate="2027-03-12", adults=2)
for item in offers.data:
    print(item["hotel"]["name"], item["offers"][0]["price"]["total"])
```

## After

```python
from _ktemia import get, post

place = get("/hotels/locations", query="Paris")["locations"][0]
search = post("/hotels/search", {
    "location": place["locationId"],
    "checkin": "2027-03-10", "checkout": "2027-03-12",
    "adults": 2, "rooms": 1, "sortBy": "price",
})
page = get("/hotels/results", token=search["searchToken"])
for hotel in page["hotels"]:
    best = hotel["bestOption"]
    print(hotel["name"], best["provider"], best["totalPrice"]["formatted"])
```

Three requests: location lookup, search, first page of up to 30 hotels. Runnable: [examples/hotel_search.py](../examples/hotel_search.py).

## Mapping

| Amadeus | Ktemia | Note |
|---|---|---|
| `cityCode` (`PAR`) | `location` from [hotel location search](https://www.ktemia.com/docs/api/hotels/locations/) | Ktemia takes a place id. Neighbourhoods, landmarks and airports work too, not only cities. |
| `hotelIds` | `hotels[].id` | Numeric Ktemia ids, not Amadeus ids. There is no id crosswalk, so search by place. |
| `checkInDate`, `checkOutDate` | `checkin`, `checkout` | Up to 30 nights. |
| `adults`, `roomQuantity` | `adults`, `rooms` | Children: `childAges`, e.g. `[4, 9]`. |
| `ratings` | `minStars` | 2 to 5. Ktemia adds `minRating` (guest score 6–9). |
| `priceRange` | `maxPrice` | Market currency. |
| `currency` | `country` | The market decides the currency. |
| `amenities` | `amenities` | Ids from `availableFilters` in the results. |
| `offers[].price.base` / `.total` | `price` / `totalPrice` | Before tax / with tax, each with `amount`, `currency`, `formatted`. |
| `offers[].policies.cancellations` | `freebies` | Free cancellation shows as a freebie; the deadline is not returned. |
| `offers[].room`, `rateCode`, `boardType` | not returned | |
| `hotel.latitude`, `.longitude` | `location.lat`, `.lng` | |

Ktemia returns things Amadeus Hotel Search did not: guest `rating` (score, label, review count), `stars`, the `usualPrice` and `savingsPercent`, and every seller's price per hotel. [Hotel details](https://www.ktemia.com/docs/api/hotels/details/) adds a booking link per seller, and [hotel reviews](https://www.ktemia.com/docs/api/hotels/reviews/) pages guest reviews.

## Pricing one hotel you already know

If your Amadeus code priced one `hotelId` on a schedule, use the [hotel price API](https://www.ktemia.com/docs/api/hotels/price/): `GET /hotels/price?hotelId=&checkin=&checkout=` prices one property in one request, with every seller, and the `hotelId` never expires. It takes 10–20 seconds, because the prices are read live from the sellers.

To have Ktemia re-price it daily and keep the history, use [hotel price monitoring](https://www.ktemia.com/docs/api/hotels/monitors/create/) instead of your own cron. Background: [hotel price API, explained](https://www.ktemia.com/blog/hotel-price-api/) and [hotel price drop alerts](https://www.ktemia.com/blog/hotel-price-drop-alerts/).

## Hotel Booking

Not supported. Ktemia does not take guest details or payment. Send the traveller to the `providerUrl` from hotel details; they book on the seller's site. See [pricing and booking](pricing-and-booking.md).
