# Airbnb Data Analyzer

A Streamlit application for analyzing local Airbnb data with intelligent query processing.

## Features

- 🏠 **Local Data Analysis**: Works entirely with local Airbnb data (no external connections)
- 💬 **Smart Chat Interface**: Natural language queries about Airbnb properties
- 📊 **Multiple Analysis Types**:
  - Price analysis and range queries
  - Neighborhood/area breakdowns
  - Property type distributions
  - Review score analysis
  - Custom query support

## Quick Start

1. **Setup Environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Prepare Data**:
   - Place your Airbnb data in `airbnb_data/airbnb_embeddings.json`
   - Data should be in JSON Lines format

3. **Run the App**:
   ```bash
   streamlit run airbnb_analyzer.py
   ```

## Available Queries

### Price Analysis
- "What is the average price of Airbnb listings?"
- "Show me properties above $100"
- "Properties under $200"

### Location Analysis
- "How many listings are in each neighborhood?"
- "What are the most popular areas?"

### Property Analysis
- "What is the most common property type?"
- "Show me different property types"

### Review Analysis
- "What is the average review score?"
- "Find properties with high review scores"

## Project Structure

```
chat_pro/
├── airbnb_analyzer.py     # Main Streamlit application
├── airbnb_data/           # Data directory
│   └── airbnb_embeddings.json
├── requirements.txt       # Python dependencies
├── .streamlit/           # Streamlit configuration
│   └── secrets.toml
└── README.md
```

## Data Format

The app expects Airbnb data in JSON Lines format where each line is a JSON object. Key columns include:
- `price`: Property price per night
- `property_type`: Type of property
- `neighbourhood`/`neighborhood`: Location information
- `review_scores`: Review ratings (can be nested objects)

## Technology Stack

- **Streamlit**: Web application framework
- **Pandas**: Data manipulation
- **NumPy**: Numerical operations
- **Python**: Core language

## Configuration

The app is designed to work entirely with local data. No external database connections or API keys required.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.
