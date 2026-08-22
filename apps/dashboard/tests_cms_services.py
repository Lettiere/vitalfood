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
from .models import Activity, HomeSection, Service, ServicesPageSettings


class ServicesPublicCMS23RTests(TestCase):
    def setUp(self):
        Service.objects.update(active=False,featured=False)
        self.settings=ServicesPageSettings.load(); self.settings.active=True; self.settings.eyebrow="EYEBROW SERVIÇOS BANCO"; self.settings.title="Título de serviços no banco"; self.settings.description="Descrição administrável de serviços"; self.settings.cta_eyebrow="CTA SERVIÇOS BANCO"; self.settings.cta_title="CTA administrável"; self.settings.cta_description="Descrição administrável do CTA"; self.settings.cta_button_text="Solicitar pelo banco"; self.settings.cta_button_url="https://example.com/proposta"; self.settings.cta_button_new_tab=True; self.settings.save()

    def test_public_page_uses_settings_cta_and_safe_new_tab(self):
        response=self.client.get(reverse("website:services")); self.assertEqual(response.status_code,200)
        for text in (self.settings.eyebrow,self.settings.title,self.settings.description,self.settings.cta_eyebrow,self.settings.cta_title,self.settings.cta_description,self.settings.cta_button_text): self.assertContains(response,text)
        self.assertContains(response,'href="https://example.com/proposta" class="btn btn-primary" target="_blank" rel="noopener noreferrer"',html=False)

    def test_only_active_services_appear_in_order(self):
        second=Service.objects.create(name="Segundo serviço",slug="segundo",summary="Segundo resumo",order=20,active=True)
        first=Service.objects.create(name="Primeiro serviço",slug="primeiro",summary="Primeiro resumo",icon="◆",order=10,active=True)
        hidden=Service.objects.create(name="Serviço inativo",slug="inativo",order=1,active=False)
        response=self.client.get(reverse("website:services")); self.assertEqual(list(response.context["services"]),[first,second]); self.assertContains(response,first.icon); self.assertNotContains(response,hidden.name)

    def test_old_editorial_text_is_not_literal_in_template(self):
        template=(Path(__file__).parents[1]/"website"/"templates"/"website"/"services.html").read_text(encoding="utf-8")
        for text in ("SERVIÇOS","Soluções para cada etapa","PROJETO PERSONALIZADO","Não encontrou o que precisa?","Solicitar proposta personalizada",'href="/#lead"'): self.assertNotIn(text,template)

    def test_home_still_respects_featured_order_active_and_image_alt(self):
        HomeSection.objects.filter(kind=HomeSection.Kind.SERVICES).update(active=True)
        later=Service.objects.create(name="Destaque posterior",slug="posterior",featured=True,home_order=2,active=True)
        first=Service.objects.create(name="Destaque inicial",slug="inicial",featured=True,home_order=1,active=True,image="services/home.webp",image_alt="Alt preservado na Home")
        Service.objects.create(name="Destaque oculto",slug="oculto",featured=True,home_order=0,active=False)
        response=self.client.get(reverse("website:home")); services=list(response.context["services"]); self.assertEqual(services[:2],[first,later]); self.assertContains(response,first.image_alt); self.assertNotContains(response,"Destaque oculto")


