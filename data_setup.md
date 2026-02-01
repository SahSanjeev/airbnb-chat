# Data Setup Instructions

## Getting Airbnb Data

Since the data file is too large for GitHub, you'll need to add your own Airbnb data to run the application.

### Option 1: Use Your Own Data
1. Place your Airbnb data file in `airbnb_data/airbnb_embeddings.json`
2. Ensure the data is in JSON Lines format (each line is a JSON object)

### Option 2: Sample Data Structure
Your data should include these key fields for best results:

```json
{"name": "Cozy Studio", "price": 150, "property_type": "Apartment", "neighbourhood": "Downtown", "review_scores": {"rating": 95}, "number_of_reviews": 25}
{"name": "Luxury Villa", "price": 500, "property_type": "House", "neighbourhood": "Beach", "review_scores": {"rating": 98}, "number_of_reviews": 50}
```

### Required Columns for Full Functionality:
- `price`: Property price per night
- `property_type`: Type of property (Apartment, House, etc.)
- `neighbourhood` or similar: Location information
- `review_scores`: Review ratings (can be nested object with 'rating' field)
- `number_of_reviews`: Count of reviews
- `name`: Property name/description

### Data Format Tips:
- Use JSON Lines format (one JSON object per line)
- Ensure consistent column naming
- Handle missing values gracefully (null or empty strings)
- Price should be numeric
- Review scores can be nested objects or direct numbers

Once your data is in place, run:
```bash
streamlit run airbnb_analyzer.py
```
