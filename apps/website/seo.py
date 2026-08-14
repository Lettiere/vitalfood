import json
from urllib.parse import urljoin

from django.conf import settings


def absolute_url(request, path=None):
    """
    Retorna uma URL absoluta sem depender do host de desenvolvimento
    quando PUBLIC_BASE_URL estiver configurada.
    """

    target_path = path or request.path or "/"

    if not target_path.startswith("/"):
        target_path = f"/{target_path}"

    if settings.PUBLIC_BASE_URL:
        return urljoin(
            f"{settings.PUBLIC_BASE_URL}/",
            target_path.lstrip("/"),
        )

    return request.build_absolute_uri(target_path)


def absolute_static_url(request, path):
    if not path:
        return ""

    if path.startswith("http://") or path.startswith("https://"):
        return path

    return absolute_url(
        request,
        path,
    )


def json_ld(data):
    """
    Serialização segura para inclusão dentro de
    <script type="application/ld+json">.
    """

    return (
        json.dumps(
            data,
            ensure_ascii=False,
            separators=(",", ":"),
        )
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def default_seo(request):
    canonical = absolute_url(
        request,
        request.path,
    )

    image_url = absolute_static_url(
        request,
        settings.SEO_DEFAULT_IMAGE,
    )

    return {
        "title": settings.SEO_SITE_NAME,
        "description": settings.SEO_DEFAULT_DESCRIPTION,
        "canonical": canonical,
        "robots": settings.SEO_DEFAULT_ROBOTS,
        "site_name": settings.SEO_SITE_NAME,
        "locale": "pt_BR",
        "language": "pt-BR",
        "type": "website",
        "image_url": image_url,
        "twitter_site": settings.SEO_TWITTER_SITE,
        "structured_data_json": "",
    }


def noindex_seo(
    request,
    *,
    title,
    description="",
):
    seo = default_seo(request)

    seo.update(
        {
            "title": title,
            "description": (
                description
                or settings.SEO_DEFAULT_DESCRIPTION
            ),
            "robots": "noindex,nofollow,noarchive",
            "structured_data_json": "",
        }
    )

    return seo


def home_structured_data(request):
    from apps.dashboard.models import FAQ, Service, SiteSettings
    site=SiteSettings.load()
    home_url = absolute_url(request, "/")

    organization_id = f"{home_url}#organization"
    website_id = f"{home_url}#website"
    webpage_id = f"{home_url}#webpage"

    organization = {
        "@type": "Organization",
        "@id": organization_id,
        "name": site.company_name or settings.SEO_SITE_NAME,
        "url": home_url,
        "email": site.email,
        "telephone": site.phone,
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer service",
            "telephone": site.phone,
            "email": site.email,
            "availableLanguage": "Portuguese",
        },
    }

    website = {
        "@type": "WebSite",
        "@id": website_id,
        "url": home_url,
        "name": settings.SEO_SITE_NAME,
        "inLanguage": "pt-BR",
        "publisher": {
            "@id": organization_id,
        },
    }

    webpage = {
        "@type": "WebPage",
        "@id": webpage_id,
        "url": home_url,
        "name": (
            "Vital Food — Consultoria em Segurança Alimentar"
        ),
        "description": (
            "Consultoria em segurança alimentar, auditoria, "
            "treinamento e qualidade para restaurantes, "
            "cafeterias e cozinhas industriais."
        ),
        "isPartOf": {
            "@id": website_id,
        },
        "about": {
            "@id": organization_id,
        },
        "inLanguage": "pt-BR",
    }

    services = []

    for index, item in enumerate(Service.objects.filter(active=True,featured=True), start=1):
        services.append(
            {
                "@type": "Service",
                "@id": f"{home_url}#service-{index}",
                "name": item.name,
                "description": item.summary,
                "provider": {
                    "@id": organization_id,
                },
                "areaServed": {
                    "@type": "AdministrativeArea",
                    "name": "São Paulo",
                },
            }
        )

    faq = {
        "@type": "FAQPage",
        "@id": f"{home_url}#faq",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": item["answer"],
                },
            }
            for item in ({"question":item.question,"answer":item.answer} for item in FAQ.objects.filter(active=True))
        ],
    }

    return {
        "@context": "https://schema.org",
        "@graph": [
            organization,
            website,
            webpage,
            *services,
            faq,
        ],
    }


def build_home_seo(request):
    seo = default_seo(request)

    seo.update(
        {
            "title": (
                "Vital Food — Consultoria em Segurança Alimentar"
            ),
            "description": (
                "Consultoria em segurança alimentar, auditoria, "
                "treinamento e qualidade para restaurantes, "
                "cafeterias e cozinhas industriais."
            ),
            "canonical": absolute_url(
                request,
                "/",
            ),
            "structured_data_json": json_ld(
                home_structured_data(request)
            ),
        }
    )

    return seo
