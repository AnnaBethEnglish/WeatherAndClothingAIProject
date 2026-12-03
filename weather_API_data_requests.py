"""
Outfit advisor: gets current weather for a city and recommends what to wear
using simple built-in rules (no AI API or API key needed).

Setup:
    pip install requests

Usage:
    python outfit_advisor.py "Chicago"
"""

import sys
import requests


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
                       "wind_speed_10m,relative_humidity_2m",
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
        "temp_f": data["current"]["temperature_2m"],
        "feels_like_f": data["current"]["apparent_temperature"],
        "precip_mm": data["current"]["precipitation"],
        "wind_kmh": data["current"]["wind_speed_10m"],
        "humidity_pct": data["current"]["relative_humidity_2m"],
        "high_f": data["daily"]["temperature_2m_max"][0],
        "low_f": data["daily"]["temperature_2m_min"][0],
        "rain_chance_pct": data["daily"]["precipitation_probability_max"][0],
    }


def recommend_outfit(w: dict) -> str:
    """Pick an outfit from the weather using simple temperature/rain/wind rules."""
    feels = w["feels_like_f"]

    # Base layers by "feels like" temperature (°F)
    if feels <= 23:
        top, bottom, outer, shoes = "thermal base layer + warm sweater", "insulated pants", "heavy winter coat", "insulated waterproof boots"
    elif feels <= 41:
        top, bottom, outer, shoes = "long-sleeve shirt + sweater", "jeans or warm pants", "winter coat", "closed boots"
    elif feels <= 53:
        top, bottom, outer, shoes = "long-sleeve shirt", "jeans or chinos", "medium jacket", "sneakers or boots"
    elif feels <= 64:
        top, bottom, outer, shoes = "long-sleeve shirt or light sweater", "jeans or chinos", "light jacket or cardigan", "sneakers"
    elif feels <= 77:
        top, bottom, outer, shoes = "t-shirt", "jeans, chinos, or a skirt", "none needed", "sneakers or flats"
    else:
        top, bottom, outer, shoes = "lightweight breathable t-shirt or tank", "shorts or a light skirt", "none", "sandals or breathable sneakers"

    accessories = []
    if w["rain_chance_pct"] >= 50 or w["precip_mm"] > 0:
        accessories.append("umbrella or rain jacket")
        shoes = "waterproof shoes or boots"
    if w["wind_kmh"] >= 30:
        accessories.append("windbreaker layer")
    if feels <= 41:
        accessories.append("hat, gloves, and scarf")
    if feels >= 71 and w["rain_chance_pct"] < 50:
        accessories.append("sunglasses, sunscreen, and a hat")
    if w["high_f"] - w["low_f"] >= 53:
        accessories.append("extra layer for big temperature swings")

    lines = [
        f"Top: {top}",
        f"Bottom: {bottom}",
        f"Outerwear: {outer}",
        f"Footwear: {shoes}",
    ]
    if accessories:
        lines.append("Extras: " + ", ".join(accessories))
    return "\n".join(lines)


def main():
    city = " ".join(sys.argv[1:]) or input("Enter a city: ").strip()
    try:
        weather = get_weather(city)
        print(f"\nWeather in {weather['location']}: {weather['temp_f']}°F "
              f"(feels like {weather['feels_like_f']}°F), "
              f"high {weather['high_f']}°F / low {weather['low_f']}°F, "
              f"{weather['rain_chance_pct']}% chance of rain\n")
        print(recommend_outfit(weather))
    except (requests.RequestException, ValueError) as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
