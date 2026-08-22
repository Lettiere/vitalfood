from django.contrib.sitemaps.views import sitemap
from django.urls import path

from . import views
from .sitemaps import ArticleSitemap, StaticViewSitemap


app_name = "website"


sitemaps = {
    "static": StaticViewSitemap,
    "articles": ArticleSitemap,
}


urlpatterns = [
    path(
        "",
        views.home,
        name="home",
    ),
    path(
        "quem-somos/",
        views.about,
        name="about",
    ),
    path(
        "servicos/",
        views.services,
        name="services",
    ),
    path(
        "contato/",
        views.contact,
        name="contact",
    ),
    path(
        "como-funciona/",
        views.process_page,
        name="process",
    ),
    path(
        "offline/",
        views.offline,
        name="offline",
    ),
    path(
        "manifest.webmanifest",
        views.manifest,
        name="manifest",
    ),
    path(
        "service-worker.js",
        views.service_worker,
        name="service_worker",
    ),
    path(
        "robots.txt",
        views.robots_txt,
        name="robots",
    ),
    path(
        "sitemap.xml",
        sitemap,
        {
            "sitemaps": sitemaps,
        },
        name="sitemap",
    ),
]
