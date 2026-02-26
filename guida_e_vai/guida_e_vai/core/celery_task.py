from celery import shared_task
import time
import requests
from django.utils import timezone
from django.core.cache import cache
from .models import Location, WeatherData


from config import settings

@shared_task
def example_task(x, y):
    for i in range(3):
        time.sleep(1)  # Simulate a time-consuming task
        print(f"Processing {i+1}/10: {x} + {y} = {x+y}")



@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=30)
def fetch_weather(city):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": settings.WEATHER_API_KEY, "units": "metric"}

    res = requests.get(url, params=params, timeout=5)
    data = res.json()

    loc, _ = Location.objects.get_or_create(
        city=city,
        defaults={
            "lat": data["coord"]["lat"],
            "lon": data["coord"]["lon"]
        }
    )

    weather = WeatherData.objects.create(
        location=loc,
        temperature=data["main"]["temp"],
        humidity=data["main"]["humidity"],
        wind_speed=data["wind"]["speed"],
        pressure=data["main"]["pressure"],
        description=data["weather"][0]["description"],
        weather_code=data["weather"][0]["id"],
        timestamp=timezone.now()
    )

    cache.set(f"weather:current:{city.lower()}", weather.id, 1800)



@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=30, retry_kwargs={"max_retries": 3})
def fetch_weather_task(self, city):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": settings.WEATHER_API_KEY,
        "units": "metric",
    }

    response = requests.get(url, params=params, timeout=5)
    data = response.json()

    loc, _ = Location.objects.get_or_create(
        city=city.lower(),
        defaults={
            "lat": data["coord"]["lat"],
            "lon": data["coord"]["lon"],
        },
    )

    weather = WeatherData.objects.create(
        location=loc,
        temperature=data["main"]["temp"],
        humidity=data["main"]["humidity"],
        wind_speed=data["wind"]["speed"],
        pressure=data["main"]["pressure"],
        description=data["weather"][0]["description"],
        weather_code=data["weather"][0]["id"],
        timestamp=timezone.now(),
    )

    cache.set(f"weather:current:{city.lower()}", weather.id, 60 * 30)
    return weather.id