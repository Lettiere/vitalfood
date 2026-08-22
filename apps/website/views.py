from django.conf import settings
from django.contrib import messages
from django.http import FileResponse, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .seo import absolute_url, build_home_seo, institutional_seo


@require_http_methods(["GET", "POST"])
def home(request):
    from apps.articles.models import Article
    from apps.dashboard.models import ArticlesPageSettings, FAQ, Hero, HomeSection, ProcessStep, Service, Testimonial
    from apps.leads.forms import LeadForm
    from apps.leads.services import capture_lead_tracking, save_public_lead
    if request.method == "GET":
        capture_lead_tracking(request)
    form = LeadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        save_public_lead(request, form, source="home")
        lead_section=HomeSection.objects.filter(kind=HomeSection.Kind.LEAD).first()
        messages.success(request, lead_section.success_message if lead_section else "Sua solicitação foi enviada com sucesso.")
        return redirect("website:home")
    blocks=[]
    hero=Hero.objects.filter(active=True).order_by("order", "id").first()
    if hero: hero.template="website/partials/hero.html"; blocks.append(hero)
    sections={section.kind:section for section in HomeSection.objects.filter(active=True)}
    templates={"SERVICES":"website/partials/services.html","PROCESS":"website/partials/process.html","TESTIMONIALS":"website/partials/testimonials.html","ARTICLES":"website/partials/blog.html","LEAD":"website/partials/lead_form.html","FAQ":"website/partials/faq.html","CTA":"website/partials/cta.html"}
    for section in sections.values(): section.template=templates[section.kind]; blocks.append(section)
    article_limit=sections.get("ARTICLES").article_limit if sections.get("ARTICLES") else 3
    return render(request, "website/home.html", {
        "seo": build_home_seo(request,editorial_title=hero.title_line_one if hero else "",editorial_description=hero.description if hero else "",page_image=hero.image if hero and hero.image else None),
        "lead_form": form,
        "home_blocks": sorted(blocks,key=lambda block:block.order),
        "services":Service.objects.filter(active=True,featured=True).order_by("home_order","order"),
        "process_steps":ProcessStep.objects.filter(active=True).order_by("order", "id"), "faqs":FAQ.objects.filter(active=True).order_by("order", "id"), "testimonials":Testimonial.objects.filter(active=True).order_by("order", "id"),
        "featured_articles": Article.objects.published().select_related("category", "author")[:article_limit],
        "articles_settings": ArticlesPageSettings.load(),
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
def about(request):
    from apps.dashboard.models import AboutPageSettings, CompanyValue, PageSEO, Professional
    page_settings=AboutPageSettings.load()
    return render(request,"website/about.html",{
        "about_settings":page_settings,
        "professionals":Professional.objects.filter(active=True).order_by("order","id"),
        "company_values":CompanyValue.objects.filter(active=True).order_by("order","id"),
        "seo":institutional_seo(request,page=PageSEO.Page.ABOUT,editorial_title=page_settings.about_title or page_settings.mission_title,editorial_description=page_settings.about_description or page_settings.mission_description,active=page_settings.active,page_image=page_settings.about_image or page_settings.mission_image),
    })
def services(request):
    from apps.dashboard.models import PageSEO, Service, ServicesPageSettings
    page_settings=ServicesPageSettings.load()

    return render(
        request,
        "website/services.html",
        {
            "services_settings": page_settings,
            "services": Service.objects.filter(active=True).order_by("order", "name", "id"),
            "seo":institutional_seo(request,page=PageSEO.Page.SERVICES,editorial_title=page_settings.title,editorial_description=page_settings.description,active=page_settings.active),
        },
    )
def contact(request):
    from apps.dashboard.models import ContactPageSettings, PageSEO, SiteSettings
    from apps.leads.forms import LeadForm, configure_lead_form_presentation
    from apps.leads.services import capture_lead_tracking, save_public_lead

    site_settings = SiteSettings.load()
    contact_settings = ContactPageSettings.load()
    form = configure_lead_form_presentation(LeadForm(request.POST or None),labels={"name":contact_settings.name_label,"email":contact_settings.email_label_form,"phone":contact_settings.phone_label_form,"company":contact_settings.company_label,"service_interest":contact_settings.subject_label,"message":contact_settings.message_label},placeholders={"name":contact_settings.name_placeholder,"email":contact_settings.email_placeholder,"phone":contact_settings.phone_placeholder,"company":contact_settings.company_placeholder,"service_interest":contact_settings.subject_placeholder,"message":contact_settings.message_placeholder})
    if request.method == "GET": capture_lead_tracking(request)

    if request.method == "POST" and form.is_valid():
        save_public_lead(request, form, source="contact")

        messages.success(
            request,
            contact_settings.success_message,
        )

        return redirect("website:contact")

    locality = " - ".join(part for part in (site_settings.city, site_settings.state) if part)
    contact_address = [part for part in (site_settings.address, locality, site_settings.postal_code) if part]
    whatsapp_digits = "".join(character for character in site_settings.whatsapp if character.isdigit())
    return render(
        request,
        "website/contact.html",
        {
            "site_settings": site_settings,
            "contact_settings": contact_settings,
            "lead_form": form,
            "contact_address": contact_address,
            "whatsapp_digits": whatsapp_digits,
            "seo":institutional_seo(request,page=PageSEO.Page.CONTACT,editorial_title=contact_settings.title,editorial_description=contact_settings.description,active=contact_settings.active),
        },
    )

def process_page(request):
    from apps.dashboard.models import PageSEO, ProcessPageSettings, ProcessStep
    page_settings=ProcessPageSettings.load()

    return render(
        request,
        "website/process.html",
        {
            "process_settings": page_settings,
            "process_steps": ProcessStep.objects.filter(active=True).order_by("order", "id"),
            "seo":institutional_seo(request,page=PageSEO.Page.PROCESS,editorial_title=page_settings.title,editorial_description=page_settings.description,active=page_settings.active),
        },
    )
