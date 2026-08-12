from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from apps.access_control.decorators import protected_web_view
from apps.website.seo import noindex_seo

@require_GET
@never_cache
@protected_web_view
def index(request):
    response = render(request, "dashboard/index.html", {"seo": noindex_seo(request, title="Dashboard — Vital Food")})
    response["Cache-Control"] = "no-store, private"
    return response
