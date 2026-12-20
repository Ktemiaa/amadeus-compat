# Car rentals: the API Amadeus Self-Service never had

*Part of [amadeus-compat](../README.md).*

Amadeus Self-Service covered flights and hotels. For ground travel it had only Transfer Search and Transfer Booking: chauffeured rides from A to B, not self-drive rentals. If your Amadeus app sent people elsewhere for the car, the Ktemia [car rental API](https://www.ktemia.com/docs/api/cars/search/) fills that gap on the same key, with the same search → results → details flow as flights and hotels.

It is not a replacement for Amadeus Transfers. Ktemia has no chauffeur, shuttle or taxi search.

## Search

```python
from _ktemia import get, post

location = get("/cars/locations", query="LAX", type="all")["locations"][0]
search = post("/cars/search", {
    "pickupLocation": location["locationId"],
    "pickupDate": "2027-03-10",
    "dropoffDate": "2027-03-14",
    "sortBy": "price",
})
for car in get("/cars/results", token=search["searchToken"])["cars"]:
    print(car["agency"]["name"], car["car"]["class"], car["bestOption"]["price"]["formatted"])
```

Three requests: location lookup, search, first page of 20 cars. Runnable: [examples/car_rental_search.py](../examples/car_rental_search.py).

## What a car result carries

- **The vehicle**: name, class (`Compact`, `Intermediate SUV`), seats, bags, doors, transmission, fuel type, and the ACRISS/SIP code when the supplier publishes one.
- **The rental company**: Hertz, Avis, Europcar, Sixt and the rest, with the desk's address, airport code, opening hours and desk reviews.
- **Every seller's price**: the rental company's own site and booking sites side by side, each with the total and the per-day price, prepay or pay at pickup, free cancellation and mileage.
- **A booking link per seller** from [car details](https://www.ktemia.com/docs/api/cars/details/), valid for 1 hour.

## Filters

| Need | Field |
|---|---|
| One-way hire | `dropoffLocation` |
| Pickup and dropoff time | `pickupTime`, `dropoffTime` (`HH:MM`, on the hour or half hour) |
| Young or senior driver | `driverAge` (18–99) |
| A size | `carClass` |
| Automatic only | `transmission` |
| Named rental companies | `agencies`, e.g. `["avis"]` |
| Named booking sites | `providers` |
| Budget | `maxPrice`, total for the whole hire |
| Daily prices in results | `priceMode` |
| Market and currency | `country` |

## More

- [Car rental API and car hire API](https://www.ktemia.com/blog/car-rental-api/): the full walkthrough with a dated live response
- [Car rental aggregator API](https://www.ktemia.com/blog/car-rental-aggregator-api/): many rental companies and booking sites in one call
- [How to compare car rental deals across providers](https://www.ktemia.com/blog/compare-car-rental-deals/)
- [The Car object](https://www.ktemia.com/docs/api/objects/car/): every field
