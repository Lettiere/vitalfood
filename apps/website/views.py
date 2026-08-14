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
    from apps.dashboard.models import FAQ, Hero, HomeSection, ProcessStep, Service, Testimonial
    from apps.leads.forms import LeadForm
    tracking_keys = ("utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid")
    if request.method == "GET":
        tracking = {key: request.GET.get(key, "")[:200] for key in tracking_keys if request.GET.get(key)}
        if tracking:
            tracking["landing_page"] = request.get_full_path()[:500]
            tracking["referrer"] = request.META.get("HTTP_REFERER", "")[:500]
            request.session["lead_tracking"] = tracking
    tracking_keys = ("utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid")
    if request.method == "GET":
        tracking = {key: request.GET.get(key, "")[:200] for key in tracking_keys if request.GET.get(key)}
        if tracking:
            tracking.update(landing_page=request.get_full_path()[:500], referrer=request.META.get("HTTP_REFERER", "")[:500])
            request.session["lead_tracking"] = tracking
    form = LeadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lead = form.save(commit=False)
        lead.source = "home"
        for key, value in request.session.pop("lead_tracking", {}).items(): setattr(lead, key, value)
        for key, value in request.session.pop("lead_tracking", {}).items():
            setattr(lead, key, value)
        lead.save()
        lead_section=HomeSection.objects.filter(kind=HomeSection.Kind.LEAD).first()
        messages.success(request, lead_section.success_message if lead_section else "Sua solicitação foi enviada com sucesso.")
        return redirect("website:home")
    blocks=[]
    hero=Hero.objects.filter(active=True).prefetch_related("items").first()
    if hero: hero.template="website/partials/hero.html"; blocks.append(hero)
    sections={section.kind:section for section in HomeSection.objects.filter(active=True)}
    templates={"SERVICES":"website/partials/services.html","PROCESS":"website/partials/process.html","TESTIMONIALS":"website/partials/testimonials.html","ARTICLES":"website/partials/blog.html","LEAD":"website/partials/lead_form.html","FAQ":"website/partials/faq.html","CTA":"website/partials/cta.html"}
    for section in sections.values(): section.template=templates[section.kind]; blocks.append(section)
    article_limit=sections.get("ARTICLES").article_limit if sections.get("ARTICLES") else 3
    return render(request, "website/home.html", {
        "seo": build_home_seo(request),
        "lead_form": form,
        "home_blocks": sorted(blocks,key=lambda block:block.order),
        "services":Service.objects.filter(active=True,featured=True).order_by("home_order","order"),
        "process_steps":ProcessStep.objects.filter(active=True), "faqs":FAQ.objects.filter(active=True), "testimonials":Testimonial.objects.filter(active=True),
        "featured_articles": Article.objects.published().select_related("category", "author")[:article_limit],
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
