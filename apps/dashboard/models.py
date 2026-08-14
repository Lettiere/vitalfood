from django.conf import settings
from django.db import models


class Service(models.Model):
    name = models.CharField("título", max_length=140)
    slug = models.SlugField("slug", unique=True, blank=True)
    summary = models.CharField("resumo", max_length=240, blank=True)
    description = models.TextField("descrição", blank=True)
    category = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to="services/", blank=True)
    icon = models.CharField("ícone", max_length=40, blank=True)
    order = models.PositiveIntegerField("ordem", default=0)
    active = models.BooleanField("ativo", default=True)
    featured = models.BooleanField("exibir na Home", default=False)
    home_order = models.PositiveIntegerField("ordem na Home", default=0)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)
    class Meta: ordering = ("order", "name"); verbose_name = "serviço"; verbose_name_plural = "serviços"
    def __str__(self): return self.name


class ConsultantProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="consultant_profile")
    professional_name = models.CharField(max_length=140)
    phone = models.CharField(max_length=32, blank=True)
    specialty = models.CharField(max_length=140, blank=True)
    professional_registry = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.professional_name


class Consultancy(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Agendada"
        IN_PROGRESS = "IN_PROGRESS", "Em andamento"
        COMPLETED = "COMPLETED", "Concluída"
        CANCELED = "CANCELED", "Cancelada"
    customer = models.ForeignKey("customers.Customer", on_delete=models.PROTECT, related_name="consultancies")
    establishment = models.ForeignKey("establishments.Establishment", on_delete=models.PROTECT, related_name="consultancies")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="consultancies")
    consultant = models.ForeignKey(ConsultantProfile, null=True, blank=True, on_delete=models.SET_NULL, related_name="consultancies")
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.SCHEDULED)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ("date", "time")


class Activity(models.Model):
    kind = models.CharField(max_length=30)
    object_id = models.PositiveBigIntegerField()
    action = models.CharField(max_length=100)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    before = models.JSONField(default=dict, blank=True)
    after = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ("-created_at",)


class FAQ(models.Model):
    question = models.CharField("pergunta", max_length=240)
    answer = models.TextField("resposta")
    order = models.PositiveIntegerField("ordem", default=0)
    active = models.BooleanField("ativo", default=True)
    class Meta: ordering = ("order",); verbose_name = "pergunta frequente"; verbose_name_plural = "perguntas frequentes"


class Testimonial(models.Model):
    name = models.CharField(max_length=140)
    company = models.CharField(max_length=140, blank=True)
    role = models.CharField(max_length=100, blank=True)
    text = models.TextField()
    image = models.ImageField(upload_to="testimonials/", blank=True)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    class Meta: ordering = ("order",)


class SiteSettings(models.Model):
    company_name = models.CharField(max_length=140, default="Vital Food")
    phone = models.CharField(max_length=32, blank=True)
    whatsapp = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=240, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=2, blank=True)
    instagram = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    business_hours = models.CharField(max_length=160, blank=True)
    footer_text = models.CharField(max_length=240, blank=True)
    primary_cta = models.CharField(max_length=100, blank=True)
    meta_title = models.CharField(max_length=70, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    canonical = models.URLField(blank=True)
    og_title = models.CharField(max_length=70, blank=True)
    og_description = models.CharField(max_length=160, blank=True)
    og_image = models.ImageField(upload_to="seo/", blank=True)
    index_site = models.BooleanField(default=True)
    company_description = models.TextField("descrição da empresa", blank=True)
    copyright_text = models.CharField("texto de copyright", max_length=240, blank=True)
    @classmethod
    def load(cls): return cls.objects.first() or cls()


class Hero(models.Model):
    eyebrow = models.CharField("chamada pequena", max_length=100)
    title_line_one = models.CharField("título — linha 1", max_length=70)
    title_line_two = models.CharField("título — linha 2", max_length=70, blank=True)
    highlighted_text = models.CharField("trecho destacado", max_length=70, blank=True)
    description = models.CharField("texto descritivo", max_length=240)
    primary_button_text = models.CharField("texto do botão principal", max_length=60)
    primary_button_url = models.CharField("URL do botão principal", max_length=300)
    secondary_button_text = models.CharField("texto do botão secundário", max_length=60, blank=True)
    secondary_button_url = models.CharField("URL do botão secundário", max_length=300, blank=True)
    image = models.ImageField("imagem principal", upload_to="home/hero/", blank=True, help_text="Tamanho recomendado: 680 × 780 px. WebP, JPG ou PNG. Até 2 MB.")
    image_alt = models.CharField("texto alternativo da imagem", max_length=160, blank=True)
    active = models.BooleanField("ativo", default=True)
    order = models.PositiveIntegerField("ordem", default=10)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)
    class Meta: verbose_name = "Hero"; verbose_name_plural = "Hero"
    def __str__(self): return "Destaque principal"