class ServicesDashboardCMS23RTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass(); cls.media=TemporaryDirectory(); cls.media_override=override_settings(MEDIA_ROOT=Path(cls.media.name)); cls.media_override.enable()
    @classmethod
    def tearDownClass(cls):
        cls.media_override.disable(); cls.media.cleanup(); super().tearDownClass()
    def setUp(self):
        self.admin=get_user_model().objects.create_user("services-admin",password="senha-segura-123"); GlobalRole.objects.create(user=self.admin,role=GlobalRole.Role.ADMIN); self.client.force_login(self.admin)
    def _service_data(self,**changes):
        data={"name":"Serviço contextual","slug":"","summary":"Resumo","description":"Descrição completa","category":"Consultoria","icon":"◇","image_alt":"Descrição acessível","order":4,"active":"on","featured":"on","home_order":2,"seo_title":"SEO preservado","seo_description":"Descrição SEO preservada"}; data.update(changes); return data

    def test_admin_page_and_settings_update_reflect_publicly_with_activity(self):
        url=reverse("dashboard:site_services"); response=self.client.get(url); self.assertEqual(response.status_code,200)
        for text in ("Configuração da página e CTA final","Serviços cadastrados","Novo serviço","Visualizar página"): self.assertContains(response,text)
        settings=ServicesPageSettings.load(); data=model_to_dict(settings); data["title"]="Serviços alterados no Dashboard"; before=Activity.objects.count(); response=self.client.post(url,data); self.assertRedirects(response,url); self.assertEqual(Activity.objects.count(),before+1); self.assertContains(self.client.get(reverse("website:services")),data["title"])

    def test_unsafe_cta_url_is_rejected(self):
        settings=ServicesPageSettings.load(); data=model_to_dict(settings); data["cta_button_url"]="javascript:alert(1)"; response=self.client.post(reverse("dashboard:site_services"),data); self.assertEqual(response.status_code,200); self.assertFormError(response.context["form"],"cta_button_url","Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")

    def test_create_and_edit_preserve_home_and_seo_fields(self):
        response=self.client.post(reverse("dashboard:site_service_create"),self._service_data()); self.assertRedirects(response,reverse("dashboard:site_services")); service=Service.objects.get(name="Serviço contextual"); self.assertEqual(service.slug,"servico-contextual"); self.assertTrue(service.featured); self.assertEqual(service.home_order,2); self.assertEqual(service.order,4); self.assertEqual(service.seo_title,"SEO preservado")
        data=self._service_data(name="Serviço editado",slug=service.slug,home_order=7,order=8); response=self.client.post(reverse("dashboard:site_service_edit",args=[service.pk]),data); self.assertRedirects(response,reverse("dashboard:site_services")); service.refresh_from_db(); self.assertEqual(service.name,"Serviço editado"); self.assertTrue(service.featured); self.assertEqual(service.home_order,7); self.assertEqual(service.order,8); self.assertEqual(service.seo_description,"Descrição SEO preservada")

    def test_toggle_is_post_only_and_records_activity(self):
        service=Service.objects.create(name="Alternável",slug="alternavel",active=True); url=reverse("dashboard:site_service_toggle",args=[service.pk]); before=Activity.objects.count(); self.assertEqual(self.client.get(url).status_code,405); service.refresh_from_db(); self.assertTrue(service.active); self.assertRedirects(self.client.post(url),reverse("dashboard:site_services")); service.refresh_from_db(); self.assertFalse(service.active); self.assertEqual(Activity.objects.count(),before+1)

    def test_image_preview_has_name_dimensions_and_recommendation(self):
        stream=BytesIO(); Image.new("RGB",(600,400),"blue").save(stream,"PNG"); upload=SimpleUploadedFile("servico-preview.png",stream.getvalue(),content_type="image/png"); service=Service.objects.create(name="Com imagem",slug="com-imagem",image=upload,image_alt="Imagem do serviço")
        response=self.client.get(reverse("dashboard:site_service_edit",args=[service.pk])); self.assertContains(response,"servico-preview.png"); self.assertContains(response,"600 × 400 px"); self.assertContains(response,"Até 2 MB")

    def test_user_without_permission_receives_403(self):
        self.client.logout(); user=get_user_model().objects.create_user("services-consultant"); GlobalRole.objects.create(user=user,role=GlobalRole.Role.CONSULTANT); self.client.force_login(user)
        for url in (reverse("dashboard:site_services"),reverse("dashboard:site_service_create")): self.assertEqual(self.client.get(url).status_code,403)

    def test_regression_public_routes(self):
        for url in (reverse("website:home"),reverse("website:about"),reverse("website:process"),reverse("website:contact"),reverse("articles:list")): self.assertEqual(self.client.get(url).status_code,200)
