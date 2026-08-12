from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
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
