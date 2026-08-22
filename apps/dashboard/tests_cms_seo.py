from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.forms.models import model_to_dict
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.access_control.models import GlobalRole
from apps.articles.models import Article, Category
from .models import AboutPageSettings, Activity, ContactPageSettings, PageSEO


PAGE_ROUTES={PageSEO.Page.HOME:"website:home",PageSEO.Page.ABOUT:"website:about",PageSEO.Page.SERVICES:"website:services",PageSEO.Page.PROCESS:"website:process",PageSEO.Page.CONTACT:"website:contact",PageSEO.Page.ARTICLES:"articles:list"}
PAGE_SLUGS={PageSEO.Page.HOME:"home",PageSEO.Page.ABOUT:"quem-somos",PageSEO.Page.SERVICES:"servicos",PageSEO.Page.PROCESS:"como-funciona",PageSEO.Page.CONTACT:"contato",PageSEO.Page.ARTICLES:"artigos"}


class InstitutionalSEOPublicTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass(); cls.media=TemporaryDirectory(); cls.media_override=override_settings(MEDIA_ROOT=Path(cls.media.name)); cls.media_override.enable()
    @classmethod
    def tearDownClass(cls):
        cls.media_override.disable(); cls.media.cleanup(); super().tearDownClass()

    def test_six_pages_use_their_page_seo_for_all_head_fields(self):
        for page,route in PAGE_ROUTES.items():
            with self.subTest(page=page):
                record=PageSEO.objects.get(page=page); record.meta_title=f"Meta {page}"; record.meta_description=f"Descrição {page}"; record.canonical_url=f"https://example.com/{page.lower()}/"; record.og_title=f"OG {page}"; record.og_description=f"Descrição OG {page}"; record.robots_index=True; record.robots_follow=False; record.save()
                response=self.client.get(reverse(route)); self.assertEqual(response.status_code,200); html=response.content.decode()
                self.assertIn(f"<title>{record.meta_title}</title>",html); self.assertIn(record.meta_description,html); self.assertIn(record.canonical_url,html); self.assertIn(record.og_title,html); self.assertIn(record.og_description,html); self.assertIn("index,nofollow",html)
                self.assertEqual(html.count("<title>"),1); self.assertEqual(html.count('name="description"'),1); self.assertEqual(html.count('rel="canonical"'),1); self.assertEqual(html.count('property="og:title"'),1)

    def test_empty_page_seo_uses_editorial_fallback(self):
        record=PageSEO.objects.get(page=PageSEO.Page.ABOUT); record.meta_title=""; record.meta_description=""; record.og_title=""; record.og_description=""; record.canonical_url=""; record.save()
        settings=AboutPageSettings.load(); settings.about_title="Título editorial Quem somos"; settings.about_description="Descrição editorial Quem somos"; settings.save()
        response=self.client.get(reverse("website:about")); self.assertContains(response,f"<title>{settings.about_title}</title>",html=True); self.assertContains(response,settings.about_description)

    def test_default_canonical_is_absolute_and_drops_tracking_parameters(self):
        record=PageSEO.objects.get(page=PageSEO.Page.HOME); record.canonical_url=""; record.save()
        response=self.client.get("/?utm_source=google&utm_medium=cpc&utm_campaign=x&utm_content=y&utm_term=z&gclid=123"); canonical=response.context["seo"]["canonical"]
        self.assertTrue(canonical.startswith(("http://","https://"))); self.assertTrue(canonical.endswith("/")); self.assertNotIn("utm_",canonical); self.assertNotIn("gclid",canonical); self.assertContains(response,f'href="{canonical}"',html=False)

    def test_og_image_is_absolute_and_robots_cover_all_combinations(self):
        record=PageSEO.objects.get(page=PageSEO.Page.SERVICES); record.og_image=SimpleUploadedFile("seo-social.gif",b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")
        for index,follow,expected in ((True,True,"index,follow"),(True,False,"index,nofollow"),(False,True,"noindex,follow"),(False,False,"noindex,nofollow")):
            record.robots_index=index; record.robots_follow=follow; record.save(); response=self.client.get(reverse("website:services")); self.assertEqual(response.context["seo"]["robots"],expected)
        image_url=response.context["seo"]["image_url"]; self.assertTrue(image_url.startswith(("http://","https://"))); self.assertContains(response,image_url)

    def test_inactive_page_is_forced_to_noindex(self):
        settings=ContactPageSettings.load(); settings.active=False; settings.save(); record=PageSEO.objects.get(page=PageSEO.Page.CONTACT); record.robots_index=True; record.robots_follow=True; record.save(); response=self.client.get(reverse("website:contact")); self.assertEqual(response.status_code,200); self.assertEqual(response.context["seo"]["robots"],"noindex,follow")

    def test_article_detail_keeps_individual_seo_and_draft_protection(self):
        author=get_user_model().objects.create_user("seo-author"); category=Category.objects.create(name="SEO",slug="seo"); published=Article.objects.create(title="Título editorial",slug="seo-publicado",summary="Resumo editorial",content="Conteúdo",author=author,category=category,status=Article.Status.PUBLISHED,published_at=timezone.now(),seo_title="SEO individual do artigo",seo_description="Descrição individual do artigo"); draft=Article.objects.create(title="Rascunho SEO",slug="rascunho-seo",summary="Resumo",content="Conteúdo",author=author,category=category,status=Article.Status.DRAFT)
        response=self.client.get(published.get_absolute_url()); self.assertContains(response,"<title>SEO individual do artigo</title>",html=True); self.assertContains(response,published.seo_description); self.assertEqual(response.context["seo"]["type"],"article"); self.assertEqual(self.client.get(draft.get_absolute_url()).status_code,404)


class SitemapAndRobotsCMS28Tests(TestCase):
    def test_sitemap_has_active_pages_and_published_articles_only(self):
        author=get_user_model().objects.create_user("sitemap-author"); category=Category.objects.create(name="Mapa",slug="mapa"); published=Article.objects.create(title="Publicado mapa",slug="publicado-mapa",summary="Resumo",content="Conteúdo",author=author,category=category,status=Article.Status.PUBLISHED,published_at=timezone.now()); draft=Article.objects.create(title="Rascunho mapa",slug="rascunho-mapa",summary="Resumo",content="Conteúdo",author=author,category=category,status=Article.Status.DRAFT)
        response=self.client.get(reverse("website:sitemap")); self.assertEqual(response.status_code,200)
        for path in ("/","/quem-somos/","/servicos/","/como-funciona/","/contato/","/artigos/",published.get_absolute_url()): self.assertContains(response,path)
        self.assertNotContains(response,draft.get_absolute_url()); AboutPageSettings.objects.update(active=False); response=self.client.get(reverse("website:sitemap")); self.assertNotContains(response,"/quem-somos/")

    def test_robots_keeps_private_areas_blocked_and_absolute_sitemap(self):
        response=self.client.get(reverse("website:robots")); self.assertEqual(response.status_code,200); self.assertContains(response,"Allow: /"); self.assertContains(response,"Disallow: /admin/"); self.assertContains(response,"Disallow: /dashboard/"); self.assertContains(response,"/sitemap.xml")


class SEODashboardCMS28Tests(TestCase):
    def setUp(self):
        self.admin=get_user_model().objects.create_user("seo-admin",password="senha-segura-123"); GlobalRole.objects.create(user=self.admin,role=GlobalRole.Role.ADMIN); self.client.force_login(self.admin)

    def test_dashboard_lists_six_cards_and_each_edit_route_exists(self):
        response=self.client.get(reverse("dashboard:site_seo")); self.assertEqual(response.status_code,200)
        for page,label in PageSEO.Page.choices: self.assertContains(response,label); self.assertEqual(self.client.get(reverse("dashboard:site_seo_edit",args=[PAGE_SLUGS[page]])).status_code,200)

    def test_edit_reflects_publicly_and_records_activity(self):
        record=PageSEO.objects.get(page=PageSEO.Page.HOME); data=model_to_dict(record); data.pop("og_image",None); data.update(meta_title="Home SEO pelo Dashboard",meta_description="Descrição SEO pelo Dashboard",canonical_url="https://example.com/",og_title="OG Dashboard",og_description="OG descrição Dashboard",robots_index=True,robots_follow=True); before=Activity.objects.count(); response=self.client.post(reverse("dashboard:site_seo_edit",args=["home"]),data); self.assertRedirects(response,reverse("dashboard:site_seo")); self.assertEqual(Activity.objects.count(),before+1); public=self.client.get(reverse("website:home")); self.assertContains(public,"<title>Home SEO pelo Dashboard</title>",html=True); self.assertContains(public,"OG Dashboard")

    def test_dangerous_canonical_is_rejected_and_unauthorized_is_403(self):
        record=PageSEO.objects.get(page=PageSEO.Page.HOME); data=model_to_dict(record); data.pop("og_image",None); data["canonical_url"]="javascript:alert(1)"; response=self.client.post(reverse("dashboard:site_seo_edit",args=["home"]),data); self.assertEqual(response.status_code,200); self.assertTrue(response.context["form"].errors["canonical_url"])
        self.client.logout(); user=get_user_model().objects.create_user("seo-consultant"); GlobalRole.objects.create(user=user,role=GlobalRole.Role.CONSULTANT); self.client.force_login(user); self.assertEqual(self.client.get(reverse("dashboard:site_seo")).status_code,403); self.assertEqual(self.client.get(reverse("dashboard:site_seo_edit",args=["home"])).status_code,403)
