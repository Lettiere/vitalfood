from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from apps.leads.forms import LeadForm
from .models import (AboutPageSettings, ArticlesPageSettings, CompanyValue, ContactPageSettings, FooterSettings, HeaderSettings, Hero, PageSEO, ProcessPageSettings, ProcessStep, Professional, ServicesPageSettings)

class CMSFoundationTests(TestCase):
    def test_singletons_load_and_cannot_multiply(self):
        for model in (AboutPageSettings, ServicesPageSettings, ProcessPageSettings, ContactPageSettings, ArticlesPageSettings, HeaderSettings, FooterSettings):
            first=model.load()
            with self.assertRaises(ValidationError): model().save()
            self.assertEqual(first.pk,1); self.assertEqual(model.objects.count(),1)

    def test_seeded_settings_and_values_exist(self):
        self.assertEqual(AboutPageSettings.load().mission_eyebrow,"NOSSA MISSÃO")
        self.assertEqual(ServicesPageSettings.load().cta_title,"Não encontrou o que precisa?")
        self.assertEqual(ProcessPageSettings.load().step_label,"Passo")
        self.assertEqual(ContactPageSettings.load().submit_button_text,"Enviar mensagem")
        self.assertEqual(ArticlesPageSettings.load().read_more_text,"Ler artigo →")
        self.assertEqual(CompanyValue.objects.count(),3)

    def test_foundation_content_models(self):
        person=Professional.objects.create(first_name="Ana",professional_title="Nutricionista")
        value=CompanyValue.objects.create(title="Segurança",description="Proteção",icon="✓")
        self.assertEqual(str(person),"Ana"); self.assertEqual(str(value),"Segurança")

    def test_process_step_and_hero_fields(self):
        step=ProcessStep.objects.create(number="01",icon="☎",title="Contato",description="Conversa")
        hero=Hero.objects.first(); hero.experience_title="+ de 10 anos"; hero.experience_text="Experiência combinada"; hero.save()
        self.assertEqual(step.number,"01"); self.assertEqual(hero.experience_title,"+ de 10 anos")

    def test_page_seo_is_unique_per_page(self):
        self.assertTrue(PageSEO.objects.filter(page=PageSEO.Page.HOME).exists())
        with self.assertRaises(IntegrityError):
            with transaction.atomic(): PageSEO.objects.create(page=PageSEO.Page.HOME)

    def test_public_lead_form_uses_approved_fields(self):
        self.assertEqual(tuple(LeadForm().fields),("name","email","phone","company","service_interest","message"))
