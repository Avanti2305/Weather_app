from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from dotenv import load_dotenv
import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

load_dotenv()  # Load environment variables

app = FastAPI()

# Mount static files at /frontend (not /)
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

# Serve index.html at root
@app.get("/")
async def root():
    return FileResponse(os.path.join("frontend", "index.html"))

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

class CityRequest(BaseModel):
    city: str

# POST endpoint to accept JSON body and fetch weather
@app.post("/weather")
async def get_weather(data: CityRequest):
    city = data.city
    if not OPENWEATHER_API_KEY:
        raise HTTPException(status_code=500, detail="API key not found")

    url = (
        f"https://api.openweathermap.org/data/2.5/weather?q={city}"
        f"&appid={OPENWEATHER_API_KEY}&units=metric"
    )

    async with httpx.AsyncClient() as client:
        response = await client.get(url)

        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        # ✅ Return the whole OpenWeather JSON response
        return response.json()

