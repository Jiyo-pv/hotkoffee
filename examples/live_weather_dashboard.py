import random
import time

import pandas as pd

import hotkoffee as hk


# Live weather dashboard example using nearly every HotKoffee widget.
CITY_OPTIONS = [
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Singapore",
    "Tokyo",
    "London",
    "New York",
]


city = hk.state("Bengaluru")
headline = hk.state("Clear skies with a mild breeze")
temp = hk.state(28.6)
feels_like = hk.state(30.4)
humidity = hk.state(58)
wind = hk.state(12.4)
pressure = hk.state(1015)
visibility = hk.state(10.0)
uv_index = hk.state(5)
rain_chance = hk.state(18)
storm_alert = hk.state(False)
last_refresh = hk.state("08:45 AM")

hourly_labels = hk.state(["Now", "1h", "2h", "3h", "4h", "5h", "6h", "7h"])
hourly_temps = hk.state([28.5, 29.2, 29.8, 30.1, 29.6, 28.8, 27.9, 27.1])

forecast_rows = hk.state(
    pd.DataFrame(
        [
            {"Time": "06:00", "Condition": "Sunny", "Temp": 27.1, "Rain": 10, "Wind": 9.5},
            {"Time": "09:00", "Condition": "Clouds", "Temp": 29.6, "Rain": 18, "Wind": 11.2},
            {"Time": "12:00", "Condition": "Partly Cloudy", "Temp": 31.4, "Rain": 12, "Wind": 14.1},
            {"Time": "15:00", "Condition": "Warm", "Temp": 32.1, "Rain": 16, "Wind": 12.8},
            {"Time": "18:00", "Condition": "Evening Breeze", "Temp": 29.8, "Rain": 25, "Wind": 10.4},
            {"Time": "21:00", "Condition": "Clear", "Temp": 27.5, "Rain": 8, "Wind": 8.9},
        ]
    )
)

notifications = hk.notifications()


def _rand_between(min_value: float, max_value: float) -> float:
    return round(random.uniform(min_value, max_value), 1)


def update_weather(city_name: str = None):
    selected_city = city_name or city.value
    base = 24.0 + (len(selected_city) % 8)
    temp.value = _rand_between(base - 2, base + 7)
    feels_like.value = _rand_between(temp.value - 1.5, temp.value + 4.0)
    humidity.value = int(_rand_between(42, 82))
    wind.value = _rand_between(5.0, 22.0)
    pressure.value = int(_rand_between(1004, 1021))
    visibility.value = _rand_between(6.0, 12.0)
    uv_index.value = int(_rand_between(2, 9))
    rain_chance.value = int(_rand_between(5, 90))

    if rain_chance.value > 65:
        headline.value = "Rain risk elevated, keep an umbrella nearby"
        storm_alert.value = True
    elif humidity.value > 75:
        headline.value = "Humid air with a cloudy afternoon"
        storm_alert.value = False
    elif temp.value > 31:
        headline.value = "Hot and bright with a strong afternoon glow"
        storm_alert.value = False
    else:
        headline.value = "Clear skies with a mild breeze"
        storm_alert.value = False

    labels = ["Now", "1h", "2h", "3h", "4h", "5h", "6h", "7h"]
    trend = [
        temp.value,
        _rand_between(temp.value - 1.5, temp.value + 2.0),
        _rand_between(temp.value - 1.0, temp.value + 2.5),
        _rand_between(temp.value - 0.5, temp.value + 3.0),
        _rand_between(temp.value - 1.8, temp.value + 2.0),
        _rand_between(temp.value - 2.2, temp.value + 1.8),
        _rand_between(temp.value - 2.5, temp.value + 1.0),
        _rand_between(temp.value - 3.0, temp.value + 0.5),
    ]
    hourly_labels.value = labels
    hourly_temps.value = trend

    forecast = pd.DataFrame(
        [
            {"Time": "06:00", "Condition": "Sunny", "Temp": round(temp.value - 1.2, 1), "Rain": max(5, rain_chance.value - 18), "Wind": round(wind.value - 1.0, 1)},
            {"Time": "09:00", "Condition": "Clouds" if humidity.value > 60 else "Clear", "Temp": round(temp.value + 0.8, 1), "Rain": max(8, rain_chance.value - 10), "Wind": round(wind.value + 0.5, 1)},
            {"Time": "12:00", "Condition": "Warm", "Temp": round(temp.value + 2.3, 1), "Rain": max(10, rain_chance.value - 4), "Wind": round(wind.value + 2.0, 1)},
            {"Time": "15:00", "Condition": "Hot", "Temp": round(temp.value + 3.2, 1), "Rain": max(20, rain_chance.value), "Wind": round(wind.value + 1.4, 1)},
            {"Time": "18:00", "Condition": "Breeze", "Temp": round(temp.value + 0.7, 1), "Rain": max(14, rain_chance.value - 6), "Wind": round(wind.value - 1.3, 1)},
            {"Time": "21:00", "Condition": "Clear", "Temp": round(temp.value - 0.9, 1), "Rain": max(7, rain_chance.value - 16), "Wind": round(wind.value - 2.2, 1)},
        ]
    )
    forecast_rows.value = forecast
    last_refresh.value = time.strftime("%I:%M %p")

    notifications.add(f"{selected_city} forecast refreshed at {last_refresh.value}", level="info")


