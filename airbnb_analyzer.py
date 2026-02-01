# Airbnb Data Analyzer - Local Only
import pandas as pd
import numpy as np
import json
import streamlit as st

# Load Airbnb data (JSON Lines format)
def load_airbnb_data():
    """Load Airbnb data from JSON Lines file."""
    data = []
    with open("airbnb_data/airbnb_embeddings.json", "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return pd.DataFrame(data)

@st.cache_data
def get_airbnb_data():
    """Cached version of Airbnb data loading."""
    return load_airbnb_data()

def analyze_airbnb_query(query: str, data: pd.DataFrame):
    """Analyze Airbnb queries using local data only."""
    query_lower = query.lower()
    
    # Price analysis
    if "price" in query_lower and "average" in query_lower:
        avg_price = data['price'].mean()
        return {
            "text": f"The average price of Airbnb listings is ${avg_price:.2f}",
            "tool_name": "LocalAnalyzer",
            "tool_type": "price_analysis"
        }
    
    # Neighborhood analysis
    elif "neighborhood" in query_lower or "area" in query_lower:
        # Check for various neighborhood column names
        neighborhood_cols = [col for col in data.columns if any(term in col.lower() for term in ['neighbourhood', 'neighborhood', 'area', 'location', 'city', 'region'])]
        
        if neighborhood_cols:
            result = f"Found location-related columns: {', '.join(neighborhood_cols)}\n\n"
            
            # Try each column to find one with good data
            for col in neighborhood_cols:
                if col in data.columns:
                    location_data = data[col].dropna()
                    if len(location_data) > 0:
                        location_counts = location_data.value_counts().head(10)
                        
                        result += f"**Top 10 {col.replace('_', ' ').title()}:**\n"
                        for location, count in location_counts.items():
                            result += f"• {location}: {count} listings\n"
                        
                        result += f"\nTotal unique locations: {len(location_counts)}\n"
                        result += f"Total listings with location data: {len(location_data)}"
                        
                        return {
                            "text": result,
                            "tool_name": "LocalAnalyzer", 
                            "tool_type": "neighborhood_analysis"
                        }
            
            result += "No valid location data found in available columns"
            return {
                "text": result,
                "tool_name": "LocalAnalyzer",
                "tool_type": "neighborhood_analysis"
            }
        else:
            # Show available columns to help user
            result = f"No neighborhood/area columns found. Available columns include:\n"
            location_related = [col for col in data.columns if any(term in col.lower() for term in ['address', 'location', 'city', 'state', 'country', 'zip', 'postal'])]
            if location_related:
                result += f"Location-related: {', '.join(location_related)}\n"
            else:
                # Show first 10 columns as examples
                result += f"First 10 columns: {', '.join(list(data.columns)[:10])}"
            
            return {
                "text": result,
                "tool_name": "LocalAnalyzer",
                "tool_type": "neighborhood_analysis"
            }
    
    # Property type analysis
    elif "property type" in query_lower or "type" in query_lower:
        if 'property_type' in data.columns:
            property_counts = data['property_type'].value_counts()
            result = "Property types:\n"
            for prop_type, count in property_counts.items():
                result += f"- {prop_type}: {count} listings\n"
            return {
                "text": result,
                "tool_name": "LocalAnalyzer",
                "tool_type": "property_analysis"
            }
        else:
            return {
                "text": "Property type data not available in the current dataset",
                "tool_name": "LocalAnalyzer",
                "tool_type": "property_analysis"
            }
    
    # Price range analysis
    elif "price" in query_lower and ("above" in query_lower or "over" in query_lower or "more than" in query_lower or ">" in query_lower):
        # Extract price number from query
        import re
        price_match = re.search(r'(\$?\d+)', query)
        
        if price_match:
            price_threshold = int(price_match.group(1).replace('$', ''))
            
            if 'price' in data.columns:
                high_price_properties = data[data['price'] > price_threshold]
                
                if len(high_price_properties) > 0:
                    avg_price = high_price_properties['price'].mean()
                    max_price = high_price_properties['price'].max()
                    min_price = high_price_properties['price'].min()
                    
                    result = f"Found **{len(high_price_properties)}** properties with prices above ${price_threshold}:\n\n"
                    result += f"Price range: ${min_price} - ${max_price}\n"
                    result += f"Average price: ${avg_price:.2f}\n\n"
                    result += "Top 5 most expensive properties:\n"
                    
                    # Get name and other relevant columns
                    name_col = 'name' if 'name' in data.columns else data.columns[0]
                    property_type_col = 'property_type' if 'property_type' in data.columns else None
                    room_type_col = 'room_type' if 'room_type' in data.columns else None
                    
                    top_properties = high_price_properties.nlargest(5, 'price')
                    for idx, (_, prop) in enumerate(top_properties.iterrows(), 1):
                        name = str(prop[name_col])[:50] + "..." if len(str(prop[name_col])) > 50 else str(prop[name_col])
                        result += f"{idx}. {name} - ${prop['price']}/night"
                        
                        if property_type_col and prop[property_type_col]:
                            result += f" - {prop[property_type_col]}"
                        if room_type_col and prop[room_type_col]:
                            result += f" ({prop[room_type_col]})"
                        result += "\n"
                    
                    return {
                        "text": result,
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "price_range_analysis"
                    }
                else:
                    return {
                        "text": f"No properties found with prices above ${price_threshold}",
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "price_range_analysis"
                    }
            else:
                return {
                    "text": "Price data not available in the current dataset",
                    "tool_name": "LocalAnalyzer",
                    "tool_type": "price_range_analysis"
                }
        else:
            return {
                "text": "Could not extract price number from your query. Please specify a price like 'above $100' or 'over 200'",
                "tool_name": "LocalAnalyzer",
                "tool_type": "price_range_analysis"
            }
    
    # Price range analysis (below/under)
    elif "price" in query_lower and ("below" in query_lower or "under" in query_lower or "less than" in query_lower or "<" in query_lower):
        # Extract price number from query
        import re
        price_match = re.search(r'(\$?\d+)', query)
        
        if price_match:
            price_threshold = int(price_match.group(1).replace('$', ''))
            
            if 'price' in data.columns:
                low_price_properties = data[data['price'] < price_threshold]
                
                if len(low_price_properties) > 0:
                    avg_price = low_price_properties['price'].mean()
                    max_price = low_price_properties['price'].max()
                    min_price = low_price_properties['price'].min()
                    
                    result = f"Found **{len(low_price_properties)}** properties with prices below ${price_threshold}:\n\n"
                    result += f"Price range: ${min_price} - ${max_price}\n"
                    result += f"Average price: ${avg_price:.2f}\n\n"
                    result += "Top 5 most affordable properties:\n"
                    
                    # Get name and other relevant columns
                    name_col = 'name' if 'name' in data.columns else data.columns[0]
                    property_type_col = 'property_type' if 'property_type' in data.columns else None
                    room_type_col = 'room_type' if 'room_type' in data.columns else None
                    
                    top_properties = low_price_properties.nsmallest(5, 'price')
                    for idx, (_, prop) in enumerate(top_properties.iterrows(), 1):
                        name = str(prop[name_col])[:50] + "..." if len(str(prop[name_col])) > 50 else str(prop[name_col])
                        result += f"{idx}. {name} - ${prop['price']}/night"
                        
                        if property_type_col and prop[property_type_col]:
                            result += f" - {prop[property_type_col]}"
                        if room_type_col and prop[room_type_col]:
                            result += f" ({prop[room_type_col]})"
                        result += "\n"
                    
                    return {
                        "text": result,
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "price_range_analysis"
                    }
                else:
                    return {
                        "text": f"No properties found with prices below ${price_threshold}",
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "price_range_analysis"
                    }
            else:
                return {
                    "text": "Price data not available in the current dataset",
                    "tool_name": "LocalAnalyzer",
                    "tool_type": "price_range_analysis"
                }
        else:
            return {
                "text": "Could not extract price number from your query. Please specify a price like 'below $100' or 'under 200'",
                "tool_name": "LocalAnalyzer",
                "tool_type": "price_range_analysis"
            }

    # Average review scores
    elif "average" in query_lower and "review" in query_lower and ("score" in query_lower or "rating" in query_lower):
        # Check what review columns are available
        review_cols = [col for col in data.columns if 'review' in col.lower()]
        
        if 'review_scores' in data.columns:
            review_scores_data = data['review_scores'].dropna()
            
            if len(review_scores_data) > 0:
                first_score = review_scores_data.iloc[0]
                
                if isinstance(first_score, dict):
                    # Look for rating keys in dictionaries
                    rating_keys = ['rating', 'review_scores_rating', 'overall_rating', 'score']
                    found_key = None
                    
                    for key in rating_keys:
                        if key in first_score:
                            found_key = key
                            break
                    
                    if found_key:
                        # Extract all valid ratings
                        ratings = []
                        for score_dict in review_scores_data:
                            if isinstance(score_dict, dict) and found_key in score_dict:
                                try:
                                    ratings.append(float(score_dict[found_key]))
                                except (ValueError, TypeError):
                                    continue
                        
                        if ratings:
                            avg_rating = sum(ratings) / len(ratings)
                            min_rating = min(ratings)
                            max_rating = max(ratings)
                            
                            result = f"**Average Review Score Analysis**\n\n"
                            result += f"Total ratings analyzed: **{len(ratings)}**\n"
                            result += f"Average rating: **{avg_rating:.2f}**\n"
                            result += f"Rating range: **{min_rating:.1f} - {max_rating:.1f}**\n\n"
                            
                            # Rating distribution
                            excellent = len([r for r in ratings if r >= 90])
                            good = len([r for r in ratings if 80 <= r < 90])
                            average = len([r for r in ratings if 70 <= r < 80])
                            poor = len([r for r in ratings if r < 70])
                            
                            result += f"**Rating Distribution:**\n"
                            result += f"• Excellent (90+): {excellent} ({(excellent/len(ratings)*100):.1f}%)\n"
                            result += f"• Good (80-89): {good} ({(good/len(ratings)*100):.1f}%)\n"
                            result += f"• Average (70-79): {average} ({(average/len(ratings)*100):.1f}%)\n"
                            result += f"• Poor (<70): {poor} ({(poor/len(ratings)*100):.1f}%)"
                            
                            return {
                                "text": result,
                                "tool_name": "LocalAnalyzer",
                                "tool_type": "average_review_analysis"
                            }
                        else:
                            return {
                                "text": f"No valid numeric ratings found in '{found_key}' field",
                                "tool_name": "LocalAnalyzer",
                                "tool_type": "average_review_analysis"
                            }
                    else:
                        return {
                            "text": f"No rating key found in review_scores dictionaries. Available keys: {list(first_score.keys())}",
                            "tool_name": "LocalAnalyzer",
                            "tool_type": "average_review_analysis"
                        }
                elif isinstance(first_score, (int, float)):
                    # Direct numeric scores
                    ratings = review_scores_data.astype(float).tolist()
                    avg_rating = sum(ratings) / len(ratings)
                    min_rating = min(ratings)
                    max_rating = max(ratings)
                    
                    result = f"**Average Review Score Analysis**\n\n"
                    result += f"Total ratings analyzed: **{len(ratings)}**\n"
                    result += f"Average rating: **{avg_rating:.2f}**\n"
                    result += f"Rating range: **{min_rating:.1f} - {max_rating:.1f}**\n\n"
                    
                    # Rating distribution
                    excellent = len([r for r in ratings if r >= 90])
                    good = len([r for r in ratings if 80 <= r < 90])
                    average = len([r for r in ratings if 70 <= r < 80])
                    poor = len([r for r in ratings if r < 70])
                    
                    result += f"**Rating Distribution:**\n"
                    result += f"• Excellent (90+): {excellent} ({(excellent/len(ratings)*100):.1f}%)\n"
                    result += f"• Good (80-89): {good} ({(good/len(ratings)*100):.1f}%)\n"
                    result += f"• Average (70-79): {average} ({(average/len(ratings)*100):.1f}%)\n"
                    result += f"• Poor (<70): {poor} ({(poor/len(ratings)*100):.1f}%)"
                    
                    return {
                        "text": result,
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "average_review_analysis"
                    }
                else:
                    return {
                        "text": f"review_scores data type: {type(first_score)}. Cannot calculate average.",
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "average_review_analysis"
                    }
            else:
                return {
                    "text": "No review_scores data available",
                    "tool_name": "LocalAnalyzer",
                    "tool_type": "average_review_analysis"
                }
        else:
            return {
                "text": "review_scores column not found",
                "tool_name": "LocalAnalyzer",
                "tool_type": "average_review_analysis"
            }
    
    # Review score analysis
    elif "review" in query_lower and ("score" in query_lower or "rating" in query_lower):
        # Check what review columns are available
        review_cols = [col for col in data.columns if 'review' in col.lower()]
        
        if review_cols:
            result = f"Found review-related columns: {', '.join(review_cols)}\n\n"
            
            # Try to extract rating from review_scores column
            if 'review_scores' in data.columns:
                review_scores_data = data['review_scores'].dropna()
                
                if len(review_scores_data) > 0:
                    # Check if review_scores is a dictionary/string that needs parsing
                    first_score = review_scores_data.iloc[0]
                    
                    if isinstance(first_score, dict):
                        # If it's a dictionary, look for rating keys
                        rating_keys = ['rating', 'review_scores_rating', 'overall_rating', 'score']
                        found_key = None
                        
                        for key in rating_keys:
                            if key in first_score:
                                found_key = key
                                break
                        
                        if found_key:
                            # Extract ratings from dictionaries
                            ratings = []
                            for score_dict in review_scores_data:
                                if isinstance(score_dict, dict) and found_key in score_dict:
                                    try:
                                        ratings.append(float(score_dict[found_key]))
                                    except (ValueError, TypeError):
                                        continue
                            
                            if ratings:
                                high_score_threshold = 90
                                high_ratings = [r for r in ratings if r >= high_score_threshold]
                                
                                result += f"Found {len(ratings)} valid ratings from '{found_key}' field\n"
                                result += f"Average rating: {sum(ratings)/len(ratings):.1f}\n"
                                result += f"Properties with high scores (≥{high_score_threshold}): {len(high_ratings)}\n\n"
                                
                                if high_ratings:
                                    result += f"High score range: {min(high_ratings):.1f} - {max(high_ratings):.1f}\n"
                                    result += f"Percentage of high-rated properties: {(len(high_ratings)/len(ratings)*100):.1f}%"
                                
                                return {
                                    "text": result,
                                    "tool_name": "LocalAnalyzer",
                                    "tool_type": "review_analysis"
                                }
                        else:
                            result += f"review_scores contains dictionaries but no rating key found. Available keys: {list(first_score.keys())}"
                    elif isinstance(first_score, (int, float)):
                        # If it's already a numeric score
                        ratings = review_scores_data.astype(float).tolist()
                        high_score_threshold = 90
                        high_ratings = [r for r in ratings if r >= high_score_threshold]
                        
                        result += f"Found {len(ratings)} numeric ratings\n"
                        result += f"Average rating: {sum(ratings)/len(ratings):.1f}\n"
                        result += f"Properties with high scores (≥{high_score_threshold}): {len(high_ratings)}\n\n"
                        
                        if high_ratings:
                            result += f"High score range: {min(high_ratings):.1f} - {max(high_ratings):.1f}\n"
                            result += f"Percentage of high-rated properties: {(len(high_ratings)/len(ratings)*100):.1f}%"
                        
                        return {
                            "text": result,
                            "tool_name": "LocalAnalyzer",
                            "tool_type": "review_analysis"
                        }
                    else:
                        result += f"review_scores data type: {type(first_score)}. Sample value: {str(first_score)[:100]}"
            
            # Fallback to number_of_reviews if available
            elif 'number_of_reviews' in data.columns:
                review_counts = data['number_of_reviews'].dropna()
                if len(review_counts) > 0:
                    high_review_threshold = 50
                    high_review_properties = data[data['number_of_reviews'] >= high_review_threshold]
                    
                    result += f"Using number_of_reviews as proxy for quality\n"
                    result += f"Properties with many reviews (≥{high_review_threshold}): {len(high_review_properties)}\n"
                    result += f"Average number of reviews: {review_counts.mean():.1f}\n"
                    result += f"Max reviews: {review_counts.max()}"
                    
                    return {
                        "text": result,
                        "tool_name": "LocalAnalyzer",
                        "tool_type": "review_analysis"
                    }
            
            return {
                "text": result + "\nUnable to extract rating information from available review columns.",
                "tool_name": "LocalAnalyzer",
                "tool_type": "review_analysis"
            }
        else:
            return {
                "text": f"No review-related columns found. Available columns: {', '.join(list(data.columns)[:10])}...",
                "tool_name": "LocalAnalyzer",
                "tool_type": "review_analysis"
            }
    
    # Default response
    else:
        return {
            "text": f"I can help with questions about prices, neighborhoods, property types, and review scores. Your query was: '{query}'",
            "tool_name": "LocalAnalyzer",
            "tool_type": "general_help"
        }

# Example questions
METRICS_QS = [
    "What is the average price of Airbnb listings?",
    "What is the average review score?",
    "How many listings are in each neighborhood?",
    "What is the most common property type?",
    "Which host has the most listings?",
    "Show me price distribution by room type"
]

CONVO_QS = [
    "Find listings with ocean view",
    "Show me pet-friendly properties",
    "Tell me about luxury apartments",
    "What budget-friendly options are available?",
    "Find properties with high review scores"
]

# Sidebar
with st.sidebar:
    st.header(":material/settings: Configuration")
    st.info("🏠 Local Airbnb Data Analyzer")
    st.text_input("Data Source:", "airbnb_embeddings.json", disabled=True)
    
    st.divider()
    
    st.subheader(":material/search: Available Analyses")
    st.write("• Price analysis")
    st.write("• Neighborhood breakdown") 
    st.write("• Property type distribution")
    st.write("• Review score analysis")
    
    st.divider()
    debug_mode = st.checkbox("🐛 Debug Mode", value=False)
    
    if st.button(":material/refresh: Reset Chat"):
        st.session_state.messages = []
        st.rerun()

# Main
st.title(":material/apartment: Airbnb Data Analysis")
st.write("Analyzing **local Airbnb data** with 5,555 listings from JSON file.")

# Load data
data = get_airbnb_data()

# Data status
col1, col2 = st.columns(2)
with col1:
    st.success(f"🏠 Listings: **{len(data)}** records")
with col2:
    st.info(f"📊 Columns: **{len(data.columns)}** fields")

# Display sample data
with st.expander("📋 Sample Airbnb Data", expanded=False):
    st.dataframe(data.head(3)[['name', 'price', 'property_type', 'room_type']], use_container_width=True)

# Initialize chat
st.session_state.setdefault("messages", [])

# Example questions
with st.container(border=True):
    st.markdown("### :material/help: Example Questions")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**:material/query_stats: Price & Metrics**")
        if (q := st.selectbox("Metrics Question", ["Select a question..."] + METRICS_QS, key="m", label_visibility="collapsed")) != "Select a question...":
            if st.button(":material/send: Ask", key="am", use_container_width=True):
                st.session_state.pending = q
                st.rerun()
    with col2:
        st.markdown("**:material/search: Property Search**")
        if (q := st.selectbox("Property Question", ["Select a question..."] + CONVO_QS, key="c", label_visibility="collapsed")) != "Select a question...":
            if st.button(":material/send: Ask", key="ac", use_container_width=True):
                st.session_state.pending = q
                st.rerun()

# Custom question input
with st.container(border=True):
    st.markdown("### :material/edit: Ask Your Own Question")
    custom_question = st.text_input(
        "Type your question about Airbnb data:",
        placeholder="e.g., Show me properties under $100, What are the most popular neighborhoods?",
        key="custom_question"
    )
    if st.button(":material/send: Ask Custom Question", key="custom_ask", use_container_width=True):
        if custom_question.strip():
            st.session_state.pending = custom_question.strip()
            st.rerun()
        else:
            st.warning("Please enter a question before clicking Ask.")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg['role']):
        if msg['role'] == 'assistant':
            st.caption(f":material/build: Tool: **{msg.get('tool_name', 'Unknown')}**")
        
        if msg.get('content'):
            st.markdown(msg['content'])
        
        if debug_mode and msg.get('analysis'):
            with st.expander("🐛 Debug Analysis"):
                st.json(msg['analysis'])

# Handle input
user_input = st.session_state.pop('pending', None) or st.chat_input("Ask about Airbnb data...")

if user_input:
    # Add user message
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Get analysis
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            result = analyze_airbnb_query(user_input, data)
        
        # Display result
        st.caption(f":material/build: Tool: **{result['tool_name']}** (`{result['tool_type']}`)")
        st.markdown(result["text"])
        
        if debug_mode:
            with st.expander("🐛 Debug Analysis"):
                st.json(result)
        
        # Add to history
        msg = {
            "role": "assistant",
            "content": result["text"],
            "tool_name": result["tool_name"],
            "tool_type": result["tool_type"],
            "analysis": result if debug_mode else None
        }
        st.session_state.messages.append(msg)

st.divider()
st.caption(":material/apartment: Airbnb Data Analyzer | Local Analysis Only")
