from pathlib import Path

from django.conf import settings
from django.test import TestCase


class MobileNavigationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.header = (settings.BASE_DIR / "templates/_layout/partials/site_header.html").read_text(encoding="utf-8")
        cls.css = (settings.BASE_DIR / "apps/website/static/website/css/vital-food.css").read_text(encoding="utf-8")
        cls.javascript = (settings.BASE_DIR / "apps/website/static/website/js/vital-food.js").read_text(encoding="utf-8")

    def test_header_exposes_accessible_burger_and_all_actions(self):
        self.assertIn('class="burger"', self.header)
        self.assertIn('aria-expanded="false"', self.header)
        self.assertIn("header_navigation", self.header)
        self.assertIn("header_settings.cta_active", self.header)
        self.assertIn("header_settings.cta_text", self.header)
        self.assertIn('class="nav-actions"', self.header)

    def test_mobile_css_has_open_states_without_changing_desktop_rules(self):
        mobile = self.css[self.css.index("@media(max-width:680px)"):]
        self.assertIn(".nav.nav-open .navlinks", mobile)
        self.assertIn(".nav.nav-open .nav-actions", mobile)
        self.assertIn("flex-wrap:wrap", mobile)
        self.assertIn("flex-direction:column", mobile)
        self.assertIn(".burger", mobile)

    def test_javascript_covers_toggle_links_escape_and_desktop_reset(self):
        for contract in (
            'querySelector(".nav")',
            'querySelector(".burger")',
            'classList.toggle("nav-open"',
            'setAttribute("aria-expanded"',
            '"Fechar menu"',
            '"Abrir menu"',
            '".navlinks a, .nav-actions a"',
            'event.key === "Escape"',
            'matchMedia("(min-width: 681px)")',
            'document.querySelectorAll(".faq-item")',
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, self.javascript)
