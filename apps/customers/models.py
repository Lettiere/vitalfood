import uuid
from django.db import models

class Customer(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Ativo"
        INACTIVE = "INACTIVE", "Inativo"
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField("nome", max_length=160)
    legal_name = models.CharField("nome empresarial", max_length=200, blank=True)
    document = models.CharField("documento empresarial", max_length=32, blank=True)
    slug = models.SlugField(max_length=180, unique=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ("name",)
        constraints = [models.UniqueConstraint(fields=("document",), condition=~models.Q(document=""), name="unique_nonempty_customer_document")]
    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE
    def __str__(self):
        return self.name
