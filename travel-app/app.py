from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime
import pytz

app = Flask(__name__)

URL_COUNTRY = "https://restcountries.com/v3.1/name/"
URL_EXCHANGE = "https://open.er-api.com/v6/latest/EUR"
URL_WEATHER = "https://api.openweathermap.org/data/2.5/weather"
URL_ADVICE = "https://api.adviceslip.com/advice"

API_KEY = "2219c1a63246b19e477cbc62bab0063d"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/travel")
def travel():
    land_naam = request.args.get("country")

    try:
        res_country = requests.get(f"{URL_COUNTRY}{land_naam}")
        if res_country.status_code != 200:
            return jsonify({"error": "Land niet gevonden"})

        land_data = res_country.json()[0]

        hoofdstad = land_data.get('capital', ['Onbekend'])[0]
        currencies = land_data.get('currencies', {})
        talen = list(land_data.get('languages', {}).values())
        population = land_data.get('population', 0)

        if not currencies:
            return jsonify({"error": "Geen valuta gevonden"})

        curr_code = list(currencies.keys())[0]

        # 🕒 TIJD
        timezone = land_data.get('timezones', ['UTC'])[0]
        try:
            local_time = datetime.now(pytz.timezone(timezone)).strftime("%H:%M")
        except:
            local_time = "Onbekend"

        # 💱 WISSELKOERS
        res_exchange = requests.get(URL_EXCHANGE)
        koers = None
        if res_exchange.status_code == 200:
            koers = res_exchange.json()['rates'].get(curr_code)

        # 🌦️ WEER
        weather_params = {
            "q": hoofdstad,
            "appid": API_KEY,
            "units": "metric"
        }

        res_weather = requests.get(URL_WEATHER, params=weather_params)
        if res_weather.status_code != 200:
            return jsonify({"error": "Geen weerdata"})

        weer_json = res_weather.json()
        weer_type = weer_json['weather'][0]['main']
        temp = weer_json['main']['temp']

        # 💡 ADVIES
        if "Rain" in weer_type:
            advies = "Neem een paraplu mee."
        elif "Snow" in weer_type:
            advies = "Dikke jas nodig."
        elif temp > 25:
            advies = "Heel warm, drink voldoende water."
        elif temp > 15:
            advies = "Aangenaam weer."
        else:
            advies = "Neem een jas mee."

        # EXTRA TIP
        extra_tip = "Geen tip"
        try:
            res_advice = requests.get(URL_ADVICE, timeout=5)
            if res_advice.status_code == 200:
                extra_tip = res_advice.json()['slip']['advice']
        except:
            pass

        return jsonify({
            "country": land_naam.capitalize(),
            "country_code": land_data.get('cca2', '').lower(),
            "capital": hoofdstad,
            "population": population,
            "languages": talen,
            "currency": curr_code,
            "exchange_rate": koers,
            "weather": weer_type,
            "temperature": temp,
            "advice": advies,
            "extra_tip": extra_tip,
            "local_time": local_time
        })

    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == "__main__":
    app.run(debug=True)