from rest_framework import serializers

from .models import ExampleModel, Location, Vehicle, WeatherAlert, WeatherData


class ExampleModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExampleModel
        fields = "__all__"


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = "__all__"


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = "__all__"


class WeatherDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherData
        fields = "__all__"


class WeatherAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherAlert
        fields = "__all__"


class WeatherDataSerializer(serializers.ModelSerializer):
    city = serializers.CharField(source="location.city")

    class Meta:
        model = WeatherData
        fields = "__all__"
