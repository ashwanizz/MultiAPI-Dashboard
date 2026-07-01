"""
Weather module for MultiAPI Dashboard.

Integrates with the wttr.in API (no API key required) to fetch
current weather conditions for any city worldwide.
"""

from typing import Any, Dict, List, Optional

from api_client import APIClient, APIError
from config import Colors, WEATHER_API_URL
from logger import logger
from utils import (
    Spinner,
    colorize,
    error,
    get_input,
    highlight,
    info,
    print_header,
    print_key_value,
    print_separator,
    print_subheader,
    success,
    warning,
)


class WeatherService:
    """
    Service for fetching and displaying weather information.

    Uses the wttr.in API which provides free weather data
    in JSON format without requiring an API key.
    """

    def __init__(self, client: APIClient) -> None:
        """
        Initialize the WeatherService.

        Args:
            client: Shared APIClient instance.
        """
        self.client = client

    def get_weather(self, city: str) -> Optional[Dict[str, Any]]:
        """
        Fetch weather data for a given city.

        Args:
            city: Name of the city to look up.

        Returns:
            Dictionary with parsed weather data, or None on error.
        """
        try:
            url = WEATHER_API_URL.format(city=city)

            with Spinner(f"Fetching weather for {city}"):
                raw_data = self.client.get(url, use_cache=True)

            # Parse the response
            weather = self._parse_response(raw_data, city)
            logger.info(f"Weather data retrieved for: {city}")
            return weather

        except APIError as e:
            if "404" in str(e) or "not found" in str(e).lower():
                print(f"\n  {error('⚠ City not found. Please check the spelling.')}")
            else:
                print(f"\n  {error(f'⚠ {e.message}')}")
            logger.error(f"Weather fetch failed for {city}: {e.message}")
            return None

        except Exception as e:
            print(f"\n  {error('⚠ An unexpected error occurred.')}")
            logger.error(f"Unexpected weather error for {city}: {e}")
            return None

    def _parse_response(
        self, data: Dict[str, Any], city: str
    ) -> Dict[str, Any]:
        """
        Parse the wttr.in JSON response into a clean dictionary.

        Args:
            data: Raw JSON response from wttr.in.
            city: Original city name searched.

        Returns:
            Dictionary with formatted weather data.
        """
        current = data.get("current_condition", [{}])[0]
        nearest = data.get("nearest_area", [{}])[0]
        weather_today = data.get("weather", [{}])[0]
        astronomy = weather_today.get("astronomy", [{}])[0]

        # Extract area and country names
        area_name = self._extract_value(nearest, "areaName", city)
        country = self._extract_value(nearest, "country", "Unknown")
        region = self._extract_value(nearest, "region", "")

        # Weather description
        description = self._extract_value(current, "weatherDesc", "N/A")

        return {
            "city": area_name,
            "country": country,
            "region": region,
            "temperature_c": current.get("temp_C", "N/A"),
            "temperature_f": current.get("temp_F", "N/A"),
            "feels_like_c": current.get("FeelsLikeC", "N/A"),
            "feels_like_f": current.get("FeelsLikeF", "N/A"),
            "humidity": current.get("humidity", "N/A"),
            "pressure": current.get("pressure", "N/A"),
            "wind_speed_kmph": current.get("windspeedKmph", "N/A"),
            "wind_speed_mph": current.get("windspeedMiles", "N/A"),
            "wind_direction": current.get("winddir16Point", "N/A"),
            "description": description,
            "visibility": current.get("visibility", "N/A"),
            "cloud_cover": current.get("cloudcover", "N/A"),
            "uv_index": current.get("uvIndex", "N/A"),
            "sunrise": astronomy.get("sunrise", "N/A"),
            "sunset": astronomy.get("sunset", "N/A"),
            "observation_time": current.get("observation_time", "N/A"),
            "date": weather_today.get("date", "N/A"),
        }

    @staticmethod
    def _extract_value(
        data: Dict, key: str, default: str = "N/A"
    ) -> str:
        """
        Extract a nested value from wttr.in's response format.

        wttr.in wraps some values in lists of dicts with a "value" key:
        e.g., {"areaName": [{"value": "London"}]}

        Args:
            data: The data dictionary.
            key: The key to look up.
            default: Default value if not found.

        Returns:
            Extracted string value.
        """
        value = data.get(key, default)
        if isinstance(value, list) and value:
            if isinstance(value[0], dict):
                return value[0].get("value", default)
        return str(value) if value else default

    def display_weather(self, weather: Dict[str, Any]) -> None:
        """
        Display weather data in a beautiful formatted layout.

        Args:
            weather: Parsed weather dictionary.
        """
        city = weather["city"]
        country = weather["country"]

        # Title
        print_subheader(f"🌤  Weather for {city}, {country}")
        print()

        # Weather icon based on description
        icon = self._get_weather_icon(weather["description"])

        # Main info
        print(f"  {icon}  {highlight(weather['description'])}")
        print()

        # Temperature
        temp_display = colorize(
            f"{weather['temperature_c']}°C", Colors.BRIGHT_YELLOW
        )
        feels_display = f"{weather['feels_like_c']}°C"

        print_key_value("🌡  Temperature", f"{temp_display}  ({weather['temperature_f']}°F)")
        print_key_value("🤔 Feels Like", f"{feels_display}  ({weather['feels_like_f']}°F)")

        print_separator("·", 50, Colors.DIM)

        # Details
        print_key_value("💧 Humidity", f"{weather['humidity']}%")
        print_key_value("📊 Pressure", f"{weather['pressure']} mb")
        print_key_value("💨 Wind Speed", f"{weather['wind_speed_kmph']} km/h ({weather['wind_direction']})")
        print_key_value("👁  Visibility", f"{weather['visibility']} km")
        print_key_value("☁  Cloud Cover", f"{weather['cloud_cover']}%")
        print_key_value("☀  UV Index", weather["uv_index"])

        print_separator("·", 50, Colors.DIM)

        # Astronomy
        print_key_value("🌅 Sunrise", weather["sunrise"])
        print_key_value("🌇 Sunset", weather["sunset"])

        print_separator("·", 50, Colors.DIM)

        # Meta
        print_key_value("📍 Region", weather.get("region", "N/A"))
        print_key_value("🕐 Observed At", weather["observation_time"])
        print_key_value("📅 Date", weather["date"])

        print()

    @staticmethod
    def _get_weather_icon(description: str) -> str:
        """Return an emoji icon based on weather description."""
        desc_lower = description.lower()
        if "sun" in desc_lower or "clear" in desc_lower:
            return "☀️ "
        if "cloud" in desc_lower or "overcast" in desc_lower:
            return "☁️ "
        if "rain" in desc_lower or "drizzle" in desc_lower:
            return "🌧 "
        if "snow" in desc_lower:
            return "❄️ "
        if "thunder" in desc_lower or "storm" in desc_lower:
            return "⛈ "
        if "fog" in desc_lower or "mist" in desc_lower:
            return "🌫 "
        if "wind" in desc_lower:
            return "💨"
        return "🌤 "

    def to_export_data(self, weather: Dict[str, Any]) -> Dict[str, str]:
        """
        Convert weather data to a flat dict for export.

        Args:
            weather: Parsed weather dictionary.

        Returns:
            Flat dictionary suitable for CSV/JSON export.
        """
        return {
            "City": weather["city"],
            "Country": weather["country"],
            "Temperature (°C)": weather["temperature_c"],
            "Feels Like (°C)": weather["feels_like_c"],
            "Humidity (%)": weather["humidity"],
            "Pressure (mb)": weather["pressure"],
            "Wind Speed (km/h)": weather["wind_speed_kmph"],
            "Wind Direction": weather["wind_direction"],
            "Description": weather["description"],
            "Visibility (km)": weather["visibility"],
            "Sunrise": weather["sunrise"],
            "Sunset": weather["sunset"],
            "Date": weather["date"],
        }
