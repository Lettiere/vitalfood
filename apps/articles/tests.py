from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from PIL import Image
from .models import Article, Category

class ArticleCategoryTests(TestCase):
    def test_category_route_only_lists_published(self):
        user = get_user_model().objects.create_user("writer")
        category = Category.objects.create(name="Normas", slug="normas")
        Article.objects.create(title="Visível", slug="visivel", summary="Resumo", content="Texto", author=user, category=category, status=Article.Status.PUBLISHED, published_at=timezone.now())
        Article.objects.create(title="Oculto", slug="oculto", summary="Resumo", content="Texto", author=user, category=category)
        response = self.client.get(reverse("articles:category", kwargs={"category_slug": category.slug}))
        self.assertContains(response, "Visível")
        self.assertNotContains(response, "Oculto")

    def test_cover_uses_article_title_as_accessible_fallback(self):
        user = get_user_model().objects.create_user("accessible-writer")
        category = Category.objects.create(name="Acessibilidade", slug="acessibilidade")
        stream = BytesIO()
        Image.new("RGB", (1200, 675), "green").save(stream, "PNG")
        cover = SimpleUploadedFile("capa.png", stream.getvalue(), content_type="image/png")
        article = Article.objects.create(
            title="Acessibilidade da capa",
            slug="acessibilidade-da-capa",
            summary="Resumo",
            content="Texto",
            cover_image=cover,
            author=user,
            category=category,
            status=Article.Status.PUBLISHED,
            published_at=timezone.now(),
        )

        response = self.client.get(article.get_absolute_url())

        self.assertContains(response, 'alt="Capa do artigo Acessibilidade da capa"')
