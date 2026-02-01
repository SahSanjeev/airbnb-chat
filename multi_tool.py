
# Multi-Tool Agent Orchestration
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

data = load_airbnb_data()
# Skip Snowflake connection for now - use local data only
IS_SIS = False
session = None
HOST, TOKEN = None, None

# Config
DB_NAME = "AIRBNB"
SCHEMA_NAME = "AIRDATA"
AGENT_NAME = "AIRBNB_AGENT"
AGENT_ENDPOINT = f"/api/v2/databases/{DB_NAME}/schemas/{SCHEMA_NAME}/agents/{AGENT_NAME}:run"

def run_sql(sql):
    """Execute SQL and return dataframe."""
    st.warning("SQL execution disabled - using local data only")
    return None

def _parse_event(event, result):
    # Handle text chunks (streaming response)
    if "text" in event and "content_index" in event:
        result["text"] += event.get("text", "")

    # Handle tool execution (AirbnbAnalyst)
    if event.get("type") == "cortex_analyst_text_to_sql":
        result["tool_name"] = event.get("name", "AirbnbAnalyst")
        result["tool_type"] = event.get("type")

        if "content" in event and isinstance(event["content"], list):
            for content_item in event["content"]:
                if isinstance(content_item, dict) and "json" in content_item:
                    json_data = content_item["json"]
                    if "sql" in json_data:
                        result["sql"] = json_data["sql"]
                    if "result_set" in json_data:
                        result["table_data"] = json_data["result_set"]
                    if "text" in json_data and not result["text"]:
                        result["text"] = json_data["text"]

    # Handle explicit errors
    if event.get("status") == "error" or "error" in event:
        error_msg = event.get("message") or str(event.get("error"))
        if error_msg:
            result["text"] += f"\n\n:material/error: Error: {error_msg}"

def simple_airbnb_query(query: str):
    """Simple query handler for local Airbnb data."""
    query_lower = query.lower()
    
    # Basic keyword-based responses
    if "price" in query_lower and "average" in query_lower:
        avg_price = data['price'].mean()
        return {
            "text": f"The average price of Airbnb listings is ${avg_price:.2f}",
            "tool_name": "LocalAnalyzer",
            "tool_type": "local_analysis"
        }
    
    elif "neighborhood" in query_lower or "area" in query_lower:
        if 'neighbourhood' in data.columns:
            neighborhood_counts = data['neighbourhood'].value_counts().head(5)
            result = "Top 5 neighborhoods by listing count:\n"
            for hood, count in neighborhood_counts.items():
                result += f"- {hood}: {count} listings\n"
            return {
                "text": result,
                "tool_name": "LocalAnalyzer", 
                "tool_type": "local_analysis"
            }
    
    elif "property type" in query_lower or "type" in query_lower:
        if 'property_type' in data.columns:
            property_counts = data['property_type'].value_counts()
            result = "Property types:\n"
            for prop_type, count in property_counts.items():
                result += f"- {prop_type}: {count} listings\n"
            return {
                "text": result,
                "tool_name": "LocalAnalyzer",
                "tool_type": "local_analysis"
            }
    
    else:
        return {
            "text": f"I can help with questions about prices, neighborhoods, and property types. Your query was: '{query}'",
            "tool_name": "LocalAnalyzer",
            "tool_type": "local_analysis"
        }

def call_agent(query: str):
    """Call agent API or fallback to local analysis."""
    # Try local analysis first
    try:
        return simple_airbnb_query(query)
    except Exception as e:
        return {
            "text": f"Error processing query: {str(e)}",
            "tool_name": "Error",
            "tool_type": "error"
        }
            
# Example questions
METRICS_QS = ["What is the average price of Airbnb listings?", "How many listings are in each neighborhood?",
              "What is the most common property type?", "Which host has the most listings?",
              "Show me price distribution by room type", "What is the average review score?"]
CONVO_QS = ["Find listings with ocean view", "Show me pet-friendly properties",
            "Tell me about luxury apartments", "What budget-friendly options are available?",
            "Find properties with high review scores"]

# Sidebar
with st.sidebar:
    st.header(":material/settings: Configuration")
    st.text_input("Database:", DB_NAME, disabled=True)
    st.text_input("Schema:", SCHEMA_NAME, disabled=True)
    st.text_input("Agent:", AGENT_NAME, disabled=True)
    
    st.divider()
    
    st.subheader(":material/search: Cortex Search")
    st.text_input("Service Name:", "AIRBNB_LISTING_SEARCH", disabled=True, key="search_service")
    st.text_input("Database.Schema:", f"{DB_NAME}.{SCHEMA_NAME}", disabled=True, key="search_db")
    
    st.divider()
    
    st.subheader(":material/query_stats: Cortex Analyst")
    st.text_input("Model File:", "airbnb_metrics_model.yaml", disabled=True, key="analyst_model")
    st.text_input("Stage:", "MODELS", disabled=True, key="analyst_stage")
    st.text_input("Database.Schema:", f"{DB_NAME}.{SCHEMA_NAME}", disabled=True, key="analyst_db")
    
    st.divider()
    debug_mode = st.checkbox("🐛 Debug Mode (show API events)", value=False)
    
    if st.button(":material/refresh: Reset Chat"):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    st.caption("Day 27: Multi-Tool Agent Orchestration")

