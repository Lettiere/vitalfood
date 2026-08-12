from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.customers.models import Customer
from apps.establishments.models import Establishment
from .models import CustomerMembership, GlobalRole


class TenantPrivilegeTamperingTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.customer_a = Customer.objects.create(name="Empresa A", slug="empresa-a-security")
        self.customer_b = Customer.objects.create(name="Empresa B", slug="empresa-b-security")
        self.admin_a = User.objects.create_user("admin-a")
        self.user_b = User.objects.create_user("member-b")
        CustomerMembership.objects.create(user=self.admin_a, customer=self.customer_a, role=CustomerMembership.Role.CUSTOMER_ADMIN)
        CustomerMembership.objects.create(user=self.user_b, customer=self.customer_b, role=CustomerMembership.Role.CUSTOMER_USER)
        Establishment.objects.create(customer=self.customer_a, name="Local A", slug="local-a")
        Establishment.objects.create(customer=self.customer_b, name="Local B", slug="local-b")

    def url(self, customer):
        return reverse("access_control:establishments", kwargs={"customer_id": customer.public_id})

    def test_customer_admin_stays_inside_own_tenant(self):
        self.client.force_login(self.admin_a)
        self.assertEqual(self.client.get(self.url(self.customer_a)).status_code, 200)
        self.assertEqual(self.client.get(self.url(self.customer_b)).status_code, 404)

    def test_tampered_privilege_post_is_not_accepted(self):
        self.client.force_login(self.admin_a)
        response = self.client.post(self.url(self.customer_b), {"role": "MASTER", "customer": self.customer_b.pk, "is_staff": "true", "is_superuser": "true"})
        self.assertEqual(response.status_code, 405)
        self.admin_a.refresh_from_db()
        self.assertFalse(self.admin_a.is_staff)
        self.assertFalse(self.admin_a.is_superuser)
        self.assertFalse(GlobalRole.objects.filter(user=self.admin_a).exists())

    def test_pk_shaped_external_path_does_not_bypass_uuid_route(self):
        self.client.force_login(self.admin_a)
        self.assertEqual(self.client.get(f"/plataforma/clientes/{self.customer_b.pk}/estabelecimentos/").status_code, 404)
