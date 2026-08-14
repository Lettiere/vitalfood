from django.contrib import admin
from .models import Activity, Consultancy, ConsultantProfile, FAQ, Service, SiteSettings, Testimonial

admin.site.register(Service)
admin.site.register(ConsultantProfile)
admin.site.register(Consultancy)
admin.site.register(Activity)
admin.site.register(FAQ)
admin.site.register(Testimonial)

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()
