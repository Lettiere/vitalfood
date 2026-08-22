from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.articles.models import Article, Category
from apps.leads.models import Lead


class PublicSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        author = get_user_model().objects.create_user("author")
        category = Category.objects.create(name="Boas práticas", slug="boas-praticas")
        cls.published = Article.objects.create(title="Artigo publicado", slug="publicado", summary="Resumo público", content="Conteúdo", author=author, category=category, status=Article.Status.PUBLISHED, featured=True, published_at=timezone.now())
        cls.draft = Article.objects.create(title="Rascunho oculto", slug="rascunho", summary="Resumo", content="Conteúdo", author=author, category=category, status=Article.Status.DRAFT)

    def test_home_uses_correct_template(self):
        response = self.client.get(reverse("website:home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "website/home.html")
        self.assertTemplateUsed(response, "_layouts/base_site.html")

    def test_home_shows_published_featured_not_draft(self):
        response = self.client.get("/")
        self.assertContains(response, self.published.title)
        self.assertNotContains(response, self.draft.title)

    def test_published_detail_and_invalid_slug(self):
        self.assertEqual(self.client.get(self.published.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.get("/artigos/inexistente/").status_code, 404)
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)

    def test_article_list_hides_draft(self):
        response = self.client.get(reverse("articles:list"))
        self.assertContains(response, self.published.title)
        self.assertNotContains(response, self.draft.title)

    def test_valid_lead_persists(self):
        response = self.client.post("/", {"name": "Pessoa Teste", "phone": "(11) 99999-9999", "email": "pessoa@example.com", "company": "Restaurante", "service_interest": "Orientação", "message": "Preciso de orientação."})
        self.assertRedirects(response, "/")
        self.assertEqual(Lead.objects.count(), 1)

    def test_invalid_lead_does_not_persist(self):
        response = self.client.post("/", {"name": "X", "phone": "1", "email": "inválido", "company": ""})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Lead.objects.count(), 0)
        self.assertContains(response, "errorlist")
