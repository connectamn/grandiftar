from django.urls import path

from . import views

app_name = "iftar"

urlpatterns = [
    path("", views.lookup_view, name="lookup"),
]

