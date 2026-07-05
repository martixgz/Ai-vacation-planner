import os
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.prebuilt import create_react_agent

# Fetch the key from Streamlit secrets or default environment variables
GEMINI_KEY = st.secrets.get("GOOGLE_API_KEY") or os.environ.get("GOOGLE_API_KEY")

if not GEMINI_KEY:
    st.error("Missing Gemini API Key. Please add 'GOOGLE_API_KEY' to your secrets.toml file.")

# 1. Initialize the Gemini LLM
# Change from gemini-2.0-flash to gemini-2.5-flash-lite
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite", 
    temperature=0.2,
    google_api_key=GEMINI_KEY
)

# 2. Initialize the free browsing tool
search_tool = DuckDuckGoSearchRun()
tools = [search_tool]

# 3. Initialize the modern LangGraph React Agent
agent_executor = create_react_agent(llm, tools)

def browse_travel_info(prompt_modifier: str) -> str:
    """Core AI agent that accepts instructions, browses the web, and returns an answer."""
    try:
        # Invoke the modern agent format
        response = agent_executor.invoke({"messages": [("user", prompt_modifier)]})
        # Extract the last text answer from the agent's message chain
        return response["messages"][-1].content
    except Exception as e:
        return f"Error gathering live web data: {str(e)}"

# --- Page Specific Functions Called by the UI ---

def get_best_times(destination: str) -> str:
    prompt = (
        f"Search the web for current weather forecasts, historical weather trends, "
        f"and major upcoming festivals/events for {destination}. Based on this, "
        f"give a detailed breakdown of the best months/dates to visit."
    )
    return browse_travel_info(prompt)

def get_transport_options(destination: str, transport_mode: str) -> str:
    prompt = (
        f"Browse the internet for real-time travel options to {destination} via {transport_mode}. "
        f"Provide typical pricing estimates and specify booking website names or links."
    )
    return browse_travel_info(prompt)

def get_activities(destination: str, hotel_area: str) -> str:
    prompt = (
        f"Find top-rated events, games, water activities, local clubs, and experiences "
        f"located within a tight radius of the area '{hotel_area}' in {destination}. "
        f"Emphasize distances from this location."
    )
    return browse_travel_info(prompt)