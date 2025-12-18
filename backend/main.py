import os
import uvicorn
import httpx
import time
import traceback
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8000", "*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: str

# Define the Weather Tool
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city name."""
    try:
        # Using Open-Meteo Geocoding API first
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {"name": city, "count": 1, "language": "en", "format": "json"}
        
        with httpx.Client() as client:
            geo_res = client.get(geocoding_url, params=geo_params)
            geo_data = geo_res.json()
            
        if not geo_data.get("results"):
            return f"Could not find coordinates for city: {city}"
            
        location = geo_data["results"][0]
        lat, lon = location["latitude"], location["longitude"]
        city_name = location["name"]
        
        # Now fetch weather
        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,weather_code,wind_speed_10m",
            "temperature_unit": "celsius"
        }
        
        with httpx.Client() as client:
            weather_res = client.get(weather_url, params=weather_params)
            weather_data = weather_res.json()
            
        current = weather_data.get("current", {})
        temp = current.get("temperature_2m", "N/A")
        wind = current.get("wind_speed_10m", "N/A")
        
        return f"Weather in {city_name}: {temp}°C, Wind: {wind} km/h."
        
    except Exception as e:
        return f"Error fetching weather: {str(e)}"

# Setup LLM and Tools
def get_llm():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not set.")
    
    # Mistral 7B is more likely to work with zero balance on OpenRouter
    return ChatOpenAI(
        model="mistralai/mistral-7b-instruct:free",
        openai_api_key=api_key,
        openai_api_base="https://openrouter.ai/api/v1",
        temperature=0,
        default_headers={
            "HTTP-Referer": "http://localhost:5173",
            "X-Title": "WeatherApp"
        }
    )

@app.post("/chat", response_model=QueryResponse)
async def chat(request: QueryRequest):
    try:
        print(f"DEBUG: Received query: '{request.query}'")
        llm = get_llm()
        tools = [get_weather]
        
        # 1. Attempt Native Tool Calling with Retries
        print("DEBUG: Trying native tool calling...")
        ai_msg = None
        max_retries = 3
        for i in range(max_retries):
            try:
                ai_msg = llm.bind_tools(tools).invoke([HumanMessage(content=request.query)])
                break
            except Exception as e:
                err_str = str(e).lower()
                if "429" in err_str and i < max_retries - 1:
                    print(f"Rate limited. Retrying in 15s... (Attempt {i+1})")
                    time.sleep(15)
                    continue
                print(f"Native tool call failed: {e}")
                break

        # If Native succeeded with tool calls
        if ai_msg and ai_msg.tool_calls:
            print(f"Native Tool triggered: {ai_msg.tool_calls}")
            messages = [HumanMessage(content=request.query), ai_msg]
            for tool_call in ai_msg.tool_calls:
                selected_tool = {"get_weather": get_weather}.get(tool_call["name"].lower())
                if selected_tool:
                    tool_output = selected_tool.invoke(tool_call["args"])
                    messages.append(ToolMessage(content=tool_output, tool_call_id=tool_call["id"]))
            
            final_resp = llm.invoke(messages)
            return QueryResponse(response=final_resp.content)
        
        # If Native succeeded but no tool calls
        if ai_msg and ai_msg.content:
            return QueryResponse(response=ai_msg.content)

        # 2. Manual Fallback: Ask LLM for the city name directly
        print("DEBUG: Using manual fallback parsing...")
        fallback_prompt = f"""You are a weather assistant. The user asked: "{request.query}"
If they are asking for weather, reply ONLY with the city name. 
If they are not asking for weather, reply with your normal helpful answer.
CITY NAME ONLY:"""
        
        fallback_resp = llm.invoke([HumanMessage(content=fallback_prompt)])
        city = fallback_resp.content.strip().replace("City:", "").replace("\"", "")
        
        if len(city) < 30 and any(keyword in request.query.lower() for keyword in ["weather", "temperature", "temp", "cold", "hot"]):
             print(f"Manual fallback identified city: {city}")
             weather_info = get_weather.invoke({"city": city})
             final_prompt = f"The weather info for {city} is: {weather_info}. Summarize this friendly for the user who asked: {request.query}"
             final_summary = llm.invoke([HumanMessage(content=final_prompt)])
             return QueryResponse(response=final_summary.content)
        
        return QueryResponse(response=fallback_resp.content if fallback_resp.content else "I'm having trouble with the AI service. Please try again.")

    except Exception as e:
        traceback.print_exc()
        return QueryResponse(response=f"I encountered an error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