# Main
st.title(":material/apartment: Airbnb Data Analysis")
st.write("Analyzing **local Airbnb data** with 5,555 listings from JSON file.")

# Local data status
st.success("🏠 Using local Airbnb data (5,555 listings)")
st.info("💡 All queries are processed locally - no external agents")

# Check local Airbnb data
col1, col2 = st.columns(2)
with col1:
    st.info(f"🏠 Airbnb Listings: **{len(data)}** records")
with col2:
    st.info(f"📊 Columns: **{len(data.columns)}** fields")

# Display sample data
with st.expander("📋 Sample Airbnb Data", expanded=False):
    st.dataframe(data.head(3), use_container_width=True)

st.session_state.setdefault("messages", [])

# Example questions
with st.container(border=True):
    st.markdown("### :material/help: Example Questions")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**:material/query_stats: Airbnb Metrics** (uses AirbnbAnalyst)")
        if (q := st.selectbox("Metrics Question", ["Select a question..."] + METRICS_QS, key="m", label_visibility="collapsed")) != "Select a question...":
            if st.button(":material/send: Ask", key="am", use_container_width=True):
                st.session_state.pending = q
                st.rerun()
    with col2:
        st.markdown("**:material/search: Property Search** (uses ListingSearch)")
        if (q := st.selectbox("Property Question", ["Select a question..."] + CONVO_QS, key="c", label_visibility="collapsed")) != "Select a question...":
            if st.button(":material/send: Ask", key="ac", use_container_width=True):
                st.session_state.pending = q
                st.rerun()

# Display history
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg['role']):
        if msg['role'] == 'assistant':
            # 1. Show which tool was used (FIRST)
            if msg.get('tool_name') and msg.get('tool_type'):
                st.caption(f":material/build: Tool: **{msg['tool_name']}** (`{msg['tool_type']}`)")
            
        # 2. Show thinking if available (SECOND)
        if msg.get('thinking'):
            with st.expander("🤔 Agent Thinking Process", expanded=False):
                st.warning(msg['thinking'])
        
        # 3. Show text response
        if msg.get('content'):
            st.markdown(msg['content'])
        
        # 4. Show SQL and table data if available (for analyst queries)
        if msg.get('sql'):
            with st.expander(":material/query_stats: Generated SQL", expanded=True):
                st.code(msg['sql'], language="sql")
        
        # SQL execution disabled for local mode
        
        # Debug: show events if enabled
        if debug_mode and msg.get('events'):
            with st.expander(f"🐛 Debug: {len(msg['events'])} API Events"):
                for idx, evt in enumerate(msg['events'], 1):
                    label = evt.get('event') or evt.get('type') or evt.get('status') or ("text" if "text" in evt else "unknown")
                    st.write(f"**Event #{idx}:** `{label}`")
                    st.json(evt)

# Handle input
user_input = st.session_state.pop('pending', None) or st.chat_input("Ask a question about sales data...")

if user_input:
    # Add user message
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("Processing..."):
            result = call_agent(user_input)
        
        # Build message dict
        msg = {
            "role": "assistant",
            "content": result["text"],
            "thinking": result["thinking"],
            "tool_name": result["tool_name"],
            "tool_type": result["tool_type"],
            "sql": result["sql"],
            "table_data": result["table_data"],
            "events": result["events"] if debug_mode else []
        }
        
        # 1. Show which tool was used (FIRST)
        if result["tool_name"] and result["tool_type"]:
            st.caption(f":material/build: Tool: **{result['tool_name']}** (`{result['tool_type']}`)")
        
        # 2. Show thinking if available (SECOND)
        if result["thinking"]:
            with st.expander("🤔 Agent Thinking Process", expanded=True):
                st.warning(result["thinking"])
        
        # 3. Show text response
        if result["text"]:
            st.markdown(result["text"])
        
        # 4. Show SQL if available
        if result["sql"]:
            with st.expander(":material/query_stats: Generated SQL", expanded=True):
                st.code(result["sql"], language="sql")
        
        # SQL execution disabled for local mode
        

        
        # Debug events
        if debug_mode and result["events"]:
            with st.expander(f"🐛 Debug: {len(result['events'])} API Events"):
                for idx, evt in enumerate(result["events"], 1):
                    label = evt.get('event') or evt.get('type') or evt.get('status') or ("text" if "text" in evt else "unknown")
                    st.write(f"**Event #{idx}:** `{label}`")
                    st.json(evt)
        
        st.session_state.messages.append(msg)

st.divider()
st.caption(": Multi-Tool Agent Orchestration | Chat with Sales Data | 30 Days of AI with Streamlit")
