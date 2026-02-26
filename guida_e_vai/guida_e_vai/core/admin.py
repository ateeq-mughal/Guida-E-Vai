from django.contrib import admin

from .models import ExampleModel, Vehicle, Location, WeatherAlert, WeatherData
# Register your models here.

# @admin.register(ExampleModel)
# class ExampleModelAdmin(admin.ModelAdmin):
#     list_display = ("name",)

# @admin.register(Vehicle)
# class VehicleAdmin(admin.ModelAdmin):
#     list_display = ("name", "plate_number", "created_at")
#     search_fields = ("name", "plate_number")
#     list_filter = ("created_at",)

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "latitude", "longitude", "created_at")
    search_fields = ("name",)
    list_filter = ("created_at",)

@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ("location", "temperature", "humidity", "wind_speed", "pressure", "description", "timestamp", "created_at")
    search_fields = ("location__name",)
    list_filter = ("timestamp", "created_at")

@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = ("description", "created_at")
    search_fields = ("description",)
    list_filter = ("created_at",)