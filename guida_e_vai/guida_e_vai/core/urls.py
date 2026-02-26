from django.urls import path

from .views import home_view, ExampleAPIView, VehicleViewSet, LocationViewSet, WeatherDataViewSet, WeatherAlertViewSet, WeatherUpdateAPIView, CurrentWeatherView, WeatherHistoryView, WeatherInsightsView
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r"locations", LocationViewSet, basename="location")
router.register(r"weather-data", WeatherDataViewSet, basename="weather-data")
router.register(r"weather-alerts", WeatherAlertViewSet, basename="weather-alert")

app_name = "core"
urlpatterns = [
    path("", view=home_view, name="home"),
    path("current/", CurrentWeatherView.as_view()),
    path("history/", WeatherHistoryView.as_view()),
    path("insights/", WeatherInsightsView.as_view()),
]


urlpatterns += router.urls