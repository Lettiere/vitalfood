from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    changefreq="weekly"
    priority=0.8
    def items(self):
        from apps.dashboard.models import AboutPageSettings, ArticlesPageSettings, ContactPageSettings, PageSEO, ProcessPageSettings, ServicesPageSettings
        enabled={item.page:item.robots_index for item in PageSEO.objects.all()}
        candidates=[("website:home",PageSEO.Page.HOME,True),("website:about",PageSEO.Page.ABOUT,AboutPageSettings.load().active),("website:services",PageSEO.Page.SERVICES,ServicesPageSettings.load().active),("website:process",PageSEO.Page.PROCESS,ProcessPageSettings.load().active),("website:contact",PageSEO.Page.CONTACT,ContactPageSettings.load().active),("articles:list",PageSEO.Page.ARTICLES,ArticlesPageSettings.load().active)]
        return [route for route,page,active in candidates if active and enabled.get(page,True)]
    def location(self,item): return reverse(item)
    def priority(self,item): return 1.0 if item=="website:home" else 0.8


class ArticleSitemap(Sitemap):
    changefreq="monthly"; priority=0.7
    def items(self):
        from apps.articles.models import Article
        from apps.dashboard.models import ArticlesPageSettings, PageSEO
        page=PageSEO.objects.filter(page=PageSEO.Page.ARTICLES).first()
        if not ArticlesPageSettings.load().active or (page and not page.robots_index): return Article.objects.none()
        return Article.objects.published().order_by("-updated_at")
    def lastmod(self,item): return item.updated_at
