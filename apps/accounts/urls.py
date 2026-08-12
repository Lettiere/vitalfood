from django.urls import path

from .views import (
    VitalFoodLoginView,
    logout_view,
)


app_name = "accounts"


urlpatterns = [
    path(
        "entrar/",
        VitalFoodLoginView.as_view(),
        name="login",
    ),
    path(
        "sair/",
        logout_view,
        name="logout",
    ),
]
