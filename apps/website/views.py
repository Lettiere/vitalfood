from django.conf import settings
from django.contrib import messages
from django.http import FileResponse, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .seo import absolute_url, build_home_seo


@require_http_methods(["GET", "POST"])
def home(request):
    from apps.articles.models import Article
    from apps.leads.forms import LeadForm
    form = LeadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lead = form.save(commit=False)
        lead.source = "home"
        lead.save()
        messages.success(request, "Solicitação enviada. Entraremos em contato em breve.")
        return redirect("website:home")
    return render(request, "website/home.html", {
        "seo": build_home_seo(request),
        "lead_form": form,
        "featured_articles": Article.objects.published().filter(featured=True).select_related("category", "author")[:3],
    })


def offline(request):
    return render(request, "website/offline.html")


@never_cache
def manifest(request):
    path = settings.BASE_DIR / "static" / "pwa" / "manifest.webmanifest"
    return FileResponse(open(path, "rb"), content_type="application/manifest+json")


@never_cache
def service_worker(request):
    path = settings.BASE_DIR / "static" / "pwa" / "service-worker.js"
    response = FileResponse(open(path, "rb"), content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    return response


@never_cache
def robots_txt(request):
    sitemap_url = absolute_url(request, "/sitemap.xml")
    content = "\n".join(["User-agent: *", "Allow: /", "Disallow: /admin/", "Disallow: /dashboard/", "", f"Sitemap: {sitemap_url}", ""])
    return HttpResponse(content, content_type="text/plain; charset=utf-8")
