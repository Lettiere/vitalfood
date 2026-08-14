from django.urls import path
from . import views
app_name="dashboard"
urlpatterns=[
 path("", views.index, name="index"), path("marketing/<str:page>/", views.marketing, name="marketing"), path("configuracoes/", views.settings_view, name="settings"),
 path("site/", views.site_home, name="site_home"), path("site/home/", views.site_home, name="site_home_alias"),
 path("leads/<int:pk>/converter/", views.lead_convert, name="lead_convert"),
 path("cms/<str:module>/<int:pk>/alternar/", views.cms_toggle, name="cms_toggle"),
 path("<str:module>/", views.module, name="module"), path("<str:module>/novo/", views.module, {"action":"create"}, name="module_create"),
 path("<str:module>/<int:pk>/", views.module, {"action":"detail"}, name="module_detail"), path("<str:module>/<int:pk>/editar/", views.module, {"action":"edit"}, name="module_edit"),
 path("<str:module>/<int:pk>/excluir/", views.module, {"action":"delete"}, name="module_delete"),
]
