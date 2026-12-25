import requests

# API URLs
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


# Weather descriptions
WEATHER_CODES = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime Fog",
    51: "Light Drizzle",
    53: "Drizzle",
    55: "Heavy Drizzle",
    56: "Freezing Drizzle",
    57: "Heavy Freezing Drizzle",
    61: "Light Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    66: "Freezing Rain",
    67: "Heavy Freezing Rain",
    71: "Light Snow",
    73: "Snow",
    75: "Heavy Snow",
    77: "Snow Grains",
    80: "Rain Showers",
    81: "Moderate Rain Showers",
    82: "Heavy Rain Showers",
    85: "Snow Showers",
    86: "Heavy Snow Showers",
    95: "Thunderstorm",
    96: "Thunderstorm with Hail",
    99: "Heavy Thunderstorm"
}


# Weather icons
WEATHER_ICONS = {
    0: "☀️",
    1: "🌤️",
    2: "⛅",
    3: "☁️",
    45: "🌫️",
    48: "🌫️",
    51: "🌦️",
    53: "🌦️",
    55: "🌧️",
    56: "🌧️",
    57: "🌧️",
    61: "🌧️",
    63: "🌧️",
    65: "⛈️",
    66: "🌧️",
    67: "⛈️",
    71: "🌨️",
    73: "❄️",
    75: "❄️",
    77: "🌨️",
    80: "🌦️",
    81: "🌧️",
    82: "⛈️",
    85: "🌨️",
    86: "❄️",
    95: "⛈️",
    96: "⛈️",
    99: "⛈️"
}


def get_weather(city):

    try:

        # Validate city
        city = city.strip()

        if not city:
            return None

        # STEP 1: Get city coordinates
        geo_response = requests.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )

        geo_response.raise_for_status()

        geo_data = geo_response.json()

        if not geo_data.get("results"):
            print("City not found:", city)
            return None

        location = geo_data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        # STEP 2: Fetch weather information
        weather_response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,

                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "is_day,"
                    "precipitation,"
                    "weather_code,"
                    "wind_speed_10m"
                ),

                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_probability_max"
                ),

                "timezone": "auto",
                "forecast_days": 7
            },
            timeout=20
        )

        weather_response.raise_for_status()

        data = weather_response.json()

        # STEP 3: Extract current weather
        current = data["current"]
        daily = data["daily"]

        code = current["weather_code"]

        # STEP 4: Prepare 7-day forecast
        forecast = []

        for i in range(len(daily["time"])):

            day_code = daily["weather_code"][i]

            forecast.append({

                "date": daily["time"][i],

                "icon": WEATHER_ICONS.get(
                    day_code, "🌤️"
                ),

                "condition": WEATHER_CODES.get(
                    day_code, "Unknown"
                ),

                "max_temp": daily["temperature_2m_max"][i],

                "min_temp": daily["temperature_2m_min"][i],

                "rain": (
                    daily["precipitation_probability_max"][i]
                    if daily["precipitation_probability_max"][i] is not None
                    else 0
                )

            })

        # STEP 5: Return all weather data
        weather = {

            "city": location["name"],

            "country": location.get(
                "country", ""
            ),

            "temperature": current["temperature_2m"],

            "feels_like": current["apparent_temperature"],

            "humidity": current["relative_humidity_2m"],

            "wind": current["wind_speed_10m"],

            "precipitation": current["precipitation"],

            "condition": WEATHER_CODES.get(
                code, "Unknown"
            ),

            "icon": WEATHER_ICONS.get(
                code, "🌤️"
            ),

            "forecast": forecast,

            "dates": daily["time"],

            "max_temps": daily["temperature_2m_max"],

            "min_temps": daily["temperature_2m_min"]

        }

        return weather

    except requests.exceptions.Timeout:

        print("Weather API request timed out.")
        return None

    except requests.exceptions.ConnectionError:

        print("Unable to connect to the weather API.")
        return None

    except requests.exceptions.HTTPError as error:

        print("Weather API HTTP error:", error)
        return None

    except (KeyError, TypeError, ValueError) as error:

        print("Weather data error:", error)
        return None

    except requests.exceptions.RequestException as error:

        print("Weather API error:", error)
        return None

    except Exception as error:

        print("Unexpected error:", error)
        return None