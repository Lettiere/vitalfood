from django.conf import settings
from django.db import models


class GlobalRole(models.Model):
    class Role(models.TextChoices):
        MASTER = "MASTER", "Master"
        ADMIN = "ADMIN", "Administrador"
        CONSULTANT = "CONSULTANT", "Consultor"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="global_roles")
    role = models.CharField(max_length=16, choices=Role.choices)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "role"), name="unique_global_role_per_user")]


class CustomerMembershipQuerySet(models.QuerySet):
    def active(self):
        return self.filter(active=True, customer__status="ACTIVE")

    def for_user(self, user):
        return self.active().filter(user=user)


class CustomerMembership(models.Model):
    class Role(models.TextChoices):
        CONSULTANT = "CONSULTANT", "Consultor"
        CUSTOMER_ADMIN = "CUSTOMER_ADMIN", "Administrador do cliente"
        CUSTOMER_USER = "CUSTOMER_USER", "Usuário do cliente"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_memberships")
    customer = models.ForeignKey("customers.Customer", on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=24, choices=Role.choices)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CustomerMembershipQuerySet.as_manager()

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "customer", "role"), name="unique_customer_role_per_user")]
        indexes = [models.Index(fields=("user", "customer", "active"), name="membership_scope_idx")]
