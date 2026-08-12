from django.urls import path
from . import views

app_name = "access_control"
urlpatterns = [path("clientes/<uuid:customer_id>/estabelecimentos/", views.establishment_list, name="establishments")]
