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
    "None": [0, 1, 2, 3, 45, 48],                          # clear, cloudy, fog
    "Rain": [51, 53, 55, 56, 57, 61, 63, 65, 66, 67,       # drizzle, freezing drizzle, rain,
             80, 81, 82, 95, 96, 99],                      # freezing rain, showers, thunderstorms
    "Snow": [71, 73, 75, 77, 85, 86],                      # snow, snow grains, snow showers
}
CODE_TO_PRECIP = {code: cat for cat, codes in PRECIP_CATEGORIES.items() for code in codes}


def precip_category(code: int) -> str:
    """Convert a numeric WMO weather code into 'none', 'rain', or 'snow'."""
    return CODE_TO_PRECIP
  raise ValueError(f"Unknown Weather Code")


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


def get_weather_data(city: str, state: str) -> dict:
    """Fetch current weather and today's forecast in Fahrenheit/mph/inches."""
    place = location_coordinates(city, state)

    wx = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "temperature_unit": "fahrenheit",
            "precipitation_unit": "inch",
            "timezone": "auto",
            "forecast_days": 1,
        },
        timeout=10,
    )
    wx.raise_for_status()
    data = wx.json()
    current = data.get("current") or {}
    daily = data.get("daily") or {}

    def first(values):
        """Return the first item of a daily list, or None if it's missing or empty."""
        return values[0] if values else None

    weather = {
        "location": f"{place['name']}, {place['admin1']}",
        "temperature": current.get("temperature_2m"),
        "feels_like_f": current.get("apparent_temperature"),
        "precip_in": current.get("precipitation"),
        "humidity": current.get("relative_humidity_2m"),
        "weather_code": current.get("weather_code"),
        "high_f": first(daily.get("temperature_2m_max", [])),
        "low_f": first(daily.get("temperature_2m_min", [])),
        "rain_chance_pct": first(daily.get("precipitation_probability_max", [])),
    }

    # Make sure nothing is missing before using the data
    missing = [name for name, value in weather.items() if value is None]
    if missing:
        raise ValueError(f"Weather data is missing: {', '.join(missing)}")

    weather["precipitation"] = precip_category(weather.pop("weather_code"))
    return weather
