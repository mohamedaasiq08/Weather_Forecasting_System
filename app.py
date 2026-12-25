
from flask import Flask, render_template, request, redirect, url_for, flash
from weather import get_weather
from database import (
    create_database,
    save_search,
    get_history,
    delete_history
)

app = Flask(__name__)
app.secret_key = "weather_forecasting_secret_key"

create_database()


@app.route("/", methods=["GET", "POST"])
def home():
    weather = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()

        if not city:
            flash("Please enter a city name.", "error")
        else:
            weather = get_weather(city)

            if weather:
                save_search(weather["city"])
            else:
                flash(
                    "City not found or weather service unavailable.",
                    "error"
                )

    return render_template("index.html", weather=weather)


@app.route("/history")
def history():
    records = get_history()

    return render_template(
        "history.html",
        records=records
    )


@app.route("/clear-history", methods=["POST"])
def clear_history():
    delete_history()
    flash("Search history cleared successfully.", "success")

    return redirect(url_for("history"))


if __name__ == "__main__":
    app.run(debug=True)
