from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.customers.models import Customer
from apps.establishments.models import Establishment
from .models import CustomerMembership, GlobalRole
from .services import accessible_customers, scope_queryset


class TenantIsolationTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.customer_a = Customer.objects.create(name="Tenant A", slug="tenant-a")
        self.customer_b = Customer.objects.create(name="Tenant B", slug="tenant-b")
        self.a = Establishment.objects.create(customer=self.customer_a, name="Unidade A", slug="a")
        self.b = Establishment.objects.create(customer=self.customer_b, name="Unidade B", slug="b")
        self.user_a = User.objects.create_user("user_a", password="test-pass")
        self.user_b = User.objects.create_user("user_b", password="test-pass")
        self.unlinked = User.objects.create_user("unlinked", password="test-pass")
        self.master = User.objects.create_user("master", password="test-pass")
        self.consultant = User.objects.create_user("consultant", password="test-pass")
        CustomerMembership.objects.create(user=self.user_a, customer=self.customer_a, role=CustomerMembership.Role.CUSTOMER_USER)
        CustomerMembership.objects.create(user=self.user_b, customer=self.customer_b, role=CustomerMembership.Role.CUSTOMER_ADMIN)
        CustomerMembership.objects.create(user=self.consultant, customer=self.customer_a, role=CustomerMembership.Role.CONSULTANT)
        GlobalRole.objects.create(user=self.master, role=GlobalRole.Role.MASTER)
        GlobalRole.objects.create(user=self.consultant, role=GlobalRole.Role.CONSULTANT)

    def url(self, customer):
        return reverse("access_control:establishments", kwargs={"customer_id": customer.public_id})

    def test_customer_a_allowed_and_customer_b_concealed(self):
        self.client.force_login(self.user_a)
        self.assertEqual(self.client.get(self.url(self.customer_a)).status_code, 200)
        self.assertEqual(self.client.get(self.url(self.customer_b)).status_code, 404)

    def test_customer_users_only_see_own_querysets(self):
        self.assertEqual(list(scope_queryset(Establishment.objects.all(), self.user_a)), [self.a])
        self.assertEqual(list(scope_queryset(Establishment.objects.all(), self.user_b)), [self.b])

    def test_master_accesses_both(self):
        self.client.force_login(self.master)
        self.assertEqual(self.client.get(self.url(self.customer_a)).status_code, 200)
        self.assertEqual(self.client.get(self.url(self.customer_b)).status_code, 200)

    def test_consultant_only_authorized_customer(self):
        self.client.force_login(self.consultant)
        self.assertEqual(self.client.get(self.url(self.customer_a)).status_code, 200)
        self.assertEqual(self.client.get(self.url(self.customer_b)).status_code, 404)

    def test_unlinked_user_has_no_business_access(self):
        self.assertFalse(accessible_customers(self.unlinked).exists())
        self.client.force_login(self.unlinked)
        self.assertEqual(self.client.get(self.url(self.customer_a)).status_code, 404)

    def test_invalid_tenant_is_not_accepted(self):
        self.client.force_login(self.master)
        self.assertEqual(self.client.get("/plataforma/clientes/00000000-0000-0000-0000-000000000000/estabelecimentos/").status_code, 404)

