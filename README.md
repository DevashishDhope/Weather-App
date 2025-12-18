# Weather AI Application

A minimal, premium-designed weather assistant using React, FastAPI, LangChain, and OpenRouter.

![Weather Forecast UI](./screenshot.png)

## Demo Video
[![Watch the video](https://img.shields.io/badge/YouTube-Video-red?style=for-the-badge&logo=youtube)](YOUR_VIDEO_LINK_HERE)

## Prerequisites
- Node.js & npm (Download from [nodejs.org](https://nodejs.org/))
- Python 3.8+ (Download from [python.org](https://www.python.org/))
- OpenRouter API Key

### How to get an API Key
1. Go to [OpenRouter.ai](https://openrouter.ai/).
2. Click "Sign in" (you can use Google).
3. Go to "Keys" in the menu.
4. Click "Create Key".
5. Name it "WeatherApp" and copy the key (it starts with `sk-or-...`).
6. Paste it into your `backend/.env` file.

## Setup

1.  **Backend Setup**
    - Navigate to `backend` folder.
    - Install dependencies:
      ```bash
      pip install -r requirements.txt
      ```
    - **Important**: Open `.env` and add your OpenRouter API key:
      ```env
      OPENROUTER_API_KEY=sk-or-v1-...
      ```
    - Start the server:
      ```bash
      python main.py
      ```
      The backend runs on `http://localhost:8000`.

2.  **Frontend Setup**
    - Navigate to `frontend` folder.
    - Install dependencies (if not already):
      ```bash
      npm install
      ```
    - Start the dev server:
      ```bash
      npm run dev
      ```
    - Open `http://localhost:5173` in your browser.

## Features
- **Natural Language Handling**: Ask for weather in any city (e.g., "How's the weather in London today?").
- **Robust Logic**: Uses a dual-stage backend (LangChain Tools + Manual Fallback) to ensure high reliability.
- **Premium Design**: Modern UI featuring an animated mesh gradient background, glassmorphism, and 'Outfit' typography.
- **Real-time Data**: Powered by the Open-Meteo API.

## Technical Details
- **Frontend**: React (Vite) + Vanilla CSS.
- **Backend**: FastAPI + LangChain.
- **LLM**: OpenRouter (Mistral 7B / Gemini 2.0).
- **Tooling**: API Proxying via Vite to bypass CORS issues.

## Requirements
- Node.js & npm
- Python 3.8+
- OpenRouter API Key (at least $1 balance recommended for stable free-tier routing).

## Usage Examples

### Input
- "What's the weather in Pune?"
- "Weather tokyo today"
- "Is it cold in London?"

### Output
> Weather in Pune: 24.5°C, Wind: 12.3 km/h. It seems like a pleasant day in Pune!
