from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from apps.website.seo import absolute_url, default_seo, institutional_seo, json_ld
from .models import Article, Category


def _seo(request, title, description, canonical=None, article=None):
    seo = default_seo(request)
    seo.update({"title": title, "description": description, "canonical": canonical or absolute_url(request,request.path),"og_title":title,"og_description":description})
    if article:
        seo["type"] = "article"
        data = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": article.title,
            "description": article.summary,
            "datePublished": article.published_at.isoformat(),
            "dateModified": article.updated_at.isoformat(),
            "mainEntityOfPage": seo["canonical"],
            "author": {"@type": "Person", "name": article.author.get_full_name() or article.author.get_username()},
            "publisher": {"@type": "Organization", "name": seo["site_name"]},
        }
        social_image = article.og_image or article.cover_image
        if social_image:
            data["image"] = request.build_absolute_uri(social_image.url)
            seo["image_url"] = data["image"]
        seo["structured_data_json"] = json_ld(data)
    return seo


def article_list(request):
    from apps.dashboard.models import ArticlesPageSettings, PageSEO
    page_settings = ArticlesPageSettings.load()
    page = Paginator(Article.objects.published().select_related("category", "author"), 9).get_page(request.GET.get("page"))
    return render(request, "articles/list.html", {"page_obj": page, "articles_settings":page_settings, "seo":institutional_seo(request,page=PageSEO.Page.ARTICLES,editorial_title=page_settings.title,editorial_description=page_settings.description,active=page_settings.active)})


def article_category(request, category_slug):
    from apps.dashboard.models import ArticlesPageSettings
    category = get_object_or_404(Category, slug=category_slug)
    page = Paginator(Article.objects.published().filter(category=category).select_related("category", "author"), 9).get_page(request.GET.get("page"))
    page_settings=ArticlesPageSettings.load()
    return render(request, "articles/category.html", {"category": category, "page_obj": page, "articles_settings":page_settings, "seo": _seo(request, category.name, category.description or page_settings.description)})


def article_detail(request, slug):
    article = get_object_or_404(Article.objects.published().select_related("category", "author"), slug=slug)
    canonical = article.canonical_url or request.build_absolute_uri(article.get_absolute_url())
    seo = _seo(request, article.seo_title or article.title, article.seo_description or article.summary, canonical, article)
    return render(request, "articles/detail.html", {"article": article, "seo": seo})
