from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class SingletonModel(models.Model):
    """Base para configurações que devem possuir apenas um registro."""
    class Meta: abstract = True
    def save(self, *args, **kwargs):
        self.pk = 1
        if self._state.adding and type(self).objects.filter(pk=1).exists():
            raise ValidationError("Já existe uma configuração para esta área.")
        return super().save(*args, **kwargs)
    @classmethod
    def load(cls):
        instance, _ = cls.objects.get_or_create(pk=1)
        return instance


class Service(models.Model):
    name = models.CharField("título", max_length=140)
    slug = models.SlugField("slug", unique=True, blank=True)
    summary = models.CharField("resumo", max_length=240, blank=True)
    description = models.TextField("descrição", blank=True)
    category = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to="services/", blank=True)
    image_alt = models.CharField("texto alternativo da imagem", max_length=160, blank=True, help_text="Descreva a imagem para acessibilidade e mecanismos de busca.")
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
    rating = models.PositiveSmallIntegerField("nota", null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)], help_text="Nota opcional de 1 a 5.")
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    class Meta: ordering = ("order",)


class SiteSettings(SingletonModel):
    company_name = models.CharField(max_length=140, default="Vital Food")
    phone = models.CharField(max_length=32, blank=True)
    whatsapp = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=240, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=2, blank=True)
    postal_code = models.CharField("CEP", max_length=12, blank=True)
    instagram = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    tiktok = models.URLField("TikTok", blank=True)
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


class Hero(models.Model):
    eyebrow = models.CharField("chamada pequena", max_length=100)
    title_line_one = models.CharField("título — linha 1", max_length=70)
    title_line_two = models.CharField("título — linha 2", max_length=70, blank=True)
    highlighted_text = models.CharField("trecho destacado", max_length=70, blank=True)
    description = models.CharField("texto descritivo", max_length=240)
    primary_button_text = models.CharField("texto do botão principal", max_length=60)
    primary_button_url = models.CharField("URL do botão principal", max_length=300)
    primary_button_new_tab = models.BooleanField("abrir botão principal em nova aba", default=False)
    secondary_button_text = models.CharField("texto do botão secundário", max_length=60, blank=True)
    secondary_button_url = models.CharField("URL do botão secundário", max_length=300, blank=True)
    secondary_button_new_tab = models.BooleanField("abrir botão secundário em nova aba", default=False)
    experience_title = models.CharField("título do destaque sobre a imagem", max_length=100, blank=True, help_text="Exemplo: + de 10 anos.")
    experience_text = models.CharField("texto do destaque sobre a imagem", max_length=240, blank=True, help_text="Texto complementar exibido sobre a imagem do Hero.")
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
    number = models.CharField("número", max_length=10, blank=True, help_text="Número exibido na etapa, por exemplo: 01.")
    icon = models.CharField("ícone", max_length=40, blank=True, help_text="Símbolo ou identificador simples do ícone da etapa.")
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


class AboutPageSettings(SingletonModel):
    active=models.BooleanField("exibir página",default=True)
    mission_eyebrow=models.CharField("texto pequeno da missão",max_length=100,blank=True,help_text="Texto exibido acima do título principal da seção Missão.")
    mission_title=models.CharField("título da missão",max_length=240,blank=True)
    mission_description=models.TextField("texto da missão",blank=True)
    mission_quote=models.CharField("frase de destaque",max_length=240,blank=True)
    mission_image=models.ImageField("imagem da missão",upload_to="pages/about/mission/",blank=True,help_text="Imagem opcional. Recomendado: 1600 × 900 px, até 2 MB.")
    mission_image_alt=models.CharField("texto alternativo da imagem da missão",max_length=160,blank=True)
    about_eyebrow=models.CharField("texto pequeno da apresentação",max_length=100,blank=True)
    about_title=models.CharField("título da apresentação",max_length=180,blank=True)
    about_description=models.TextField("descrição institucional",blank=True)
    about_image=models.ImageField("imagem da apresentação",upload_to="pages/about/presentation/",blank=True,help_text="Imagem institucional. Recomendado: 1200 × 900 px, até 2 MB.")
    about_image_alt=models.CharField("texto alternativo da imagem da apresentação",max_length=160,blank=True)
    values_eyebrow=models.CharField("texto pequeno dos valores",max_length=100,blank=True)
    values_title=models.CharField("título dos valores",max_length=180,blank=True)
    values_description=models.TextField("descrição dos valores",blank=True)
    created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: verbose_name="configuração da página Quem somos"; verbose_name_plural="configuração da página Quem somos"
    def __str__(self): return "Página Quem somos"

