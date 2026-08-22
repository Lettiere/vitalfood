from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from apps.access_control.models import GlobalRole
from .models import FooterSettings, HeaderSettings, NavigationItem

class HeaderFooterPublicTests(TestCase):
    def test_header_uses_settings_and_navigation(self):
        header=HeaderSettings.load(); header.cta_text="Agendar conversa"; header.cta_url="https://example.com/agenda"; header.cta_active=True; header.cta_new_tab=True; header.save()
        NavigationItem.objects.create(text="Página dinâmica",url="/pagina/",location="HEADER",order=99)
        response=self.client.get(reverse("website:home"))
        self.assertContains(response,"Agendar conversa"); self.assertContains(response,'href="https://example.com/agenda"'); self.assertContains(response,'target="_blank" rel="noopener noreferrer"'); self.assertContains(response,"Página dinâmica")

    def test_header_cta_can_be_hidden(self):
        header=HeaderSettings.load(); header.cta_active=False; header.save()
        self.assertNotContains(self.client.get(reverse("website:home")),header.cta_text)

    def test_footer_uses_titles_rights_and_visibility(self):
        footer=FooterSettings.load(); footer.navigation_title="Links úteis"; footer.rights_text="Conteúdo protegido."; footer.show_contact=False; footer.save()
        response=self.client.get(reverse("website:home"))
        self.assertContains(response,"Links úteis"); self.assertContains(response,"Conteúdo protegido."); self.assertNotContains(response,f"<h4>{footer.contact_title}</h4>",html=True)

class HeaderFooterDashboardTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user("admin-cms",password="senha-segura-123")
        GlobalRole.objects.create(user=self.user,role=GlobalRole.Role.ADMIN)
        self.client.force_login(self.user)

    def test_specific_admin_routes_render_own_forms(self):
        header=self.client.get(reverse("dashboard:site_header")); footer=self.client.get(reverse("dashboard:site_footer"))
        self.assertEqual(header.status_code,200); self.assertEqual(footer.status_code,200)
        self.assertContains(header,"Edite o logo e o botão principal"); self.assertContains(footer,"Contatos e redes permanecem")

    def test_header_post_updates_public_site(self):
        response=self.client.post(reverse("dashboard:site_header"),{"logo_alt":"Logo Vital Food","cta_text":"CTA administrável","cta_url":"/#lead","cta_active":"on","cta_new_tab":""})
        self.assertRedirects(response,reverse("dashboard:site_header")); self.assertContains(self.client.get(reverse("website:home")),"CTA administrável")

    def test_invalid_external_cta_url_is_rejected(self):
        response=self.client.post(reverse("dashboard:site_header"),{"cta_text":"Inseguro","cta_url":"javascript:alert(1)","cta_active":"on"})
        self.assertEqual(response.status_code,200); self.assertContains(response,"Use um link interno")
