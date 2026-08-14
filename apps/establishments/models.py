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
    kind = models.CharField(max_length=100, blank=True)
    document = models.CharField(max_length=32, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    zip_code = models.CharField(max_length=12, blank=True)
    address = models.CharField(max_length=240, blank=True)
    number = models.CharField(max_length=20, blank=True)
    complement = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=2, blank=True)
    local_contact = models.CharField(max_length=140, blank=True)
    notes = models.TextField(blank=True)
    objects = EstablishmentQuerySet.as_manager()
    class Meta:
        ordering = ("name",)
        constraints = [models.UniqueConstraint(fields=("customer", "slug"), name="unique_establishment_slug_per_customer")]
        indexes = [models.Index(fields=("customer", "active"), name="est_customer_active_idx")]
    def __str__(self):
        return f"{self.name} — {self.customer}"