class Professional(models.Model):
    first_name=models.CharField("nome",max_length=100); last_name=models.CharField("sobrenome",max_length=100,blank=True)
    professional_title=models.CharField("cargo / título profissional",max_length=160,blank=True); registration_number=models.CharField("CRN / registro profissional",max_length=80,blank=True)
    photo=models.ImageField("foto",upload_to="professionals/",blank=True,help_text="Foto profissional. Recomendado: 800 × 1000 px, até 2 MB."); photo_alt=models.CharField("texto alternativo da foto",max_length=160,blank=True)
    short_bio=models.CharField("apresentação curta",max_length=300,blank=True); bio=models.TextField("biografia",blank=True); specialties=models.TextField("especialidades",blank=True,help_text="Informe em texto livre, separadas por linha ou vírgula.")
    instagram=models.URLField("Instagram",blank=True); linkedin=models.URLField("LinkedIn",blank=True); order=models.PositiveIntegerField("ordem",default=0); active=models.BooleanField("exibir no site",default=True)
    created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: ordering=("order","first_name","last_name"); verbose_name="profissional"; verbose_name_plural="profissionais"
    def __str__(self): return f"{self.first_name} {self.last_name}".strip()

class CompanyValue(models.Model):
    title=models.CharField("título",max_length=120); description=models.TextField("descrição"); icon=models.CharField("ícone",max_length=40,blank=True,help_text="Símbolo ou identificador simples do ícone."); order=models.PositiveIntegerField("ordem",default=0); active=models.BooleanField("exibir no site",default=True)
    class Meta: ordering=("order","id"); verbose_name="valor institucional"; verbose_name_plural="valores institucionais"
    def __str__(self): return self.title

class ServicesPageSettings(SingletonModel):
    active=models.BooleanField("exibir página",default=True); eyebrow=models.CharField("texto pequeno acima do título",max_length=100,blank=True); title=models.CharField("título",max_length=180,blank=True); description=models.TextField("descrição",blank=True)
    cta_eyebrow=models.CharField("texto pequeno do CTA",max_length=100,blank=True); cta_title=models.CharField("título do CTA",max_length=180,blank=True); cta_description=models.TextField("descrição do CTA",blank=True); cta_button_text=models.CharField("texto do botão do CTA",max_length=80,blank=True); cta_button_url=models.CharField("link do botão do CTA",max_length=300,blank=True); cta_button_new_tab=models.BooleanField("abrir botão em nova aba",default=False)
    created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: verbose_name="configuração da página Serviços"; verbose_name_plural="configuração da página Serviços"
    def __str__(self): return "Página Serviços"

class ProcessPageSettings(SingletonModel):
    active=models.BooleanField("exibir página",default=True); eyebrow=models.CharField("texto pequeno acima do título",max_length=100,blank=True); title=models.CharField("título",max_length=180,blank=True); description=models.TextField("descrição",blank=True); step_label=models.CharField("rótulo das etapas",max_length=40,blank=True,help_text="Exemplo: Passo.")
    cta_eyebrow=models.CharField("texto pequeno do CTA",max_length=100,blank=True); cta_title=models.CharField("título do CTA",max_length=180,blank=True); cta_description=models.TextField("descrição do CTA",blank=True); cta_button_text=models.CharField("texto do botão do CTA",max_length=80,blank=True); cta_button_url=models.CharField("link do botão do CTA",max_length=300,blank=True); cta_button_new_tab=models.BooleanField("abrir botão em nova aba",default=False)
    created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: verbose_name="configuração da página Como funciona"; verbose_name_plural="configuração da página Como funciona"
    def __str__(self): return "Página Como funciona"

class ContactPageSettings(SingletonModel):
    active=models.BooleanField("exibir página",default=True); eyebrow=models.CharField("texto pequeno acima do título",max_length=100,blank=True); title=models.CharField("título",max_length=180,blank=True); description=models.TextField("descrição",blank=True)
    email_label=models.CharField("rótulo do e-mail",max_length=60,blank=True); phone_label=models.CharField("rótulo do telefone",max_length=60,blank=True); location_label=models.CharField("rótulo da localização",max_length=60,blank=True); business_hours_label=models.CharField("rótulo do atendimento",max_length=60,blank=True); whatsapp_button_text=models.CharField("texto do botão do WhatsApp",max_length=80,blank=True)
    form_eyebrow=models.CharField("texto pequeno do formulário",max_length=100,blank=True); form_title=models.CharField("título do formulário",max_length=180,blank=True); form_description=models.TextField("descrição do formulário",blank=True)
    name_label=models.CharField("rótulo do nome",max_length=60,blank=True); name_placeholder=models.CharField("exemplo do campo nome",max_length=120,blank=True); email_label_form=models.CharField("rótulo do e-mail no formulário",max_length=60,blank=True); email_placeholder=models.CharField("exemplo do campo e-mail",max_length=120,blank=True)
    phone_label_form=models.CharField("rótulo do telefone no formulário",max_length=60,blank=True); phone_placeholder=models.CharField("exemplo do campo telefone",max_length=120,blank=True); company_label=models.CharField("rótulo da empresa",max_length=60,blank=True); company_placeholder=models.CharField("exemplo do campo empresa",max_length=120,blank=True)
    subject_label=models.CharField("rótulo do assunto",max_length=60,blank=True); subject_placeholder=models.CharField("exemplo do campo assunto",max_length=160,blank=True); message_label=models.CharField("rótulo da mensagem",max_length=60,blank=True); message_placeholder=models.CharField("exemplo do campo mensagem",max_length=200,blank=True)
    submit_button_text=models.CharField("texto do botão de envio",max_length=80,blank=True); success_message=models.CharField("mensagem de sucesso",max_length=240,blank=True)
    created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: verbose_name="configuração da página Contato"; verbose_name_plural="configuração da página Contato"
    def __str__(self): return "Página Contato"

