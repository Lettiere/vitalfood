from .seo import default_seo
from django.conf import settings
from django.conf import settings


def seo_defaults(request):
    return {
        "seo": default_seo(request),
    }

def site_settings(request):
    from apps.dashboard.models import NavigationItem, SiteSettings
    return {"site_settings": SiteSettings.load(), "header_navigation":NavigationItem.objects.filter(location="HEADER",active=True), "footer_navigation":NavigationItem.objects.filter(location="FOOTER",active=True), "google_tag_manager_id": settings.GOOGLE_TAG_MANAGER_ID}

def site_settings(request):
    from apps.dashboard.models import SiteSettings
    return {"site_settings": SiteSettings.load(), "google_tag_manager_id": settings.GOOGLE_TAG_MANAGER_ID, "pwa_debug": settings.DEBUG}
