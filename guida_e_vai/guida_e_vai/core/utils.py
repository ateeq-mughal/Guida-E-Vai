def detect_unusual(weather):
    flags = []

    if 200 <= weather.weather_code <= 232:
        flags.append("Thunderstorm")

    if 900 <= weather.weather_code <= 962:
        flags.append("Extreme conditions")

    if weather.wind_speed > 20:
        flags.append("Storm winds")
    elif weather.wind_speed > 10:
        flags.append("Strong wind")

    if weather.pressure < 1000:
        flags.append("Possible storm")

    return flags