class ArticlesPageSettings(SingletonModel):
    active=models.BooleanField("exibir página",default=True); eyebrow=models.CharField("texto pequeno acima do título",max_length=100,blank=True); title=models.CharField("título",max_length=180,blank=True); description=models.TextField("descrição",blank=True); read_more_text=models.CharField("texto do link de leitura",max_length=80,blank=True)
    created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: verbose_name="configuração da página Artigos"; verbose_name_plural="configuração da página Artigos"
    def __str__(self): return "Página Artigos"

class PageSEO(models.Model):
    class Page(models.TextChoices):
        HOME="HOME","Página inicial"; ABOUT="ABOUT","Quem somos"; SERVICES="SERVICES","Serviços"; PROCESS="PROCESS","Como funciona"; CONTACT="CONTACT","Contato"; ARTICLES="ARTICLES","Artigos"
    page=models.CharField("página",max_length=16,choices=Page.choices,unique=True)
    meta_title=models.CharField("título para buscadores",max_length=70,blank=True,help_text="Título recomendado de até 70 caracteres."); meta_description=models.CharField("descrição para buscadores",max_length=160,blank=True,help_text="Resumo recomendado de até 160 caracteres."); canonical_url=models.URLField("URL canônica",blank=True,help_text="Endereço principal desta página para mecanismos de busca.")
    og_title=models.CharField("título para compartilhamento",max_length=70,blank=True); og_description=models.CharField("descrição para compartilhamento",max_length=160,blank=True); og_image=models.ImageField("imagem para compartilhamento",upload_to="seo/pages/",blank=True,help_text="Recomendado: 1200 × 630 px, até 2 MB.")
    robots_index=models.BooleanField("permitir indexação",default=True); robots_follow=models.BooleanField("permitir seguir links",default=True); created_at=models.DateTimeField("criado em",auto_now_add=True); updated_at=models.DateTimeField("atualizado em",auto_now=True)
    class Meta: ordering=("page",); verbose_name="SEO de página"; verbose_name_plural="SEO das páginas"
    def __str__(self): return self.get_page_display()

class HeaderSettings(SingletonModel):
    logo=models.ImageField("logo",upload_to="site/header/",blank=True,help_text="Logo do cabeçalho. Recomendado: fundo transparente e largura mínima de 400 px, até 2 MB."); logo_alt=models.CharField("texto alternativo do logo",max_length=160,blank=True)
    cta_text=models.CharField("texto do botão principal",max_length=80,blank=True); cta_url=models.CharField("link do botão principal",max_length=300,blank=True); cta_active=models.BooleanField("exibir botão principal",default=True); cta_new_tab=models.BooleanField("abrir botão em nova aba",default=False)
    class Meta: verbose_name="configuração do cabeçalho"; verbose_name_plural="configuração do cabeçalho"
    def __str__(self): return "Cabeçalho"

class FooterSettings(SingletonModel):
    logo=models.ImageField("logo",upload_to="site/footer/",blank=True,help_text="Logo do rodapé. Recomendado: fundo transparente e largura mínima de 400 px, até 2 MB."); logo_alt=models.CharField("texto alternativo do logo",max_length=160,blank=True)
    navigation_title=models.CharField("título da navegação",max_length=80,blank=True); contact_title=models.CharField("título do contato",max_length=80,blank=True); social_title=models.CharField("título das redes sociais",max_length=80,blank=True); rights_text=models.CharField("texto de direitos",max_length=240,blank=True)
    show_navigation=models.BooleanField("exibir navegação",default=True); show_contact=models.BooleanField("exibir contato",default=True); show_social=models.BooleanField("exibir redes sociais",default=True)
    class Meta: verbose_name="configuração do rodapé"; verbose_name_plural="configuração do rodapé"
    def __str__(self): return "Rodapé"
