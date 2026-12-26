from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField("nome", max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    description = models.CharField(max_length=240, blank=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "categoria"; verbose_name_plural = "categorias"

    def get_absolute_url(self):
        return reverse("articles:category", kwargs={"category_slug": self.slug})

    def __str__(self):
        return self.name


class ArticleQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status="PUBLISHED", published_at__lte=timezone.now())


class Article(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Rascunho"
        PUBLISHED = "PUBLISHED", "Publicado"
        ARCHIVED = "ARCHIVED", "Arquivado"

    title = models.CharField("título", max_length=200)
    slug = models.SlugField("slug", max_length=220, unique=True, blank=True)
    summary = models.TextField("resumo", max_length=500)
    content = models.TextField("conteúdo")
    cover_image = models.ImageField("imagem principal", upload_to="articles/%Y/%m/", blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="articles")
    public_author_name = models.CharField("nome público do autor", max_length=140, blank=True, help_text="Pseudônimo exibido ao público; não altera o usuário responsável pelo artigo.")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="articles")
    status = models.CharField("situação", max_length=16, choices=Status.choices, default=Status.DRAFT)
    featured = models.BooleanField("destaque", default=False)
    published_at = models.DateTimeField("data de publicação", null=True, blank=True)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)
    canonical_url = models.URLField(blank=True)
    og_image = models.ImageField(upload_to="articles/og/%Y/%m/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        ordering = ("-published_at", "-created_at")
        verbose_name = "artigo"; verbose_name_plural = "artigos"
        indexes = [models.Index(fields=("status", "published_at"), name="article_publish_idx")]

    @property
    def displayed_author(self):
        return self.public_author_name.strip() or self.author.get_full_name().strip() or "Equipe VitalFood"

    def get_absolute_url(self):
        return reverse("articles:detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title
