from datetime import timedelta
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.forms.models import model_to_dict
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from apps.access_control.models import GlobalRole
from apps.articles.models import Article, Category
from .forms import ArticleAdminForm
from .models import Activity, ArticlesPageSettings

class ArticlesPublicTests(TestCase):
    def setUp(self):
        self.author=get_user_model().objects.create_user("public-author",is_staff=True); self.category=Category.objects.create(name="Boas práticas",slug="boas-praticas")
    def _article(self,title,slug,status=Article.Status.PUBLISHED,published_at=None):
        return Article.objects.create(title=title,slug=slug,summary=f"Resumo {title}",content=f"Conteúdo {title}",author=self.author,category=self.category,status=status,published_at=published_at if published_at is not None else timezone.now())
    def test_listing_uses_page_settings_and_read_more(self):
        settings=ArticlesPageSettings.load(); settings.eyebrow="CONHECIMENTO DO BANCO"; settings.title="Biblioteca administrável"; settings.description="Descrição da biblioteca"; settings.read_more_text="Acessar conteúdo completo"; settings.save(); article=self._article("Publicado","publicado")
        response=self.client.get(reverse("articles:list")); self.assertEqual(response.status_code,200)
        for text in (settings.eyebrow,settings.title,settings.description,settings.read_more_text,article.title): self.assertContains(response,text)
    def test_only_published_articles_appear_in_preserved_order(self):
        older=self._article("Antigo","antigo",published_at=timezone.now()-timedelta(days=2)); newer=self._article("Novo","novo",published_at=timezone.now()-timedelta(days=1)); draft=self._article("Rascunho","rascunho",status=Article.Status.DRAFT)
        response=self.client.get(reverse("articles:list")); self.assertEqual(list(response.context["page_obj"].object_list),[newer,older]); self.assertNotContains(response,draft.title)
    def test_category_and_detail_publication_rules_and_seo_remain(self):
        published=self._article("SEO publicado","seo-publicado"); published.seo_title="Título SEO individual"; published.seo_description="Descrição SEO individual"; published.save(); draft=self._article("Oculto","oculto",status=Article.Status.DRAFT)
        self.assertContains(self.client.get(self.category.get_absolute_url()),published.title); detail=self.client.get(published.get_absolute_url()); self.assertEqual(detail.status_code,200); self.assertContains(detail,"Título SEO individual"); self.assertEqual(self.client.get(draft.get_absolute_url()).status_code,404)

class ArticlesDashboardTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass(); cls.media=TemporaryDirectory(); cls.override=override_settings(MEDIA_ROOT=Path(cls.media.name)); cls.override.enable()
    @classmethod
    def tearDownClass(cls): cls.override.disable(); cls.media.cleanup(); super().tearDownClass()
    def _user(self,name,role=None,**kwargs):
        user=get_user_model().objects.create_user(name,password="senha-segura-123",**kwargs)
        if role: GlobalRole.objects.create(user=user,role=role)
        return user
    def setUp(self):
        self.admin=self._user("article-admin",GlobalRole.Role.ADMIN); self.client.force_login(self.admin); self.category=Category.objects.create(name="Categoria",slug="categoria")
    def test_admin_route_and_configuration_update_activity_public(self):
        url=reverse("dashboard:site_articles"); self.assertEqual(self.client.get(url).status_code,200); before=Activity.objects.count(); settings=ArticlesPageSettings.load(); data=model_to_dict(settings); data["title"]="Artigos atualizados no Dashboard"; response=self.client.post(url,data); self.assertRedirects(response,url); self.assertEqual(Activity.objects.count(),before+1); self.assertContains(self.client.get(reverse("articles:list")),data["title"])
    def test_create_article_auto_slug_and_friendly_labels(self):
        response=self.client.get(reverse("dashboard:site_article_create")); form=response.context["form"]; self.assertEqual(form.fields["slug"].label,"Endereço amigável (URL)"); self.assertEqual(form.fields["content"].label,"Conteúdo do artigo"); self.assertIn("listagens e compartilhamentos",form.fields["summary"].help_text)
        response=self.client.post(reverse("dashboard:site_article_create"),{"title":"Meu Primeiro Artigo","slug":"","summary":"Resumo obrigatório","content":"Conteúdo seguro","author":self.admin.pk,"category":self.category.pk,"status":Article.Status.DRAFT}); self.assertRedirects(response,reverse("dashboard:site_articles")); article=Article.objects.get(title="Meu Primeiro Artigo"); self.assertEqual(article.slug,"meu-primeiro-artigo"); self.assertEqual(article.status,Article.Status.DRAFT)
    def test_edit_article_preserves_publication_and_slug(self):
        article=Article.objects.create(title="Original",slug="slug-existente",summary="Resumo",content="Texto",author=self.admin,category=self.category,status=Article.Status.DRAFT)
        status_before=article.status; self.client.get(reverse("dashboard:site_article_edit",args=(article.pk,))); article.refresh_from_db(); self.assertEqual(article.status,status_before)
        response=self.client.post(reverse("dashboard:site_article_edit",args=(article.pk,)),{"title":"Editado","slug":"slug-existente","summary":"Novo resumo","content":"Novo texto","author":self.admin.pk,"category":self.category.pk,"status":Article.Status.PUBLISHED}); self.assertRedirects(response,reverse("dashboard:site_articles")); article.refresh_from_db(); self.assertEqual(article.slug,"slug-existente"); self.assertEqual(article.status,Article.Status.PUBLISHED); self.assertIsNotNone(article.published_at)
    def test_category_create_auto_slug_and_edit(self):
        response=self.client.post(reverse("dashboard:site_article_category_create"),{"name":"Segurança Alimentar","slug":"","description":"Descrição"}); self.assertRedirects(response,reverse("dashboard:site_article_categories")); category=Category.objects.get(name="Segurança Alimentar"); self.assertEqual(category.slug,"seguranca-alimentar")
        response=self.client.post(reverse("dashboard:site_article_category_edit",args=(category.pk,)),{"name":"Qualidade Alimentar","slug":category.slug,"description":"Atualizada"}); self.assertRedirects(response,reverse("dashboard:site_article_categories")); category.refresh_from_db(); self.assertEqual(category.name,"Qualidade Alimentar")
    def test_author_queryset_is_limited_to_authorized_users(self):
        superuser=self._user("super-author",is_superuser=True); staff=self._user("staff-author",is_staff=True); master=self._user("master-author",GlobalRole.Role.MASTER); consultant=self._user("consultant-author",GlobalRole.Role.CONSULTANT); ordinary=self._user("ordinary-author")
        ids=set(ArticleAdminForm().fields["author"].queryset.values_list("pk",flat=True)); self.assertTrue({self.admin.pk,superuser.pk,staff.pk,master.pk}.issubset(ids)); self.assertFalse({consultant.pk,ordinary.pk}&ids)
    def test_cover_preview_shows_file_name_and_dimensions(self):
        stream=BytesIO(); Image.new("RGB",(1200,675),"green").save(stream,"PNG"); upload=SimpleUploadedFile("capa-teste.png",stream.getvalue(),content_type="image/png"); article=Article.objects.create(title="Com capa",slug="com-capa",summary="Resumo",content="Texto",cover_image=upload,author=self.admin,category=self.category)
        response=self.client.get(reverse("dashboard:site_article_edit",args=(article.pk,))); self.assertContains(response,"capa-teste.png"); self.assertContains(response,"1200 × 675 px")
    def test_user_without_permission_is_denied(self):
        self.client.logout(); self.client.force_login(self._user("article-consultant",GlobalRole.Role.CONSULTANT)); self.assertEqual(self.client.get(reverse("dashboard:site_articles")).status_code,403); self.assertEqual(self.client.get(reverse("dashboard:site_article_create")).status_code,403)
