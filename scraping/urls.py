from django.urls import path
from . import views


urlpatterns = [
    path('', views.form_input, name="form_input"), 
    path('scrap', views.scrap_company, name="scrap_company"),
]