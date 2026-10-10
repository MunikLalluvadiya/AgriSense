from django.urls import path
from .views import (
    index, add_inventory, display_inventory, generate_pdf, gemini,
    ulogin, register_view, logout_view, dashboard, weather_forecast
)

urlpatterns = [
    path('', index, name='index'),
    path('dashboard', dashboard, name='dashboard'),
    path('display_inventory', display_inventory, name='display_inventory'),
    path('add_inventory', add_inventory, name='add_inventory'),
    path('generate_pdf', generate_pdf, name='generate_pdf'),
    path('gemini', gemini, name='gemini'),
    path('weather', weather_forecast, name='weather_forecasting'),
    path('ulogin', ulogin, name='ulogin'),
    path('login', ulogin, name='login'),
    path('register', register_view, name='register'),
    path('logout', logout_view, name='logout'),
]