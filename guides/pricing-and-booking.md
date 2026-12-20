# Amadeus Flight Offers Price and booking → live prices and the seller handoff

*Part of [amadeus-compat](../README.md). Every field: [MAPPING.md](../MAPPING.md#flight-offers-price-post-v1shoppingflight-offerspricing-partly).*

Amadeus split the flow into search → price → book. Ktemia keeps the first two and hands the third to the seller.

| Amadeus step | Ktemia |
|---|---|
| Flight Offers Search | [`POST /flights/search`](https://www.ktemia.com/docs/api/flights/search/) + [`GET /flights/results`](https://www.ktemia.com/docs/api/flights/results/) |
| Flight Offers Price | [`GET /flights/details`](https://www.ktemia.com/docs/api/flights/details/): every seller's current price |
| Flight Create Orders | Not supported. The traveller opens the seller's `providerUrl` and books there. |

## Flight Offers Price: what changes

Amadeus pricing confirmed a fare it could then ticket. Ktemia details re-reads one itinerary from your search and returns **the current live price from every seller**, each with:

- `price` per person and `totalPrice` for the party, in the market currency;
- `bagFees`: carry-on and first and second checked bag, `included`, `fee` (with the amount) or `unavailable`;
- `segmentFares`: the cabin on each segment, plus Wi-Fi, power, seat and food where the airline publishes them;
- `providerUrl`: a link that opens that seller's booking page for the fare, valid for 1 hour.

It is a fresh price check, not a fare lock. The seller confirms the final price on its own site, and it can move between your call and the traveller's click, as it could with Amadeus between pricing and order creation. Say so in your UI.

### Before

```python
flights = amadeus.shopping.flight_offers_search.get(
    originLocationCode="SYD", destinationLocationCode="BKK",
    departureDate="2027-03-10", adults=1).data
priced = amadeus.shopping.flight_offers.pricing.post(flights[0])
print(priced.data["flightOffers"][0]["price"]["grandTotal"])
```

### After

```python
search = post("/flights/search", {"origin": "SYD", "destination": "BKK", "departureDate": "2027-03-10"})
token = search["searchToken"]                    # keep it: details needs it, for 1 hour
flight = get("/flights/results", token=token)["flights"][0]
details = get("/flights/details", token=token, resultId=flight["id"])
for option in details["bookingOptions"]:
    print(option["providerCode"], option["formattedTotalPrice"], option["providerUrl"])
```

Runnable: [examples/flight_offers_price.py](../examples/flight_offers_price.py). Each details call costs 1 request, so call it for the itinerary the traveller opens, not for every result.

### Token expiry

The `searchToken` lives 60 minutes. After that, details answers `410 SEARCH_EXPIRED`; start a new search. Amadeus offers had no visible expiry, so code that stores offers overnight and prices them in the morning needs to search again instead.

## Flight Create Orders, Flight Order Management, Hotel Booking

Not supported, on purpose. Ktemia does not take traveller details or payment, issue tickets or create PNRs, and amadeus-compat will never return a made-up booking. Library calls to these APIs raise `NotSupportedError` with the seller's booking link when the offer has one.

What to do instead:

1. Show the sellers from details, cheapest first.
2. Send the traveller to the `providerUrl` they pick, unchanged. It redirects to the seller's own page with the trip filled in.
3. The traveller books and pays there. The airline or agency issues the ticket.

If you need to issue tickets yourself, you need a booking engine or a GDS contract; the trade-offs are in [GDS vs booking engine vs a search API](https://www.ktemia.com/blog/search-api-vs-gds-booking-engine/). For AI travel agents that search and hand off, Ktemia fits as is; see [AI travel agents](https://www.ktemia.com/use-cases/ai-travel-agents/) and the [travel MCP server](https://www.ktemia.com/blog/travel-mcp-server/).
