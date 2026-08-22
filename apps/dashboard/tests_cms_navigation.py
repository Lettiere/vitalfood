import importlib
from pathlib import Path

from django.apps import apps as django_apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.access_control.models import GlobalRole
from .models import Activity, NavigationItem


class NavigationDashboardCMS29Tests(TestCase):
    def setUp(self):
        self.admin=get_user_model().objects.create_user("navigation-admin",password="senha-segura-123"); GlobalRole.objects.create(user=self.admin,role=GlobalRole.Role.ADMIN); self.client.force_login(self.admin)

    def _data(self,**changes):
        data={"text":"Link administrável","url":"/contato/","location":NavigationItem.Location.HEADER,"order":20,"active":"on","new_tab":""}; data.update(changes); return data

    def test_dashboard_route_has_header_and_footer_sections(self):
        response=self.client.get(reverse("dashboard:site_navigation")); self.assertEqual(response.status_code,200); self.assertContains(response,"Menu principal"); self.assertContains(response,"Navegação do rodapé"); self.assertContains(response,"Novo item")

    def test_create_edit_and_activity(self):
        before=Activity.objects.count(); response=self.client.post(reverse("dashboard:site_navigation_create"),self._data()); self.assertRedirects(response,reverse("dashboard:site_navigation")); item=NavigationItem.objects.get(text="Link administrável"); self.assertEqual(item.url,"/contato/"); self.assertEqual(Activity.objects.count(),before+1)
        response=self.client.post(reverse("dashboard:site_navigation_edit",args=[item.pk]),self._data(text="Link editado",url="#faq",location=NavigationItem.Location.FOOTER,order=3,new_tab="on")); self.assertRedirects(response,reverse("dashboard:site_navigation")); item.refresh_from_db(); self.assertEqual(item.text,"Link editado"); self.assertEqual(item.url,"#faq"); self.assertEqual(item.location,NavigationItem.Location.FOOTER); self.assertTrue(item.new_tab); self.assertEqual(Activity.objects.count(),before+2)

    def test_safe_internal_anchor_http_and_https_urls_are_accepted(self):
        for index,url in enumerate(("/como-funciona/","#faq","http://example.com/a","https://example.com/b"),start=1):
            with self.subTest(url=url):
                response=self.client.post(reverse("dashboard:site_navigation_create"),self._data(text=f"Seguro {index}",url=url,order=30+index)); self.assertRedirects(response,reverse("dashboard:site_navigation")); self.assertTrue(NavigationItem.objects.filter(text=f"Seguro {index}",url=url).exists())

    def test_javascript_data_and_vbscript_urls_are_rejected(self):
        for index,url in enumerate(("javascript:alert(1)","data:text/html,teste","vbscript:msgbox(1)"),start=1):
            with self.subTest(url=url):
                response=self.client.post(reverse("dashboard:site_navigation_create"),self._data(text=f"Inseguro {index}",url=url)); self.assertEqual(response.status_code,200); self.assertFormError(response.context["form"],"url","Use um link interno iniciado por /, uma âncora iniciada por # ou uma URL completa com http:// ou https://."); self.assertFalse(NavigationItem.objects.filter(text=f"Inseguro {index}").exists())

    def test_toggle_is_post_only_and_records_activity(self):
        item=NavigationItem.objects.create(text="Alternável",url="/",location=NavigationItem.Location.HEADER,active=True); url=reverse("dashboard:site_navigation_toggle",args=[item.pk]); before=Activity.objects.count(); self.assertEqual(self.client.get(url).status_code,405); item.refresh_from_db(); self.assertTrue(item.active); self.assertRedirects(self.client.post(url),reverse("dashboard:site_navigation")); item.refresh_from_db(); self.assertFalse(item.active); self.assertEqual(Activity.objects.count(),before+1)

    def test_user_without_permission_receives_403(self):
        self.client.logout(); user=get_user_model().objects.create_user("navigation-consultant"); GlobalRole.objects.create(user=user,role=GlobalRole.Role.CONSULTANT); self.client.force_login(user)
        for url in (reverse("dashboard:site_navigation"),reverse("dashboard:site_navigation_create")): self.assertEqual(self.client.get(url).status_code,403)


