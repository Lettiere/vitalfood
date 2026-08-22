from django.contrib.auth import get_user_model
from django.forms.models import model_to_dict
from django.test import TestCase
from django.urls import reverse
from apps.access_control.models import GlobalRole
from apps.leads.models import Lead
from .models import Activity, ContactPageSettings, SiteSettings

class ContactPublicTests(TestCase):
    def test_contact_uses_editorial_settings_labels_placeholders_and_button(self):
        settings=ContactPageSettings.load(); settings.eyebrow="CONTATO DO BANCO"; settings.title="Título de contato"; settings.description="Descrição de contato"; settings.form_title="Formulário administrável"; settings.name_label="Seu nome completo"; settings.name_placeholder="Digite seu nome completo"; settings.subject_label="Serviço desejado"; settings.subject_placeholder="Escolha o assunto"; settings.submit_button_text="Enviar contato agora"; settings.save()
        response=self.client.get(reverse("website:contact")); self.assertEqual(response.status_code,200)
        for text in ("CONTATO DO BANCO","Título de contato","Descrição de contato","Formulário administrável","Seu nome completo","Digite seu nome completo","Serviço desejado","Escolha o assunto","Enviar contato agora"): self.assertContains(response,text)
        self.assertNotContains(response,"establishment_type"); self.assertEqual(tuple(response.context["lead_form"].fields),("name","email","phone","company","service_interest","message"))
    def test_company_data_postal_code_and_normalized_whatsapp_come_from_site_settings(self):
        company=SiteSettings.load(); company.email="empresa@example.com"; company.phone="(14) 3333-4444"; company.whatsapp="+55 (14) 99999-8888"; company.address="Rua Teste, 10"; company.city="Botucatu"; company.state="SP"; company.postal_code="18600-000"; company.business_hours="Segunda a sexta"; company.save()
        response=self.client.get(reverse("website:contact"))
        for text in (company.email,company.phone,company.address,company.city,company.state,company.postal_code,company.business_hours): self.assertContains(response,text)
        self.assertContains(response,'href="https://wa.me/5514999998888"')
    def test_empty_whatsapp_has_no_broken_link(self):
        company=SiteSettings.load(); company.whatsapp=""; company.save(); self.assertNotContains(self.client.get(reverse("website:contact")),"https://wa.me/")
    def test_partial_address_has_no_orphan_punctuation(self):
        company=SiteSettings.load(); company.address=""; company.city=""; company.state="SP"; company.postal_code=""; company.save(); response=self.client.get(reverse("website:contact")); self.assertContains(response,">SP<"); self.assertNotContains(response," - SP")
    def test_valid_post_preserves_source_tracking_success_message_and_prg(self):
        settings=ContactPageSettings.load(); settings.success_message="Mensagem dinâmica de sucesso"; settings.save(); self.client.get("/contato/?utm_source=google&utm_medium=cpc&utm_campaign=campanha&utm_content=anuncio&utm_term=alimentos&gclid=abc123",HTTP_REFERER="https://example.com/origem")
        response=self.client.post(reverse("website:contact"),{"name":"Pessoa Contato","email":"pessoa@example.com","phone":"(14) 99999-9999","company":"Empresa","service_interest":"Consultoria","message":"Mensagem"},follow=True); self.assertRedirects(response,reverse("website:contact")); self.assertContains(response,"Mensagem dinâmica de sucesso"); lead=Lead.objects.get(email="pessoa@example.com")
        self.assertEqual((lead.source,lead.utm_source,lead.utm_medium,lead.utm_campaign,lead.utm_content,lead.utm_term,lead.gclid),("contact","google","cpc","campanha","anuncio","alimentos","abc123")); self.assertIn("/contato/?utm_source=google",lead.landing_page); self.assertEqual(lead.referrer,"https://example.com/origem")
        count=Lead.objects.count(); self.client.get(reverse("website:contact")); self.assertEqual(Lead.objects.count(),count)
    def test_contact_texts_do_not_leak_to_home(self):
        settings=ContactPageSettings.load(); settings.name_label="Rótulo exclusivo do contato"; settings.name_placeholder="Placeholder exclusivo do contato"; settings.save(); self.assertContains(self.client.get(reverse("website:contact")),settings.name_label); home=self.client.get(reverse("website:home")); self.assertEqual(home.status_code,200); self.assertNotContains(home,settings.name_label); self.assertNotContains(home,settings.name_placeholder)

class ContactDashboardTests(TestCase):
    def _user(self,role):
        user=get_user_model().objects.create_user(f"contact-{role.lower()}",password="senha-segura-123"); GlobalRole.objects.create(user=user,role=role); return user
    def test_admin_route_updates_settings_without_duplicating_site_settings(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); url=reverse("dashboard:site_contact"); self.assertEqual(self.client.get(url).status_code,200); company_count=SiteSettings.objects.count(); activity_count=Activity.objects.count(); settings=ContactPageSettings.load(); data=model_to_dict(settings); data["title"]="Contato atualizado no Dashboard"; response=self.client.post(url,data); self.assertRedirects(response,url); self.assertEqual(SiteSettings.objects.count(),company_count); self.assertEqual(Activity.objects.count(),activity_count+1); self.assertContains(self.client.get(reverse("website:contact")),"Contato atualizado no Dashboard")
    def test_user_without_admin_permission_is_denied(self):
        self.client.force_login(self._user(GlobalRole.Role.CONSULTANT)); self.assertEqual(self.client.get(reverse("dashboard:site_contact")).status_code,403)
