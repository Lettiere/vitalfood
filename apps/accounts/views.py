from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.website.seo import noindex_seo


class VitalFoodLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["seo"] = noindex_seo(self.request, title="Entrar — Vital Food", description="Área de acesso ao sistema Vital Food.")
        return context

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        response["Cache-Control"] = "no-store, private"
        return response


@never_cache
@require_POST
def logout_view(request):
    logout(request)
    response = redirect("website:home")
    response["Cache-Control"] = "no-store, private"
    return response
