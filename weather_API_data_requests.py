"""
Outfit advisor: gets current weather for a US city and state, then recommends
what to wear using simple built-in rules (no AI API or API key needed).
All temperatures are in Fahrenheit, wind in mph, precipitation in inches.

Setup:
    pip install requests

Usage:
    python outfit_advisor.py                    (prompts for city and state)
    python outfit_advisor.py "Chicago" "IL"     (state can be "IL" or "Illinois")
"""

import sys
import requests

US_STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
    "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii",
    "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
    "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
    "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah",
    "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
    "WI": "Wisconsin", "WY": "Wyoming",
}


# WMO weather codes (used by Open-Meteo) grouped into three precipitation categories
PRECIP_CATEGORIES = {
    "none": [0, 1, 2, 3, 45, 48],                          # clear, cloudy, fog
    "rain": [51, 53, 55, 56, 57, 61, 63, 65, 66, 67,       # drizzle, freezing drizzle, rain,
             80, 81, 82, 95, 96, 99],                      # freezing rain, showers, thunderstorms
    "snow": [71, 73, 75, 77, 85, 86],                      # snow, snow grains, snow showers
}
CODE_TO_PRECIP = {code: cat for cat, codes in PRECIP_CATEGORIES.items() for code in codes}


def precip_category(code: int) -> str:
    """Convert a numeric WMO weather code into 'none', 'rain', or 'snow'."""
    return CODE_TO_PRECIP.get(code, "none")


def normalize_state(state: str) -> str:
    """Accept 'IL' or 'Illinois' (any capitalization) and return the full state name."""
    s = state.strip()
    if s.upper() in US_STATES:
        return US_STATES[s.upper()]
    for full_name in US_STATES.values():
        if full_name.lower() == s.lower():
            return full_name
    raise ValueError(f"'{state}' is not a recognized US state.")


def find_location(city: str, state: str) -> dict:
    """Find the matching US city in the given state using Open-Meteo geocoding."""
    state_name = normalize_state(state)
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 20, "countryCode": "US"},
        timeout=10,
    )
    geo.raise_for_status()
    for place in geo.json().get("results", []):
        if place.get("admin1", "").lower() == state_name.lower():
            return place
    raise ValueError(f"Could not find '{city}' in {state_name}.")


def get_weather(city: str, state: str) -> dict:
    """Fetch current weather and today's forecast in Fahrenheit/mph/inches."""
    place = find_location(city, state)

    wx = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,precipitation,"
                       "wind_speed_10m,relative_humidity_2m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
            "precipitation_unit": "inch",
            "timezone": "auto",
            "forecast_days": 1,
        },
        timeout=10,
    )
    wx.raise_for_status()
    data = wx.json()

    return {
        "location": f"{place['name']}, {place['admin1']}",
        "temp_f": data["current"]["temperature_2m"],
        "feels_like_f": data["current"]["apparent_temperature"],
        "precip_in": data["current"]["precipitation"],
        "wind_mph": data["current"]["wind_speed_10m"],
        "humidity_pct": data["current"]["relative_humidity_2m"],
        "high_f": data["daily"]["temperature_2m_max"][0],
        "low_f": data["daily"]["temperature_2m_min"][0],
        "rain_chance_pct": data["daily"]["precipitation_probability_max"][0],
        "precip_type": precip_category(data["current"]["weather_code"]),
    }


def recommend_outfit(w: dict) -> str:
    """Pick an outfit from the weather using simple temperature/rain/wind rules (°F)."""
    feels = w["feels_like_f"]

    # Base layers by "feels like" temperature (°F)
    if feels <= 23:
        top, bottom, outer, shoes = "thermal base layer + warm sweater", "insulated pants", "heavy winter coat", "insulated waterproof boots"
    elif feels <= 41:
        top, bottom, outer, shoes = "long-sleeve shirt + sweater", "jeans or warm pants", "winter coat", "closed boots"
    elif feels <= 54:
        top, bottom, outer, shoes = "long-sleeve shirt", "jeans or chinos", "medium jacket", "sneakers or boots"
    elif feels <= 64:
        top, bottom, outer, shoes = "long-sleeve shirt or light sweater", "jeans or chinos", "light jacket or cardigan", "sneakers"
    elif feels <= 77:
        top, bottom, outer, shoes = "t-shirt", "jeans, chinos, or a skirt", "none needed", "sneakers or flats"
    else:
        top, bottom, outer, shoes = "lightweight breathable t-shirt or tank", "shorts or a light skirt", "none", "sandals or breathable sneakers"

    accessories = []
    ptype = w["precip_type"]
    if ptype == "snow":
        accessories.append("waterproof outer layer for snow")
        shoes = "waterproof insulated boots"
    elif ptype == "rain" or w["rain_chance_pct"] >= 50 or w["precip_in"] > 0:
        accessories.append("umbrella or rain jacket")
        shoes = "waterproof shoes or boots"
    if w["wind_mph"] >= 19:
        accessories.append("windbreaker layer")
    if feels <= 41:
        accessories.append("hat, gloves, and scarf")
    if feels >= 72 and w["rain_chance_pct"] < 50:
        accessories.append("sunglasses, sunscreen, and a hat")
    if w["high_f"] - w["low_f"] >= 20:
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
    if len(sys.argv) >= 3:
        city, state = sys.argv[1], sys.argv[2]
    else:
        city = input("Enter a city: ").strip()
        state = input("Enter a state (e.g. IL or Illinois): ").strip()

    try:
        weather = get_weather(city, state)
        print(f"\nWeather in {weather['location']}: {weather['temp_f']:.0f}°F "
              f"(feels like {weather['feels_like_f']:.0f}°F), "
              f"high {weather['high_f']:.0f}°F / low {weather['low_f']:.0f}°F, "
              f"{weather['rain_chance_pct']}% chance of rain\n"
              f"Current precipitation: {weather['precip_type']}\n")
        print(recommend_outfit(weather))
    except (requests.RequestException, ValueError) as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
