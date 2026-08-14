from django.conf import settings
from django.db import models

class Lead(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW", "Novo"
        CONTACTED = "CONTACTED", "Contatado"
        QUALIFIED = "QUALIFIED", "Qualificado"
        DIAGNOSIS = "DIAGNOSIS", "Diagnóstico"
        PROPOSAL = "PROPOSAL", "Proposta"
        WON = "WON", "Ganho"
        LOST = "LOST", "Perdido"
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=32)
    email = models.EmailField()
    establishment_type = models.CharField(max_length=80)
    message = models.TextField(blank=True, max_length=2000)
    source = models.CharField(max_length=80, default="home")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    company = models.CharField(max_length=160, blank=True)
    whatsapp = models.CharField(max_length=32, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=2, blank=True)
    service_interest = models.CharField(max_length=140, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="owned_leads")
    notes = models.TextField(blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    customer = models.ForeignKey("customers.Customer", null=True, blank=True, on_delete=models.SET_NULL, related_name="source_leads")
    utm_source = models.CharField(max_length=200, blank=True)
    utm_medium = models.CharField(max_length=200, blank=True)
    utm_campaign = models.CharField(max_length=200, blank=True)
    utm_content = models.CharField(max_length=200, blank=True)
    utm_term = models.CharField(max_length=200, blank=True)
    landing_page = models.CharField(max_length=500, blank=True)
    referrer = models.CharField(max_length=500, blank=True)
    gclid = models.CharField(max_length=200, blank=True)
    class Meta:
        ordering = ("-created_at",)
    def __str__(self):
        return f"{self.name} ({self.email})"
