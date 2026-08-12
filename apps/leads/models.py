from django.db import models

class Lead(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW", "Novo"
        CONTACTED = "CONTACTED", "Contatado"
        CLOSED = "CLOSED", "Encerrado"
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=32)
    email = models.EmailField()
    establishment_type = models.CharField(max_length=80)
    message = models.TextField(blank=True, max_length=2000)
    source = models.CharField(max_length=80, default="home")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ("-created_at",)
    def __str__(self):
        return f"{self.name} ({self.email})"
