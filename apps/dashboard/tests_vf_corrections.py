from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.access_control.models import GlobalRole
from apps.articles.models import Article, Category
from .models import FooterSettings, HomeSection, SiteSettings, Testimonial


class VitalFoodPublicCorrectionsTests(TestCase):
    def test_rating_renders_stars_without_changing_numeric_value(self):
        HomeSection.objects.filter(kind=HomeSection.Kind.TESTIMONIALS).update(active=True)
        item = Testimonial.objects.create(name="Cliente VF", text="Depoimento VF", rating=3)
        response = self.client.get(reverse("website:home"))
        self.assertContains(response, "★★★☆☆")
        self.assertContains(response, 'aria-label="Nota 3 de 5"')
        self.assertNotContains(response, ">3/5<")
        item.refresh_from_db()
        self.assertEqual(item.rating, 3)

    def test_email_cta_uses_existing_institutional_email_only_if_configured(self):
        cta = HomeSection.objects.get(kind=HomeSection.Kind.CTA)
        cta.active = True
        cta.button_text = "Agendar conversa"
        cta.button_url = "https://wa.me/5514999999999"
        cta.secondary_button_text = "Conhecer serviços"
        cta.secondary_button_url = "/servicos/"
        cta.save()
        site = SiteSettings.load()
        site.email = "contato@example.com"
        site.save()
        response = self.client.get(reverse("website:home"))
        self.assertContains(response, 'href="https://wa.me/5514999999999"')
        self.assertContains(response, "Conhecer serviços")
        self.assertContains(response, "Entrar em contato por e-mail")
        self.assertContains(response, 'href="mailto:contato@example.com"')
        site.email = ""
        site.save()
        response = self.client.get(reverse("website:home"))
        self.assertNotContains(response, "Entrar em contato por e-mail")
        self.assertNotContains(response, 'href="mailto:"')

    def test_social_icons_preserve_configured_links_and_visibility(self):
        footer = FooterSettings.load()
        footer.show_social = True
        footer.save()
        site = SiteSettings.load()
        for field in ("instagram", "facebook", "linkedin", "tiktok"):
            setattr(site, field, f"https://example.com/{field}")
        site.save()
        response = self.client.get(reverse("website:home"))
        self.assertContains(response, 'class="foot-social-link"', count=4)
        for field in ("instagram", "facebook", "linkedin", "tiktok"):
            self.assertContains(response, f'href="https://example.com/{field}"')
        footer.show_social = False
        footer.save()
        self.assertNotContains(self.client.get(reverse("website:home")), 'class="foot-social-link"')

    def test_public_pseudonym_does_not_expose_or_change_login(self):
        user = get_user_model().objects.create_user("vf-private-login", first_name="Nome", last_name="Original")
        category = Category.objects.create(name="VF Teste", slug="vf-teste")
        article = Article.objects.create(
            title="Artigo VF", slug="artigo-vf", summary="Resumo", content="Conteúdo",
            author=user, public_author_name="Equipe Editorial VF", category=category,
            status=Article.Status.PUBLISHED, published_at=timezone.now(), featured=True,
        )
        for url in (article.get_absolute_url(), category.get_absolute_url(), reverse("articles:list")):
            response = self.client.get(url)
            self.assertContains(response, "Equipe Editorial VF")
            self.assertNotContains(response, "vf-private-login")
        article.refresh_from_db()
        self.assertEqual(article.author_id, user.pk)
        article.public_author_name = ""
        article.save()
        self.assertContains(self.client.get(article.get_absolute_url()), "Nome Original")
        user.first_name = user.last_name = ""
        user.save()
        self.assertContains(self.client.get(article.get_absolute_url()), "Equipe VitalFood")

    def test_only_authorized_admin_can_set_pseudonym(self):
        user = get_user_model().objects.create_user("vf-admin")
        GlobalRole.objects.create(user=user, role=GlobalRole.Role.ADMIN)
        self.client.force_login(user)
        category = Category.objects.create(name="VF Administração", slug="vf-admin")
        response = self.client.post(reverse("dashboard:site_article_create"), {
            "title": "Artigo administrativo VF", "summary": "Resumo", "content": "Conteúdo",
            "author": user.pk, "public_author_name": "Nome editorial VF",
            "category": category.pk, "status": Article.Status.DRAFT,
        })
        self.assertRedirects(response, reverse("dashboard:site_articles"))
        article = Article.objects.get(title="Artigo administrativo VF")
        self.assertEqual(article.public_author_name, "Nome editorial VF")
        self.assertEqual(article.author_id, user.pk)
        consultant = get_user_model().objects.create_user("vf-consultant")
        GlobalRole.objects.create(user=consultant, role=GlobalRole.Role.CONSULTANT)
        self.client.force_login(consultant)
        self.assertEqual(self.client.get(reverse("dashboard:site_article_edit", args=[article.pk])).status_code, 403)
