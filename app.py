from flask import Flask, render_template, request
import requests

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():

    weather = None
    forecast = None
    error = None

    if request.method == "POST":

        city = request.form.get("city", "").strip()

        try:
            # Find city coordinates
            geo_url = "https://geocoding-api.open-meteo.com/v1/search"

            geo_response = requests.get(
                geo_url,
                params={"name": city, "count": 1},
                timeout=10
            )

            geo_data = geo_response.json()

            if not geo_data.get("results"):
                error = "City not found!"

            else:
                location = geo_data["results"][0]

                latitude = location["latitude"]
                longitude = location["longitude"]

                # Get weather information
                weather_url = "https://api.open-meteo.com/v1/forecast"

                params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": [
                        "temperature_2m",
                        "relative_humidity_2m",
                        "apparent_temperature",
                        "wind_speed_10m",
                        "weather_code"
                    ],
                    "daily": [
                        "temperature_2m_max",
                        "temperature_2m_min",
                        "precipitation_probability_max"
                    ],
                    "timezone": "auto",
                    "forecast_days": 5
                }

                response = requests.get(
                    weather_url,
                    params=params,
                    timeout=10
                )

                response.raise_for_status()
                data = response.json()

                weather = {
                    "city": location["name"],
                    "country": location.get("country", ""),
                    "temperature": data["current"]["temperature_2m"],
                    "humidity": data["current"]["relative_humidity_2m"],
                    "feels_like": data["current"]["apparent_temperature"],
                    "wind": data["current"]["wind_speed_10m"],
                    "code": data["current"]["weather_code"]
                }

                forecast = []

                daily = data["daily"]

                for i in range(len(daily["time"])):
                    forecast.append({
                        "date": daily["time"][i],
                        "max": daily["temperature_2m_max"][i],
                        "min": daily["temperature_2m_min"][i],
                        "rain": daily["precipitation_probability_max"][i]
                    })

        except requests.RequestException:
            error = "Unable to connect to weather service."

        except (KeyError, ValueError):
            error = "Unable to process weather information."

    return render_template(
        "index.html",
        weather=weather,
        forecast=forecast,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)