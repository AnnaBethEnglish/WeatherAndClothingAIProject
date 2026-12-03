"""
Outfit advisor: gets current weather for a city, then asks Claude what to wear.

Setup:
    pip install requests anthropic
    export ANTHROPIC_API_KEY="your-key-here" (Windows: set ANTHROPIC_API_KEY=your-key-here)

Usage:
    python outfit_advisor.py "Chicago"
"""

import sys
import requests
import anthropic

MODEL = "claude-sonnet-5-5"


def get_weather(city: str) -> dict:
    """Look up a city and fetch current weather from Open-Meteo (no API key needed)."""
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=10,
    )
    geo.raise_for_status()
    results = geo.json().get("results")
    if not results:
        raise ValueError(f"Could not find a location named '{city}'.")
    place = results[0]

    wx = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,precipitation,"
                       "wind_speed_10m,relative_humidity_2m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": 1,
        },
        timeout=10,
    )
    wx.raise_for_status()
    data = wx.json()

    return {
        "location": f"{place['name']}, {place.get('country', '')}",
        "temp_c": data["current"]["temperature_2m"],
        "feels_like_c": data["current"]["apparent_temperature"],
        "precip_mm": data["current"]["precipitation"],
        "wind_kmh": data["current"]["wind_speed_10m"],
        "humidity_pct": data["current"]["relative_humidity_2m"],
        "high_c": data["daily"]["temperature_2m_max"][0],
        "low_c": data["daily"]["temperature_2m_min"][0],
        "rain_chance_pct": data["daily"]["precipitation_probability_max"][0],
    }


def get_outfit_advice(weather: dict) -> str:
    """Send the weather to Claude and get an outfit recommendation back."""
    client = anthropic.Anthropic() # reads ANTHROPIC_API_KEY from the environment

    prompt = f"""Here is today's weather for {weather['location']}:
- Current temperature: {weather['temp_c']}°C (feels like {weather['feels_like_c']}°C)
- Today's high/low: {weather['high_c']}°C / {weather['low_c']}°C
- Rain chance: {weather['rain_chance_pct']}% (current precipitation: {weather['precip_mm']} mm)
- Wind: {weather['wind_kmh']} km/h
- Humidity: {weather['humidity_pct']}%

Recommend what to wear today: top, bottom, outerwear, footwear, and any
accessories (umbrella, sunglasses, hat, etc.). Keep it practical and under 100 words."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system="You are a friendly, practical personal stylist who gives weather-appropriate outfit advice.",
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def main():
    city = " ".join(sys.argv[1:]) or input("Enter a city: ").strip()
    try:
        weather = get_weather(city)
        print(f"\nWeather in {weather['location']}: {weather['temp_c']}°C "
              f"(feels like {weather['feels_like_c']}°C)\n")
        print(get_outfit_advice(weather))
    except (requests.RequestException, ValueError, anthropic.APIError) as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