class NavigationPublicCMS29Tests(TestCase):
    def setUp(self):
        NavigationItem.objects.update(active=False)

    def test_header_and_footer_filter_location_active_and_order_by_order_id(self):
        header_second=NavigationItem.objects.create(text="Header segundo",url="/segundo/",location=NavigationItem.Location.HEADER,order=2,active=True)
        header_first_a=NavigationItem.objects.create(text="Header primeiro A",url="/primeiro-a/",location=NavigationItem.Location.HEADER,order=1,active=True)
        header_first_b=NavigationItem.objects.create(text="Header primeiro B",url="/primeiro-b/",location=NavigationItem.Location.HEADER,order=1,active=True)
        header_hidden=NavigationItem.objects.create(text="Header oculto",url="/oculto/",location=NavigationItem.Location.HEADER,order=0,active=False)
        footer=NavigationItem.objects.create(text="Footer público",url="/rodape/",location=NavigationItem.Location.FOOTER,order=1,active=True)
        footer_hidden=NavigationItem.objects.create(text="Footer oculto",url="/rodape-oculto/",location=NavigationItem.Location.FOOTER,order=0,active=False)
        response=self.client.get(reverse("website:home")); self.assertEqual(list(response.context["header_navigation"]),[header_first_a,header_first_b,header_second]); self.assertEqual(list(response.context["footer_navigation"]),[footer]); self.assertNotIn(header_hidden,response.context["header_navigation"]); self.assertNotIn(footer_hidden,response.context["footer_navigation"])

    def test_new_tab_is_safe_in_header_and_footer(self):
        NavigationItem.objects.create(text="Header externo",url="https://example.com/header",location=NavigationItem.Location.HEADER,order=1,active=True,new_tab=True); NavigationItem.objects.create(text="Footer externo",url="https://example.com/footer",location=NavigationItem.Location.FOOTER,order=1,active=True,new_tab=True)
        response=self.client.get(reverse("website:home")); self.assertContains(response,'href="https://example.com/header" target="_blank" rel="noopener noreferrer"',html=False); self.assertContains(response,'href="https://example.com/footer" target="_blank" rel="noopener noreferrer"',html=False)

    def test_footer_does_not_fallback_to_header_items(self):
        header=NavigationItem.objects.create(text="Somente no Header",url="/header/",location=NavigationItem.Location.HEADER,active=True); response=self.client.get(reverse("website:home")); self.assertIn(header,response.context["header_navigation"]); self.assertEqual(list(response.context["footer_navigation"]),[])
        footer_template=(settings.BASE_DIR/"templates/_layout/partials/site_footer.html").read_text(encoding="utf-8"); self.assertNotIn("header_navigation",footer_template)

    def test_mobile_global_menu_keeps_navigation_contract(self):
        NavigationItem.objects.create(text="Link móvel",url="/contato/",location=NavigationItem.Location.HEADER,active=True); response=self.client.get(reverse("website:home")); self.assertContains(response,"Link móvel"); self.assertContains(response,'class="burger"'); self.assertContains(response,'aria-expanded="false"')
        javascript=(settings.BASE_DIR/"apps/website/static/website/js/vital-food.js").read_text(encoding="utf-8"); self.assertIn('navigation.querySelectorAll(".navlinks a, .nav-actions a")',javascript); self.assertIn('classList.toggle("nav-open"',javascript)

    def test_login_is_a_regular_header_item_after_articles(self):
        articles=NavigationItem.objects.create(text="Artigos",url="/artigos/",location=NavigationItem.Location.HEADER,order=7,active=True)
        login=NavigationItem.objects.create(text="Login",url=reverse("accounts:login"),location=NavigationItem.Location.HEADER,order=8,active=True,new_tab=False)

        response=self.client.get(reverse("website:home"))

        self.assertEqual(list(response.context["header_navigation"]),[articles,login])
        self.assertContains(response,f'<a href="{reverse("accounts:login")}">Login</a>',html=False)
        self.assertContains(response,'class="burger"')
        self.assertNotIn(login,response.context["footer_navigation"])
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code,200)

        user=get_user_model().objects.create_user("authenticated-navigation-user")
        self.client.force_login(user)
        authenticated_home=self.client.get(reverse("website:home"))
        self.assertContains(authenticated_home,f'<a href="{reverse("accounts:login")}">Login</a>',html=False)
        self.assertRedirects(self.client.get(reverse("accounts:login")),reverse("dashboard:index"))


class NavigationLoginMigrationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.migration=importlib.import_module("apps.dashboard.migrations.0007_ensure_header_login_navigation")

    def test_migration_creates_login_when_absent_and_is_idempotent(self):
        NavigationItem.objects.filter(location=NavigationItem.Location.HEADER,text__iexact="Login").delete()
        NavigationItem.objects.filter(location=NavigationItem.Location.HEADER,url=reverse("accounts:login")).delete()

        self.migration.ensure_header_login_navigation(django_apps,None)
        self.migration.ensure_header_login_navigation(django_apps,None)

        items=NavigationItem.objects.filter(location=NavigationItem.Location.HEADER,url=reverse("accounts:login"))
        self.assertEqual(items.count(),1)
        item=items.get()
        self.assertEqual(item.text,"Login")
        self.assertEqual(item.order,8)
        self.assertTrue(item.active)
        self.assertFalse(item.new_tab)

    def test_migration_preserves_custom_header_login(self):
        NavigationItem.objects.filter(location=NavigationItem.Location.HEADER,text__iexact="Login").delete()
        NavigationItem.objects.filter(location=NavigationItem.Location.HEADER,url=reverse("accounts:login")).delete()
        custom=NavigationItem.objects.create(location=NavigationItem.Location.HEADER,text="LOGIN",url="/acesso-customizado/",order=42,active=False,new_tab=True)

        self.migration.ensure_header_login_navigation(django_apps,None)

        custom.refresh_from_db()
        self.assertEqual((custom.url,custom.order,custom.active,custom.new_tab),("/acesso-customizado/",42,False,True))
        self.assertFalse(NavigationItem.objects.filter(location=NavigationItem.Location.HEADER,url=reverse("accounts:login")).exists())