class HeroItem(models.Model):
    hero = models.ForeignKey(Hero, on_delete=models.CASCADE, related_name="items")
    text = models.CharField("texto", max_length=120)
    order = models.PositiveIntegerField("ordem", default=0)
    active = models.BooleanField("ativo", default=True)
    class Meta: ordering = ("order", "id"); verbose_name = "item do Hero"; verbose_name_plural = "itens do Hero"
    def __str__(self): return self.text


class HomeSection(models.Model):
    class Kind(models.TextChoices):
        SERVICES="SERVICES", "Como podemos ajudar"
        PROCESS="PROCESS", "Como funciona"
        TESTIMONIALS="TESTIMONIALS", "Depoimentos"
        ARTICLES="ARTICLES", "Notícias e artigos"
        LEAD="LEAD", "Diagnóstico"
        FAQ="FAQ", "Perguntas frequentes"
        CTA="CTA", "CTA final"
    kind = models.CharField("bloco", max_length=20, choices=Kind.choices, unique=True)
    eyebrow = models.CharField("chamada pequena", max_length=100, blank=True)
    title = models.CharField("título", max_length=100)
    description = models.TextField("descrição", blank=True)
    button_text = models.CharField("texto do botão principal", max_length=60, blank=True)
    button_url = models.CharField("URL do botão principal", max_length=300, blank=True)
    secondary_button_text = models.CharField("texto do botão secundário", max_length=60, blank=True)
    secondary_button_url = models.CharField("URL do botão secundário", max_length=300, blank=True)
    quote = models.TextField("frase de destaque", blank=True)
    quote_author = models.CharField("autor da frase", max_length=140, blank=True)
    article_limit = models.PositiveSmallIntegerField("quantidade de artigos", default=3)
    success_message = models.CharField("mensagem de sucesso", max_length=240, blank=True, default="Sua solicitação foi enviada com sucesso.")
    image = models.ImageField("imagem", upload_to="home/sections/", blank=True, help_text="WebP, JPG ou PNG. Até 2 MB.")
    active = models.BooleanField("ativo", default=True)
    order = models.PositiveIntegerField("ordem", default=20)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)
    class Meta: ordering = ("order",); verbose_name = "bloco da página inicial"; verbose_name_plural = "blocos da página inicial"
    def __str__(self): return self.get_kind_display()


class ProcessStep(models.Model):
    title = models.CharField("título", max_length=100)
    description = models.TextField("descrição")
    order = models.PositiveIntegerField("ordem", default=0)
    active = models.BooleanField("ativo", default=True)
    class Meta: ordering = ("order", "id"); verbose_name = "etapa do processo"; verbose_name_plural = "etapas do processo"
    def __str__(self): return self.title


class NavigationItem(models.Model):
    class Location(models.TextChoices): HEADER="HEADER", "Cabeçalho"; FOOTER="FOOTER", "Rodapé"
    text = models.CharField("texto", max_length=60)
    url = models.CharField("URL", max_length=300)
    location = models.CharField("local", max_length=10, choices=Location.choices)
    order = models.PositiveIntegerField("ordem", default=0)
    active = models.BooleanField("ativo", default=True)
    new_tab = models.BooleanField("abrir em nova aba", default=False)
    class Meta: ordering = ("location", "order", "id"); verbose_name = "item de navegação"; verbose_name_plural = "itens de navegação"
    def __str__(self): return self.text