def apply_city():
    selected = city.value.strip() or "Bengaluru"
    city.value = selected
    update_weather(selected)
    hk.toast(f"Weather updated for {selected}", type="success", duration=2800)


# Initialize values
update_weather("Bengaluru")


with hk.card():
    with hk.row():
        hk.title("Live Weather Forecast")
        notifications

    hk.break_()

    with hk.row():
        with hk.column():
            hk.text("City")
            hk.input(city, placeholder="Enter city name")
            hk.button("Apply City", on_click=apply_city)
            hk.break_()
            hk.text("Weather summary:")
            hk.text(headline, raw=True)
            hk.button("Refresh Conditions", on_click=lambda: update_weather(city.value))
            hk.button("Toggle Alert", on_click=lambda: (setattr(storm_alert, 'value', not storm_alert.value), hk.toast('Storm alert toggled', type='warning', duration=2500)))
        with hk.column():
            hk.image("https://images.unsplash.com/photo-1504608524841-42fe6f032b4b?auto=format&fit=crop&w=900&q=80", alt="Weather scene")

    hk.break_()

    with hk.grid(columns=4):
        hk.metric("Temperature", temp)
        hk.metric("Feels Like", feels_like)
        hk.metric("Humidity", humidity)
        hk.metric("Wind", wind)
        hk.metric("Pressure", pressure)
        hk.metric("Visibility", visibility)
        hk.metric("UV Index", uv_index)
        hk.status("Live Feed", storm_alert)

    hk.break_()

    with hk.row():
        with hk.column():
            hk.text("24-hour temperature trend")
            hk.chart(hourly_temps, type="line", title="Temperature (°C)", color="#3b82f6")
        with hk.column():
            hk.text("Rain probability")
            hk.chart(
                {
                    "labels": ["Morning", "Afternoon", "Evening", "Night"],
                    "datasets": [{
                        "label": "Rain %",
                        "data": [rain_chance.value - 10, rain_chance.value + 8, rain_chance.value, rain_chance.value - 15],
                        "backgroundColor": ["#60a5fa", "#38bdf8", "#a78bfa", "#fbbf24"],
                        "borderColor": "#0f172a",
                    }],
                },
                type="bar",
                title="Rain Probability",
            )

    hk.break_()

    with hk.row():
        with hk.column():
            hk.text("Hourly forecast table")
            hk.table(forecast_rows, editable=False, exportable=True, save_path="weather_forecast.csv")
        with hk.column():
            hk.text("Weather briefing")
            hk.text("Current summary: " + headline)
            hk.text("Location: " + city)
            hk.text("Last refresh: " + last_refresh)
            hk.text("Sunrise: 06:08 AM")
            hk.text("Sunset: 06:53 PM")
            hk.text("Air quality: Moderate")
            hk.text("Best time for outdoor activity: 11:00 AM to 2:00 PM")
            hk.button("Print Forecast", on_click=lambda: hk.print_button("Print Forecast"))
            hk.print_button("Print this forecast")
            hk.button("Send alert", on_click=lambda: (notifications.add("Heavy rain advisory issued", "warning"), hk.toast("Alert sent", type="warning")))

    hk.break_()

    hk.text("Advanced controls")
    with hk.row():
        hk.button("Refresh now", on_click=lambda: update_weather(city.value))
        hk.button("Trigger offline warning", on_click=lambda: (notifications.add("Signal is weak in this region", "error"), hk.toast("Signal issue detected", type="error")))
        hk.button("Clear notifications", on_click=lambda: notifications.clear())
        hk.print_button("Print dashboard")


if __name__ == "__main__":
    hk.run(open_browser=True)
