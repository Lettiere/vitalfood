from django.core.exceptions import PermissionDenied
from django.http import Http404

from .models import CustomerMembership, GlobalRole


def has_global_role(user, role):
    return bool(user.is_authenticated and user.global_roles.filter(role=role, active=True).exists())


def is_master(user):
    return has_global_role(user, GlobalRole.Role.MASTER)


def accessible_customers(user):
    from apps.customers.models import Customer
    if not user.is_authenticated:
        return Customer.objects.none()
    if is_master(user):
        return Customer.objects.all()
    return Customer.objects.filter(memberships__user=user, memberships__active=True).distinct()


def can_access_customer(user, customer):
    return is_master(user) or CustomerMembership.objects.for_user(user).filter(customer=customer).exists()


def require_customer_access(user, customer, *, conceal=True):
    if not can_access_customer(user, customer):
        raise Http404 if conceal else PermissionDenied
    return customer


def scope_queryset(queryset, user, *, customer_field="customer"):
    if is_master(user):
        return queryset
    if not user.is_authenticated:
        return queryset.none()
    customer_ids = CustomerMembership.objects.for_user(user).values_list("customer_id", flat=True)
    return queryset.filter(**{f"{customer_field}_id__in": customer_ids})

