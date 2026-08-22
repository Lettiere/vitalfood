from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.forms.models import model_to_dict
from django.test import TestCase, override_settings
from django.urls import reverse
from apps.access_control.models import GlobalRole
from .models import AboutPageSettings, CompanyValue, Professional

class AboutPublicTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass(); cls.media=TemporaryDirectory(); cls.override=override_settings(MEDIA_ROOT=Path(cls.media.name)); cls.override.enable()
    @classmethod
    def tearDownClass(cls):
        cls.override.disable(); cls.media.cleanup(); super().tearDownClass()
    def _image(self,name="foto.png"):
        stream=BytesIO(); Image.new("RGB",(80,100),"green").save(stream,"PNG"); return SimpleUploadedFile(name,stream.getvalue(),content_type="image/png")
    def test_about_is_200_and_uses_database_settings(self):
        settings=AboutPageSettings.load(); settings.mission_title="Missão administrável"; settings.about_title="Apresentação administrável"; settings.values_title="Valores administráveis"; settings.save()
        response=self.client.get(reverse("website:about")); self.assertEqual(response.status_code,200)
        for text in ("Missão administrável","Apresentação administrável","Valores administráveis"): self.assertContains(response,text)
        self.assertNotContains(response,"Levar segurança, ciência e<br>")
    def test_professional_visibility_order_image_alt_and_safe_links(self):
        second=Professional.objects.create(first_name="Segunda",order=20,active=True)
        first=Professional.objects.create(first_name="Primeira",last_name="Pessoa",professional_title="Nutricionista",registration_number="CRN 123",photo=self._image(),photo_alt="Retrato profissional",short_bio="Resumo",bio="Biografia",specialties="Segurança alimentar",instagram="https://instagram.com/exemplo",linkedin="https://linkedin.com/in/exemplo",order=10,active=True)
        Professional.objects.create(first_name="Oculta",order=1,active=False)
        response=self.client.get(reverse("website:about")); self.assertEqual(list(response.context["professionals"]),[first,second]); self.assertNotContains(response,"Oculta"); self.assertContains(response,'alt="Retrato profissional"'); self.assertContains(response,'target="_blank" rel="noopener noreferrer"')
    def test_company_values_visibility_and_order(self):
        CompanyValue.objects.all().update(active=False); second=CompanyValue.objects.create(title="Segundo",description="Dois",order=20); first=CompanyValue.objects.create(title="Primeiro",description="Um",order=10); CompanyValue.objects.create(title="Oculto",description="Não mostrar",order=1,active=False)
        response=self.client.get(reverse("website:about")); self.assertEqual(list(response.context["company_values"]),[first,second]); self.assertNotContains(response,"Oculto")

class AboutDashboardTests(TestCase):
    def _user(self,role):
        user=get_user_model().objects.create_user(f"user-{role.lower()}",password="senha-segura-123"); GlobalRole.objects.create(user=user,role=role); return user
    def test_admin_access_and_settings_post_reflect_publicly(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); self.assertEqual(self.client.get(reverse("dashboard:site_about")).status_code,200)
        settings=AboutPageSettings.load(); data=model_to_dict(settings,exclude=("mission_image","about_image")); data["mission_title"]="Missão alterada no Dashboard"; data["about_title"]="Apresentação alterada no Dashboard"
        response=self.client.post(reverse("dashboard:site_about"),data); self.assertRedirects(response,reverse("dashboard:site_about")); public=self.client.get(reverse("website:about")); self.assertContains(public,"Missão alterada no Dashboard"); self.assertContains(public,"Apresentação alterada no Dashboard")
    def test_professional_and_value_specific_forms(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN))
        response=self.client.post(reverse("dashboard:site_about_professional_create"),{"first_name":"Nova","last_name":"Profissional","professional_title":"Nutricionista","instagram":"https://instagram.com/nova","order":2,"active":"on"}); self.assertRedirects(response,reverse("dashboard:site_about")); self.assertTrue(Professional.objects.filter(first_name="Nova").exists())
        response=self.client.post(reverse("dashboard:site_about_value_create"),{"title":"Transparência","description":"Relações claras.","icon":"◇","order":4,"active":"on"}); self.assertRedirects(response,reverse("dashboard:site_about")); self.assertTrue(CompanyValue.objects.filter(title="Transparência").exists())
    def test_javascript_social_url_is_rejected(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); response=self.client.post(reverse("dashboard:site_about_professional_create"),{"first_name":"URL insegura","instagram":"javascript:alert(1)","order":1,"active":"on"}); self.assertEqual(response.status_code,200); self.assertFalse(Professional.objects.filter(first_name="URL insegura").exists())
    def test_toggle_is_post_only(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); item=Professional.objects.create(first_name="Ativa") ; url=reverse("dashboard:site_about_toggle",args=("profissional",item.pk)); self.assertEqual(self.client.get(url).status_code,405); self.client.post(url); item.refresh_from_db(); self.assertFalse(item.active)
    def test_user_without_admin_permission_is_denied(self):
        self.client.force_login(self._user(GlobalRole.Role.CONSULTANT)); self.assertEqual(self.client.get(reverse("dashboard:site_about")).status_code,403); self.assertEqual(self.client.get(reverse("dashboard:site_about_professional_create")).status_code,403)
