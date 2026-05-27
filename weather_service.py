import requests
from typing import Dict, Any, Optional

class WeatherServiceError(Exception):
    """Base exception class for weather service errors."""
    pass

class LocationNotFoundError(WeatherServiceError):
    """Raised when the specified location cannot be found."""
    pass

class APIError(WeatherServiceError):
    """Raised when there is an issue communicating with the weather API."""
    pass

class WeatherService:
    GEO_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
    FORECAST_API_URL = "https://api.open-meteo.com/v1/forecast"

    @classmethod
    def geocode_city(cls, city_name: str) -> Dict[str, Any]:
        """
        Geocodes a city name into latitude, longitude, and formatted name.
        
        Args:
            city_name: The name of the city to search for.
            
        Returns:
            A dict containing 'name', 'latitude', 'longitude', 'country', and 'admin1'.
            
        Raises:
            LocationNotFoundError: If the location is not found.
            APIError: If the API request fails.
        """
        if not city_name.strip():
            raise ValueError("City name cannot be empty.")

        params = {
            "name": city_name,
            "count": 1,
            "language": "en",
            "format": "json"
        }

        try:
            response = requests.get(cls.GEO_API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as e:
            raise APIError(f"Failed to reach geocoding service: {str(e)}")

        results = data.get("results")
        if not results:
            raise LocationNotFoundError(f"Could not find coordinates for '{city_name}'.")

        result = results[0]
        # Format the display name (e.g., "San Francisco, California, United States")
        name_parts = [result.get("name")]
        admin = result.get("admin1")
        country = result.get("country")
        
        if admin:
            name_parts.append(admin)
        if country:
            name_parts.append(country)
            
        formatted_name = ", ".join(name_parts)

        return {
            "name": formatted_name,
            "latitude": result["latitude"],
            "longitude": result["longitude"],
            "country_code": result.get("country_code", "")
        }

    @classmethod
    def get_weather(cls, latitude: float, longitude: float) -> Dict[str, Any]:
        """
        Fetches current, hourly, and daily weather data for given coordinates.
        
        Args:
            latitude: Latitude coordinate.
            longitude: Longitude coordinate.
            
        Returns:
            Dict containing current, hourly, and daily weather metrics.
            
        Raises:
            APIError: If the API request fails.
        """
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m",
            "hourly": "temperature_2m,relative_humidity_2m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min",
            "timezone": "auto"
        }

        try:
            response = requests.get(cls.FORECAST_API_URL, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise APIError(f"Failed to fetch weather data: {str(e)}")
