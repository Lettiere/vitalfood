from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.urls.exceptions import Resolver404

def _wants_html(request):
    accept = request.headers.get("Accept", "")
    return request.method in ("GET", "HEAD") and ("text/html" in accept or accept in ("", "*/*"))

def bad_request(request, exception=None):
    return render(request, "errors/400.html", status=400)

def permission_denied(request, exception=None):
    return render(request, "errors/403.html", status=403)

def page_not_found(request, exception=None):
    technical_prefixes = ("/static/", "/media/", "/api/", "/admin/", "/plataforma/", "/dashboard/", "/conta/", "/manifest.webmanifest", "/service-worker.js")
    if isinstance(exception, Resolver404) and _wants_html(request) and not request.path.startswith(technical_prefixes):
        return HttpResponseRedirect(reverse("website:home"))
    return render(request, "errors/404.html", status=404)

def server_error(request):
    return render(request, "errors/500.html", status=500)
