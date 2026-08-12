from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from apps.establishments.models import Establishment
from .decorators import protected_web_view
from .services import accessible_customers, scope_queryset

@require_GET
@never_cache
@protected_web_view
def establishment_list(request, customer_id):
    customer = get_object_or_404(accessible_customers(request.user), public_id=customer_id)
    establishments = scope_queryset(Establishment.objects.all(), request.user).filter(customer=customer)
    response = render(request, "access_control/establishment_list.html", {"customer": customer, "establishments": establishments})
    response["Cache-Control"] = "no-store, private"
    return response
