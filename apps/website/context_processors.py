from django.conf import settings

from .seo import default_seo


def seo_defaults(request):
    return {
        "seo": default_seo(request),
    }


def site_settings(request):
    from apps.dashboard.models import FooterSettings, HeaderSettings, NavigationItem, SiteSettings

    site = SiteSettings.load()
    return {
        "site_settings": site,
        "site_whatsapp_digits": "".join(character for character in site.whatsapp if character.isdigit()),
        "header_settings": HeaderSettings.load(),
        "footer_settings": FooterSettings.load(),
        "header_navigation": NavigationItem.objects.filter(
            location="HEADER",
            active=True,
        ).order_by("order", "id"),
        "footer_navigation": NavigationItem.objects.filter(
            location="FOOTER",
            active=True,
        ).order_by("order", "id"),
        "google_tag_manager_id": settings.GOOGLE_TAG_MANAGER_ID,
        "pwa_debug": settings.DEBUG,
    }
