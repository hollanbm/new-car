# new-car inventory

Your job is to build an inventory of vehicles, and rank them from 1->100.

When given a listing, research the vehicle and determine if the car is a good buy or not.

## Rankings

Store the rankings in a markdown file, named `<model>.md`

```markdown
| Make | Model | Trim | VIN | Asking Price | Opening Offer | Description | Listing | Monthly Payment | Score |
|------|-------|------|-----|--------------|---------------|-------------|-------|---------|-----------------|
|      |       |      |     |              |               |             |       |         |                 |
|      |       |      |     |              |               |             |       |         |                 |
|      |       |      |     |              |               |             |       |         |                 |
```

When updating the rankings, sort the table by highest score first


### Requirements

1. Black interior
2. Leather Seats
3. Apple Carplay
4. Head-up display (HUD)
5. All Wheel Drive (AWD)
6. Clean title
7. Personal Use Vehicle
8. Remote start
9. Mileage < 60000

### Strong Preferences

1. Black Exterior
2. White Exterior
3. No accident or damage history
4. 360° surround-view camera
5. Digital rearview mirror
6. Mileage < 30000

### Monthly Payment

Calculate the monthly payment assuming a 25k downpayment and 6% sales tax, over a 60 month term

### Scoring

| Category | Weight | What I evaluate |
|---|---:|---|
| Market value | **25** | Asking price compared with equivalent vehicles |
| Vehicle history | **20** | Accidents, title, ownership, maintenance and usage |
| Features and configuration | **15** | Required equipment, trim, packages and colors |
| Mileage and age | **15** | Total mileage, annual mileage and remaining useful life |
| Warranty and reliability | **10** | Factory warranty, CPO, known problems and recalls |
| Cost of ownership | **10** | Depreciation, insurance, fuel, maintenance and financing |
| Dealer and logistics | **5** | Dealer reputation, fees, distance and transportation |
| **Total** | **100** | |