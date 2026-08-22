from django.urls import path
from . import views
app_name="dashboard"
urlpatterns=[
 path("", views.index, name="index"), path("marketing/<str:page>/", views.marketing, name="marketing"), path("configuracoes/", views.settings_view, name="settings"),
 path("site/", views.site_home, name="site_home"), path("site/home/", views.site_home, name="site_home_alias"),
 path("site/home/hero/",views.site_home_hero,name="site_home_hero"), path("site/home/blocos/<str:kind>/",views.site_home_section,name="site_home_section"), path("site/home/<str:kind>/<int:pk>/alternar/",views.site_home_toggle,name="site_home_toggle"),
 path("site/home/depoimentos/",views.site_home_testimonials,name="site_home_testimonials"), path("site/home/depoimentos/novo/",views.site_home_testimonial,name="site_home_testimonial_create"), path("site/home/depoimentos/<int:pk>/editar/",views.site_home_testimonial,name="site_home_testimonial_edit"),
 path("site/home/faq/",views.site_home_faqs,name="site_home_faqs"), path("site/home/faq/nova/",views.site_home_faq,name="site_home_faq_create"), path("site/home/faq/<int:pk>/editar/",views.site_home_faq,name="site_home_faq_edit"),
 path("site/header/", views.site_header, name="site_header"), path("site/footer/", views.site_footer, name="site_footer"),
 path("site/quem-somos/",views.site_about,name="site_about"),
 path("site/quem-somos/profissionais/novo/",views.site_about_professional,name="site_about_professional_create"), path("site/quem-somos/profissionais/<int:pk>/editar/",views.site_about_professional,name="site_about_professional_edit"),
 path("site/quem-somos/valores/novo/",views.site_about_value,name="site_about_value_create"), path("site/quem-somos/valores/<int:pk>/editar/",views.site_about_value,name="site_about_value_edit"),
 path("site/quem-somos/<str:kind>/<int:pk>/alternar/",views.site_about_toggle,name="site_about_toggle"),
 path("site/como-funciona/",views.site_process,name="site_process"),
 path("site/como-funciona/etapas/nova/",views.site_process_step,name="site_process_step_create"), path("site/como-funciona/etapas/<int:pk>/editar/",views.site_process_step,name="site_process_step_edit"),
 path("site/como-funciona/etapas/<int:pk>/alternar/",views.site_process_step_toggle,name="site_process_step_toggle"),
 path("site/contato/",views.site_contact,name="site_contact"),
 path("site/servicos/",views.site_services,name="site_services"), path("site/servicos/novo/",views.site_service_edit,name="site_service_create"), path("site/servicos/<int:pk>/editar/",views.site_service_edit,name="site_service_edit"), path("site/servicos/<int:pk>/alternar/",views.site_service_toggle,name="site_service_toggle"),
 path("site/seo/",views.site_seo,name="site_seo"), path("site/seo/<str:page>/",views.site_seo_edit,name="site_seo_edit"),
 path("site/navegacao/",views.site_navigation,name="site_navigation"), path("site/navegacao/novo/",views.site_navigation_edit,name="site_navigation_create"), path("site/navegacao/<int:pk>/editar/",views.site_navigation_edit,name="site_navigation_edit"), path("site/navegacao/<int:pk>/alternar/",views.site_navigation_toggle,name="site_navigation_toggle"),
 path("site/artigos/",views.site_articles,name="site_articles"), path("site/artigos/novo/",views.site_article_edit,name="site_article_create"), path("site/artigos/<int:pk>/editar/",views.site_article_edit,name="site_article_edit"),
 path("site/artigos/categorias/",views.site_article_categories,name="site_article_categories"), path("site/artigos/categorias/nova/",views.site_article_category_edit,name="site_article_category_create"), path("site/artigos/categorias/<int:pk>/editar/",views.site_article_category_edit,name="site_article_category_edit"),
 path("leads/<int:pk>/converter/", views.lead_convert, name="lead_convert"),
 path("cms/<str:module>/<int:pk>/alternar/", views.cms_toggle, name="cms_toggle"),
 path("<str:module>/", views.module, name="module"), path("<str:module>/novo/", views.module, {"action":"create"}, name="module_create"),
 path("<str:module>/<int:pk>/", views.module, {"action":"detail"}, name="module_detail"), path("<str:module>/<int:pk>/editar/", views.module, {"action":"edit"}, name="module_edit"),
 path("<str:module>/<int:pk>/excluir/", views.module, {"action":"delete"}, name="module_delete"),
]
