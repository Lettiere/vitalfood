from io import BytesIO
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from apps.access_control.models import GlobalRole
from apps.articles.models import Article, Category
from apps.leads.models import Lead
from .forms import HeroForm
from .models import FAQ, Hero, HeroItem, HomeSection, ProcessStep, Service

class CMSPublicTests(TestCase):
    def test_home_uses_database_content_and_order(self):
        hero=Hero.objects.get(); hero.title_line_one="Título administrável"; hero.order=99; hero.save()
        response=self.client.get(reverse("website:home"))
        self.assertContains(response,"Título administrável")
        self.assertNotContains(response,"Cozinhas seguras.")
        self.assertEqual(response.context["home_blocks"][-1],hero)
    def test_disabled_block_and_item_are_hidden(self):
        section=HomeSection.objects.get(kind=HomeSection.Kind.CTA); section.active=False; section.save()
        item=HeroItem.objects.first(); text=item.text; item.active=False; item.save()
        response=self.client.get(reverse("website:home"))
        self.assertNotContains(response,section.title); self.assertNotContains(response,text)
    def test_services_steps_and_faq_are_dynamic(self):
        Service.objects.create(name="Serviço CMS",slug="servico-cms",summary="Resumo único",featured=True,home_order=99)
        ProcessStep.objects.create(title="Etapa CMS",description="Descrição da etapa",order=99)
        FAQ.objects.create(question="Pergunta CMS?",answer="Resposta CMS",order=99)
        response=self.client.get(reverse("website:home"))
        for text in ("Serviço CMS","Etapa CMS","Pergunta CMS?"): self.assertContains(response,text)
    def test_public_articles_only_show_published(self):
        user=get_user_model().objects.create_user("autor")
        category=Category.objects.create(name="Categoria",slug="categoria")
        published=Article.objects.create(title="Artigo público",slug="artigo-publico",summary="Resumo",content="Conteúdo",author=user,category=category,status=Article.Status.PUBLISHED,published_at=timezone.now())
        Article.objects.create(title="Rascunho secreto",slug="rascunho-secreto",summary="Resumo",content="Conteúdo",author=user,category=category,status=Article.Status.DRAFT)
        listing=self.client.get(reverse("articles:list")); self.assertContains(listing,published.title); self.assertNotContains(listing,"Rascunho secreto")
        self.assertEqual(self.client.get(published.get_absolute_url()).status_code,200)
        self.assertEqual(self.client.get(reverse("articles:detail",args=["rascunho-secreto"])).status_code,404)
    def test_lead_form_still_creates_lead(self):
        response=self.client.post(reverse("website:home"),{"name":"Ana","phone":"11999999999","email":"ana@exemplo.com","company":"Restaurante","service_interest":"Diagnóstico","message":"Preciso de ajuda"})
        self.assertEqual(response.status_code,302); self.assertTrue(Lead.objects.filter(email="ana@exemplo.com").exists())

class CMSPermissionAndFormTests(TestCase):
    def setUp(self): self.User=get_user_model()
    def _role_user(self,role):
        user=self.User.objects.create_user(role.lower(),password="senha-segura-123")
        GlobalRole.objects.create(user=user,role=role)
        return user
    def test_master_and_admin_can_access_cms(self):
        for role in (GlobalRole.Role.MASTER,GlobalRole.Role.ADMIN):
            self.client.force_login(self._role_user(role)); self.assertEqual(self.client.get(reverse("dashboard:site_home")).status_code,200); self.client.logout()
    def test_consultant_cannot_access_cms(self):
        self.client.force_login(self._role_user(GlobalRole.Role.CONSULTANT))
        self.assertEqual(self.client.get(reverse("dashboard:site_home")).status_code,403)
    def test_forms_have_portuguese_labels(self):
        form=HeroForm(); self.assertEqual(form.fields["eyebrow"].label,"Chamada pequena"); self.assertIn("Tamanho recomendado",form.fields["image"].help_text)
    def test_hero_rejects_small_image_in_portuguese(self):
        stream=BytesIO(); Image.new("RGB",(400,300)).save(stream,"PNG")
        upload=SimpleUploadedFile("pequena.png",stream.getvalue(),content_type="image/png")
        hero=Hero.objects.get(); data={field.name:getattr(hero,field.name) for field in hero._meta.fields if field.name not in ("id","image","updated_at")}
        form=HeroForm(data=data,files={"image":upload},instance=hero)
        self.assertFalse(form.is_valid()); self.assertIn("400 × 300",form.errors["image"][0])
    def test_toggle_is_post_only(self):
        user=self._role_user(GlobalRole.Role.ADMIN); self.client.force_login(user); hero=Hero.objects.get(); url=reverse("dashboard:cms_toggle",args=["hero",hero.pk])
        self.assertEqual(self.client.get(url).status_code,405); self.client.post(url); hero.refresh_from_db(); self.assertFalse(hero.active)
