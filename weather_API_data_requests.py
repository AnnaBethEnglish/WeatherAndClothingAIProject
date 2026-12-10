"""
Weather API helpers for the clothing recommendation GUI.

Exposes the two functions the GUI imports:
    location_coordinates(city, state) -> (latitude, longitude)
    get_weather_data(latitude, longitude) -> {
        "temperature": float (°F),
        "humidity": float (%),
        "precipitation_mm": "none" | "rain" | "snow",
    }

Note: the "precipitation_mm" key holds a precipitation CATEGORY (none/rain/snow)
so it matches what the GUI displays as the "Condition".

Setup:
    pip install requests
"""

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
    """Convert a numeric WMO weather code into 'None', 'Rain', or 'Snow'."""
    return CODE_TO_PRECIP.get(code, "Unknown Weather Code")


def normalize_state(state: str) -> str:
    """Accept 'IL' or 'Illinois' (any capitalization) and return the full state name."""
    s = state.strip()
    if s.upper() in US_STATES:
        return US_STATES[s.upper()]
    for full_name in US_STATES.values():
        if full_name.lower() == s.lower():
            return full_name
    raise ValueError(f"'{state}' is not a recognized US state.")


def location_coordinates(city: str, state: str) -> tuple:
    """Convert a US city and state into (latitude, longitude)."""
    state_name = normalize_state(state)
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city.strip(), "count": 20, "countryCode": "US"},
        timeout=10,
    )
    geo.raise_for_status()
    for place in geo.json().get("results", []):
        if place.get("admin1", "").lower() == state_name.lower():
            return place["latitude"], place["longitude"]
    raise ValueError(f"Could not find '{city}' in {state_name}.")


def get_weather_data(latitude: float, longitude: float) -> dict:
    """Fetch current weather for the coordinates (°F) and return the fields the model uses."""
    wx = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,weather_code",
            "temperature_unit": "fahrenheit",
            "timezone": "auto",
        },
        timeout=10,
    )
    wx.raise_for_status()
    current = wx.json().get("current") or {}

    weather = {
        "temperature": current.get("temperature_2m"),
        "humidity": current.get("relative_humidity_2m"),
        "weather_code": current.get("weather_code"),
    }

    # Make sure nothing is missing before using the data
    missing = [name for name, value in weather.items() if value is None]
    if missing:
        raise ValueError(f"Weather data is missing: {', '.join(missing)}")

    return {
        "temperature": weather["temperature"],
        "humidity": weather["humidity"],
        "precipitation_mm": precip_category(weather["weather_code"]),
    }


if __name__ == "__main__":
    # Quick test: python weather_API_requests_code.py
    lat, lon = location_coordinates(input("City: "), input("State: "))
    print(get_weather_data(lat, lon))
