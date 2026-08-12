from django.urls import path
from . import views

app_name = "articles"
urlpatterns = [
    path("", views.article_list, name="list"),
    path("categoria/<slug:category_slug>/", views.article_category, name="category"),
    path("<slug:slug>/", views.article_detail, name="detail"),
]

