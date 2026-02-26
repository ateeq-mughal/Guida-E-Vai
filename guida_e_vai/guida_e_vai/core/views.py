from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView, Response
from rest_framework.viewsets import ModelViewSet

from .celery_task import example_task, fetch_weather_task
from .models import ExampleModel, Location, Vehicle, WeatherAlert, WeatherData
from .serilizers import (ExampleModelSerializer, LocationSerializer,
                         VehicleSerializer, WeatherAlertSerializer,
                         WeatherDataSerializer)
from .celery_task import fetch_weather_task
from .utils import detect_unusual



def home_view(request):
    if request.method == "POST":
        form_type = request.POST.get("form_type")

        if form_type == "example":
            name = request.POST.get("name")
            if name:
                ExampleModel.objects.create(name=name)

        elif form_type == "vehicle":
            name = request.POST.get("name")
            plate_number = request.POST.get("plate_number")
            

            if name and plate_number:
                Vehicle.objects.create(name=name, plate_number=plate_number, created_at=timezone.now())

        return redirect("/core/")  # PRG pattern
    
    example_data = ExampleModel.objects.all()
    vehicle_data = Vehicle.objects.all()

    return render(request, "pages/data_entry.html", {
        "example_data": example_data,
        "vehicle_data": vehicle_data
    })


class ExampleAPIView(APIView):
    
    def get(self, request):
        example_objects = ExampleModel.objects.all()
        serializer = ExampleModelSerializer(example_objects, many=True)
        print("Executing example_task...")
        example_task.delay(10, 20)
        # example_task(10, 20)  # Call the task directly for testing
        return Response({"message": "Hello, World!", "examples": serializer.data})
    
    def post(self, request):
        data = request.data
        return Response({"message": "Data received", "data": data})
    


@method_decorator(cache_page(60 * 5), name="list")  # cache for 5 minutes
class VehicleViewSet(ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer


class LocationViewSet(ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer

class WeatherDataViewSet(ModelViewSet):
    queryset = WeatherData.objects.all()
    serializer_class = WeatherDataSerializer


class WeatherAlertViewSet(ModelViewSet):
    queryset = WeatherAlert.objects.all()
    serializer_class = WeatherAlertSerializer


class WeatherUpdateAPIView(APIView):
    def get(self, request):
        city = request.GET.get("city")
        if not city:
            return Response({"error": "City is required"}, status=400)

        fetch_weather_task.delay(city)
        return Response({"message": f"Weather update for {city} is being fetched."})
    




class CurrentWeatherView(APIView):
    def get(self, request):
        city = request.query_params.get("city")
        if not city:
            return Response({"error": "city required"}, status=400)

        cache_key = f"weather:current:{city.lower()}"
        weather_id = cache.get(cache_key)

        if weather_id:
            weather = WeatherData.objects.get(id=weather_id)
            return Response(WeatherDataSerializer(weather).data)

        weather = (
            WeatherData.objects.filter(location__city__iexact=city)
            .order_by("-timestamp")
            .first()
        )
        # match if weather of todays timestap exists

        from_date = "10 January"
        to_date = "20 January"

        data = WeatherData.objects.filter(city__iexact=city).select_related("location").filter(weatherdata__timestamp__date__gte=from_date, weatherdata__timestamp__date__lte=to_date)
        

        data = WeatherAlert.objects.all().prefetch_related("weather_data").filter(weather_data__timestamp__date__gte=from_date, weather_data__timestamp__date__lte=to_date, wind_speed__gt=20).prefetch_related("location").filter(location__city__iexact="Milan")

        if weather and weather.timestamp.date() == timezone.now().date():
            cache.set(cache_key, weather.id, 60 * 60)  # cache for 1 hour
            return Response(WeatherDataSerializer(weather).data)
        
        else:
            data = fetch_weather_task(city)

            return Response({"message": "Fetching data in background"}, status=status.HTTP_202_ACCEPTED)


class WeatherHistoryView(APIView):
    def get(self, request):
        city = request.query_params.get("city")
        qs = WeatherData.objects.filter(location__city__iexact=city).order_by("-timestamp")
        return Response(WeatherDataSerializer(qs, many=True).data)


class WeatherInsightsView(APIView):
    def get(self, request):
        city = request.query_params.get("city")
        weather = (
            WeatherData.objects.filter(location__city__iexact=city)
            .order_by("-timestamp")
            .first()
        )

        if not weather:
            return Response({"error": "No data available"}, status=404)

        return Response({
            "city": city,
            "unusual_conditions": detect_unusual(weather)
        })