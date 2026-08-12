import uuid
from django.db import models

class EstablishmentQuerySet(models.QuerySet):
    def for_customer(self, customer):
        return self.filter(customer=customer)

class Establishment(models.Model):
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    customer = models.ForeignKey("customers.Customer", on_delete=models.CASCADE, related_name="establishments")
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = EstablishmentQuerySet.as_manager()
    class Meta:
        ordering = ("name",)
        constraints = [models.UniqueConstraint(fields=("customer", "slug"), name="unique_establishment_slug_per_customer")]
        indexes = [models.Index(fields=("customer", "active"), name="est_customer_active_idx")]
    def __str__(self):
        return f"{self.name} — {self.customer}"
