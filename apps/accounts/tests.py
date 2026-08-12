from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils.crypto import get_random_string


class AuthenticationFlowTests(TestCase):
    def setUp(self):
        self.password = get_random_string(32)
        self.user = get_user_model().objects.create_user("flow-user", password=self.password)

    def test_public_routes_and_anonymous_protection(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code, 200)
        self.assertRedirects(self.client.get(reverse("dashboard:index")), "/")

    def test_login_default_and_authenticated_login_page(self):
        response = self.client.post(reverse("accounts:login"), {"username": self.user.username, "password": self.password})
        self.assertRedirects(response, reverse("dashboard:index"))
        self.assertRedirects(self.client.get(reverse("accounts:login")), reverse("dashboard:index"))

    def test_safe_next_is_accepted(self):
        response = self.client.post(reverse("accounts:login") + "?next=/dashboard/", {"username": self.user.username, "password": self.password, "next": "/dashboard/"})
        self.assertRedirects(response, "/dashboard/")

    def test_external_next_is_rejected(self):
        response = self.client.post(reverse("accounts:login") + "?next=https://malicious.example/", {"username": self.user.username, "password": self.password, "next": "https://malicious.example/"})
        self.assertRedirects(response, reverse("dashboard:index"))

    def test_logout_is_post_only_and_ends_session(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, "/")
        self.assertRedirects(self.client.get(reverse("dashboard:index")), "/")
        self.assertIn("no-store", response["Cache-Control"])

    def test_csrf_is_enforced_on_login_and_logout(self):
        csrf_client = Client(enforce_csrf_checks=True)
        self.assertEqual(csrf_client.post(reverse("accounts:login"), {"username": self.user.username, "password": self.password}).status_code, 403)
        csrf_client.force_login(self.user)
        self.assertEqual(csrf_client.post(reverse("accounts:logout")).status_code, 403)

    @override_settings(DEBUG=False)
    def test_unknown_web_redirects_but_technical_404_does_not(self):
        self.assertRedirects(self.client.get("/pagina-inexistente/", HTTP_ACCEPT="text/html"), "/", fetch_redirect_response=False)
        self.assertEqual(self.client.get("/static/inexistente.css").status_code, 404)
        self.assertEqual(self.client.get("/api/inexistente/", HTTP_ACCEPT="application/json").status_code, 404)
