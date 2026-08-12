from django.contrib import admin
from .models import Article, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "featured", "published_at")
    list_filter = ("status", "featured", "category")
    search_fields = ("title", "summary", "content")
    prepopulated_fields = {"slug": ("title",)}

