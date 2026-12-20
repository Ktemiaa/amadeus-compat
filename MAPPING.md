# Field mapping: Amadeus Self-Service → Ktemia

Every Amadeus Self-Service search field, what fills it from the [Ktemia travel search API](https://www.ktemia.com/docs/api/), and what is left out. It is the contract the amadeus-compat library implements, and the checklist to follow if you migrate by hand today. Last checked 20 December 2026, against the archived Amadeus OpenAPI specifications (`amadeus4dev/amadeus-open-api-specification`, MIT; see [NOTICE](NOTICE)) and the live Ktemia API.

Options written as `Client(...)` describe the library's planned behaviour.

Legend:

- **exact**: Ktemia returns this value directly, or it is a lossless reformat (minutes → `PT2H10M`).
- **derived**: computed from Ktemia data or from the caller's own request, with no guessing. Each one says how.
- **after pricing**: only filled on `flight_offers.pricing` (Ktemia `/flights/details`, one extra request), not on search.
- **omitted**: Ktemia has no source for it. The field is left out of the response, never filled with a placeholder.

Contract tests validate every response against the Amadeus schema, with a single exception: a field
listed here as *omitted* may be missing even if the schema marks it `required`.

---

## Flight Offers Search (`GET`/`POST /v2/shopping/flight-offers`)

### Request

| Amadeus parameter | Ktemia | Status |
|---|---|---|
| `originLocationCode`, `destinationLocationCode` | `origin`, `destination` | exact (airport and city codes both accepted) |
| `departureDate`, `returnDate` | `departureDate`, `returnDate` | exact |
| `adults` | `passengers.adults` | exact |
| `children` | `passengers.children` | exact |
| `infants` | `passengers.infantsOnLap` | exact (Amadeus infants are held infants; Ktemia counts a seated infant as a child) |
| `travelClass` | `cabin` (`ECONOMY`→`economy`, `PREMIUM_ECONOMY`→`premiumEconomy`, …) | exact |
| `includedAirlineCodes` | `airlines` | exact (max 20) |
| `excludedAirlineCodes` | none | filtered client-side after each page, so fewer than `max` offers may come back |
| `nonStop=true` | `maxStops: 0` | exact |
| `maxPrice` | `maxPrice` | exact (both per traveller, in the market's currency) |
| `currencyCode` | none | **not honoured**: Ktemia prices in the market currency. A mismatch logs a warning; prices are never converted |
| `max` | result pages of 20 | see "Paging" below |
| *(none)* | `country` | from the client's `country` option, default `US` |
| *(none)* | `sortBy: price` | always sent, so offers come back cheapest first as Amadeus does |
| POST `originDestinations[]` (2–6) | `legs[]` | exact, multi-city |
| POST `departureDateTimeRange.time`, `.dateWindow` | none | rejected with `ClientError` naming the field |
| POST `searchCriteria.maxFlightOffers` | as `max` | |
| POST `flightFilters.cabinRestrictions` | `cabin` | only a single cabin for all segments; per-segment cabins rejected |
| POST `flightFilters.carrierRestrictions` | as included/excluded codes | |
| POST `flightFilters.connectionRestriction.maxNumberOfConnections` | `maxStops` (0–2) | exact |
| POST `travelers[].travelerType` `SENIOR`, `YOUNG`, `STUDENT` | `adults` | counted as adults, as Ktemia's docs specify |
| POST `pricingOptions.includedCheckedBagsOnly` | none | rejected with `ClientError` |
| POST `sources` | none | ignored |

**Paging.** Amadeus defaults `max` to 250. One Ktemia search is 1 request plus 1 per page of 20, so 250
offers would cost 14 requests (14% of a free month). The library:

- honours an explicit `max` up to 250, fetching `ceil(max / 20)` pages and stopping as soon as
  `hasMore` is false (most routes run out at 100–160 reachable results);
- uses **20** when `max` is not sent (2 requests), and logs once that it did so;
- exposes `Client(max_offers_default=...)` to restore 250.

### Response: `FlightOffer`

| Amadeus field | Source | Status |
|---|---|---|
| `type` | `"flight-offer"` | exact |
| `id` | opaque string carrying search token + `resultId` (see Flight Offers Price) | derived |
| `source` | | omitted (enum allows only `GDS`; Ktemia is not a GDS) |
| `instantTicketingRequired`, `nonHomogeneous`, `oneWay`, `paymentCardRequired` | | omitted |
| `lastTicketingDate`, `lastTicketingDateTime` | | omitted |
| `numberOfBookableSeats` | | omitted |
| `itineraries[]` | `legs[]` | exact |
| `itineraries[].duration` | `legs[].duration` (minutes) | exact |
| `segments[].id` | sequence within the offer | derived |
| `segments[].departure.iataCode` / `.at` | `segments[].origin` / `.departure` (local, no zone) | exact |
| `segments[].arrival.iataCode` / `.at` | `segments[].destination` / `.arrival` | exact |
| `segments[].departure.terminal`, `.arrival.terminal` | | omitted |
| `segments[].carrierCode` | `segments[].airline` | exact |
| `segments[].number` | `segments[].flightNumber` | exact |
| `segments[].duration` | `segments[].duration` (minutes) | exact |
| `segments[].aircraft.code` | | omitted (Ktemia has the aircraft *name* only; the schema needs a 3-char code) |
| `segments[].operating.carrierCode` | | omitted (no operating-carrier data) |
| `segments[].numberOfStops`, `stops[]` | | omitted (technical stops unknown) |
| `segments[].co2Emissions`, `blacklistedInEU` | | omitted |
| `price.currency` | `bookingOptions[].currency` | exact |
| `price.total`, `price.grandTotal` | lowest `bookingOptions[].totalPrice`, whole party, as a string | exact; with Ktemia `bags` set it includes those fees |
| `price.base`, `price.fees[]`, `price.taxes[]`, `price.refundableTaxes` | | omitted (no fare/tax split) |
| `price.additionalServices[]` | | omitted |
| `pricingOptions.*` | | omitted |
| `validatingAirlineCodes` | | omitted (the seller is not the validating carrier) |
| `travelerPricings[].travelerId` | sequence | derived |
| `travelerPricings[].travelerType` | from the request (`ADULT`, `CHILD`, `HELD_INFANT`) | derived |
| `travelerPricings[].associatedAdultId` | infant *n* → adult *n* | derived |
| `travelerPricings[].fareOption` | `"STANDARD"` | derived (the only option searched) |
| `travelerPricings[].price.total` / `.currency` | per-person `price` | exact **only when every traveller is an adult**; omitted otherwise (Ktemia does not split child/infant fares) |
| `fareDetailsBySegment[].segmentId` | segment ids above | derived |
| `fareDetailsBySegment[].cabin` | search: the requested cabin; pricing: `segmentFares[].cabin` | derived on search, exact after pricing; `mixed` cabins omitted |
| `fareDetailsBySegment[].includedCheckedBags.quantity` | `bagFees.checked.firstBag/secondBag.status == included` → 1 or 2 | after pricing |
| `fareDetailsBySegment[].includedCheckedBags.weight`, `.weightUnit` | | omitted |
| `fareDetailsBySegment[].brandedFare` | | omitted (Ktemia fare families are not tied to a booking option) |
| `fareDetailsBySegment[].fareBasis`, `.class`, `.isAllotment`, `.sliceDiceIndicator` | | omitted |
| `fareDetailsBySegment[].additionalServices` | | omitted |
| `ktemia` *(extension)* | `{ "sellers": [{ providerCode, name, price, totalPrice, providerUrl? }], "searchExpiresAt" }` | added; `providerUrl` only after pricing |

### Response: `meta` and `dictionaries`

| Amadeus field | Source | Status |
|---|---|---|
| `meta.count` | number of offers returned | exact |
| `meta.links.self` | | omitted |
| `dictionaries.carriers` | `availableFilters.airlines[].label` | exact (codes not in the filter list are left out of the map) |
| `dictionaries.currencies` | ISO 4217 name table bundled in the library | derived |
| `dictionaries.locations` | search: omitted; pricing: details `airports{}` → `cityCode`, country from the airport lookup cache | after pricing |
| `dictionaries.aircraft` | | omitted (no codes) |

---

## Flight Offers Price (`POST /v1/shopping/flight-offers/pricing`): partly

Re-reads one offer with Ktemia `/flights/details` (1 request). It returns the **current live price from every seller**: a fresh price check, not a fare lock; the seller confirms the final price at checkout. Each call logs this, and the docstring says it too.

| Amadeus field | Source | Status |
|---|---|---|
| `data.type` | `"flight-offers-pricing"` | exact |
| `data.flightOffers[]` | the offer sent in, re-filled from details: price, cabins, bags | exact / after pricing |
| `data.flightOffers[].price.*` | lowest current `bookingOptions[].totalPrice` | exact |
| `data.bookingRequirements` | | omitted (no booking) |
| `included.credit-card-fees`, `.bags`, `.other-services`, `.detailed-fare-rules` | | omitted |
| `warnings[]` | always one: `PRICE_NOT_GUARANTEED` with the explanation | derived |
| `ktemia.sellers[].providerUrl` | `bookingOptions[].providerUrl` | exact; valid for 1 hour |

The offer is identified by its `id`, which carries the Ktemia search token and result id (see the
answers note). Past the 1-hour token life the call raises `ClientError` with code
`SEARCH_EXPIRED` and tells the caller to search again. It does not search again silently.

---

## Airport & City Search (`GET /v1/reference-data/locations`)

Ktemia `GET /flights/airports?query=` (1 request).

| Amadeus field | Source | Status |
|---|---|---|
| request `keyword` | `query` | exact |
| request `subType` (`AIRPORT`, `CITY`, both) | filtered client-side on `allAirports` | exact |
| request `countryCode` | filtered client-side on `countryCode` | exact |
| request `page[limit]`, `page[offset]` | sliced client-side | exact |
| request `sort`, `view` | | ignored |
| `type` | `"location"` | exact |
| `subType` | `allAirports ? "CITY" : "AIRPORT"` | exact |
| `id` | `"C" + code` or `"A" + code`, as Amadeus did | derived |
| `name` | `name` (city name for a `CITY` entry) | exact |
| `detailedName` | `"{city}/{countryCode}: {name}"` | derived |
| `iataCode` | `code` | exact |
| `timeZoneOffset` | IANA `timezone` → offset now, `+01:00` | derived |
| `address.cityName`, `.countryName`, `.countryCode` | `city`, `country`, `countryCode` | exact |
| `address.cityCode` | `CITY`: `code`; `AIRPORT`: | omitted for airports |
| `address.regionCode`, `.stateCode` | | omitted (Ktemia has the region *name*) |
| `geoCode` | | omitted |
| `analytics.travelers.score` | | omitted |
| `self` | | omitted |

`GET /v1/reference-data/locations/{id}` decodes the id, queries the code and returns the exact-code match,
or `NotFoundError`.

Not covered: Airport Nearest Relevant (`by geocode`) and City Search raise `NotSupportedError`.

---

## Airline Code Lookup (`GET /v1/reference-data/airlines`)

Ktemia `GET /flights/airlines?query=<code>`, **1 request per code** (Ktemia looks up one query at a time).

| Amadeus field | Source | Status |
|---|---|---|
| request `airlineCodes` (IATA) | one query per code, exact-code match kept | exact |
| request `airlineCodes` (3-letter ICAO) | | not supported: skipped, and listed in `warnings[]` |
| request with no `airlineCodes` (all airlines) | | `ClientError`, because Ktemia cannot list every airline |
| `type` | `"airline"` | exact |
| `iataCode` | `code` | exact |
| `businessName`, `commonName` | `name` (same value in both) | exact |
| `icaoCode` | | omitted |

---

## Hotel List (`GET /v1/reference-data/locations/hotels/by-city`)

Amadeus lists hotels with no dates; Ktemia only finds hotels through a dated search. The library:
`cityCode` → `/hotels/locations?query=` (city match) → `/hotels/search` for a fixed reference stay
(30 days out, 1 night, 2 adults) → first results page. That is **3 requests**, cached for the process.

| Amadeus field | Source | Status |
|---|---|---|
| request `cityCode` | location lookup, keep `locationType == city` | derived |
| request `ratings` | `minStars` (lowest value sent) | exact |
| request `radius`, `radiusUnit`, `chainCodes`, `amenities`, `hotelSource` | | ignored, with a warning |
| `hotelId` | `"K" + base36(Ktemia hotelId)`, 8 chars, padded | derived, reversible (fits Ktemia ids up to 78 billion; today's are ~1 billion) |
| `name` | `name` | exact |
| `iataCode` | request `cityCode` | derived |
| `geoCode.latitude`, `.longitude` | `location.lat`, `location.lng` | exact |
| `address.countryCode` | destination `countryCode` | exact |
| `chainCode`, `dupeId`, `distance`, `lastUpdate` | | omitted |

`by-geocode` and `by-hotels` raise `NotSupportedError` in v1.

## Hotel Search (`GET /v3/shopping/hotel-offers`)

Ktemia [`GET /hotels/price`](https://www.ktemia.com/docs/api/hotels/price/) per hotel id, **1 request per hotel**, 10–20 seconds each because prices are read live. `hotelIds` is capped at 10 per call by default (`Client(max_hotels_per_call=...)`). Searching by city with [`POST /hotels/search`](https://www.ktemia.com/docs/api/hotels/search/) is cheaper whenever the ids came from Hotel List anyway.

| Amadeus field | Source | Status |
|---|---|---|
| request `hotelIds` | decoded `K…` ids | exact; non-`K` ids → `ClientError` explaining ids must come from Hotel List |
| request `checkInDate`, `checkOutDate`, `adults`, `roomQuantity` | `checkin`, `checkout`, `adults`, `rooms` | exact |
| request `currency`, `priceRange`, `paymentPolicy`, `boardType`, `countryOfResidence`, `lang` | | ignored, with a warning |
| `type` | `"hotel-offers"` | exact |
| `available` | `available` | exact |
| `hotel.hotelId`, `.name`, `.latitude`, `.longitude` | `hotelId`, `property.name`, `property.location.lat/lng` | exact |
| `hotel.cityCode`, `.chainCode`, `.dupeId` | | omitted |
| `offers[].id` | `K` + hotel + stay encoded in `[A-Z0-9]` | derived; carries everything needed to re-price, no token, no expiry |
| `offers[].checkInDate`, `.checkOutDate` | `stay.checkin`, `stay.checkout` | exact |
| `offers[].roomQuantity` | `stay.rooms` | exact |
| `offers[].guests.adults` | `stay.adults` | exact |
| `offers[].price.currency` | price `currency` | exact |
| `offers[].price.base` | `price.amount` (before tax) | exact |
| `offers[].price.total` | `totalPrice.amount` (with tax) | exact |
| `offers[].price.taxes[]`, `.markups`, `.variations` | | omitted |
| `offers[].boardType` | `"BREAKFAST"` only when `freebies` names breakfast | derived |
| `offers[].policies.cancellations` | | omitted (Ktemia knows "free cancellation", not the deadline the schema needs) |
| `offers[].rateCode` *(schema-required)* | | omitted |
| `offers[].room` *(schema-required)* | | omitted (`/hotels/price` has no room type) |
| `offers[].rateFamilyEstimated`, `.commission`, `.category`, `.description` | | omitted |
| `ktemia` *(extension)* | `{ provider, rateType, freebies, optionCount }` | added |

`GET /v3/shopping/hotel-offers/{offerId}` decodes the offer id and calls `/hotels/price` again
(1 request): the current price, not a held rate.

---

## Not supported (raise `NotSupportedError`, a subclass of `ResponseError`)

| Amadeus API | Message carries |
|---|---|
| Flight Create Orders, Flight Order Management | booking is not available; `ktemia.sellers[].providerUrl` from the offer when it was priced in the last hour, otherwise how to get one |
| Hotel Booking v1/v2 | booking is not available; how to get the seller link (`/hotels/details`) |
| Flight Cheapest Date Search, Flight Inspiration Search | "later; open an issue if you need it" |
| Everything else (Trip Parser, POIs, Tours, Transfers, analytics, predictions, seat maps, …) | the API name |

## Errors

| Ktemia | Python class (matches the Amadeus SDK) | Notes |
|---|---|---|
| `401 MISSING_API_KEY` / invalid key | `AuthenticationError` | |
| `400 UNSUPPORTED_COUNTRY`, other 400s | `ClientError` | `code` and `detail` carry the Ktemia code |
| `404 NO_RESULTS` | empty `data` list, as Amadeus returned | not an exception |
| `410 SEARCH_EXPIRED` | `ClientError` | |
| `429 RATE_LIMIT_EXCEEDED` | retried once after `Retry-After`, then `ClientError` | |
| `429 QUOTA_EXCEEDED` | `QuotaExceededError(ClientError)` | never retried |
| `5xx` | `ServerError` | |
| connection failures | `NetworkError` | |
