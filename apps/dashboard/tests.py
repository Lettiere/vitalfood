from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from apps.customers.models import Customer
from apps.leads.models import Lead

class DashboardPhaseOneTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user("admin", password="safe-pass-123", is_staff=True)
    def test_dashboard_requires_login(self):
        self.assertEqual(self.client.get(reverse("dashboard:index")).status_code, 302)
    def test_admin_crud_is_backend_protected(self):
        user=get_user_model().objects.create_user("basic", password="safe-pass-123")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("dashboard:module", args=["leads"])).status_code, 403)
    def test_lead_conversion_is_idempotent(self):
        lead=Lead.objects.create(name="Empresa Exemplo", phone="11999999999", email="contato@example.com", establishment_type="Restaurante")
        self.client.force_login(self.user)
        url=reverse("dashboard:lead_convert", args=[lead.pk])
        self.client.post(url); self.client.post(url)
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.WON)
        self.assertEqual(Customer.objects.filter(email="contato@example.com").count(), 1)
    def test_utm_session_is_persisted_on_public_form(self):
        self.client.get(reverse("website:home")+"?utm_source=google&utm_campaign=seguranca&gclid=abc")
        self.client.post(reverse("website:home"), {"name":"Maria", "phone":"11999999999", "email":"maria@example.com", "establishment_type":"Restaurante", "message":"Contato"})
        lead=Lead.objects.get(email="maria@example.com")
        self.assertEqual((lead.utm_source, lead.utm_campaign, lead.gclid), ("google", "seguranca", "abc"))
    @override_settings(GOOGLE_TAG_MANAGER_ID="")
    def test_gtm_is_absent_when_disabled(self):
        self.assertNotContains(self.client.get(reverse("website:home")), "googletagmanager.com")
    @override_settings(GOOGLE_TAG_MANAGER_ID="GTM-TEST123")
    def test_gtm_is_rendered_when_enabled(self):
        self.assertContains(self.client.get(reverse("website:home")), "GTM-TEST123")
