from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.text import slugify
from apps.articles.models import Article
from apps.customers.models import Customer
from apps.establishments.models import Establishment
from apps.leads.models import Lead
from .models import Consultancy, ConsultantProfile, FAQ, Hero, HeroItem, HomeSection, NavigationItem, ProcessStep, Service, SiteSettings, Testimonial


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        labels={"name":"Nome","title":"Título","description":"Descrição","summary":"Resumo","status":"Situação","active":"Ativo","order":"Ordem","image":"Imagem","content":"Conteúdo","created_at":"Criado em","updated_at":"Atualizado em","phone":"Telefone","whatsapp":"WhatsApp","email":"E-mail","city":"Cidade","state":"UF","notes":"Observações","customer":"Cliente","establishment":"Estabelecimento","service":"Serviço","consultant":"Consultor","date":"Data","time":"Hora","featured":"Destaque","author":"Autor","category":"Categoria","published_at":"Data de publicação","cover_image":"Imagem principal"}
        for name,label in labels.items():
            if name in self.fields: self.fields[name].label=label
        image_help={"image":"Formato recomendado: WebP, JPG ou PNG. Peso recomendado: até 2 MB.","cover_image":"Tamanho recomendado: 1200 × 675 px. WebP, JPG ou PNG. Até 2 MB.","og_image":"Tamanho recomendado: 1200 × 630 px. WebP, JPG ou PNG. Até 2 MB."}
        for name,help_text in image_help.items():
            if name in self.fields: self.fields[name].help_text = help_text

    def clean(self):
        data=super().clean()
        for name,field in self.fields.items():
            upload=data.get(name)
            if isinstance(field, forms.ImageField) and upload and getattr(upload,"size",0)>2*1024*1024:
                self.add_error(name,"A imagem ultrapassa 2 MB. Reduza o arquivo e tente novamente.")
        return data

class LeadAdminForm(StyledModelForm):
    class Meta:
        model = Lead
        exclude = ("converted_at", "customer", "created_at", "updated_at")

class CustomerForm(StyledModelForm):
    class Meta: model = Customer; exclude = ("public_id", "created_at", "updated_at")
    def clean_slug(self): return slugify(self.cleaned_data["slug"])

class EstablishmentForm(StyledModelForm):
    class Meta: model = Establishment; exclude = ("public_id", "created_at", "updated_at")

class ServiceForm(StyledModelForm):
    class Meta: model = Service; fields = "__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["image"].help_text="Tamanho recomendado: 600 × 400 px. WebP, JPG ou PNG. Até 1 MB."
    def clean(self):
        data=super().clean(); data["slug"]=data.get("slug") or slugify(data.get("name", "")); return data

class ConsultantForm(StyledModelForm):
    class Meta: model = ConsultantProfile; fields = "__all__"

class ConsultancyForm(StyledModelForm):
    class Meta:
        model = Consultancy; exclude = ("created_at", "updated_at")
        widgets = {"date": forms.DateInput(attrs={"type":"date"}), "time": forms.TimeInput(attrs={"type":"time"})}
    def clean(self):
        data = super().clean()
        establishment, customer = data.get("establishment"), data.get("customer")
        if establishment and customer and establishment.customer_id != customer.id:
            self.add_error("establishment", "O estabelecimento não pertence ao cliente selecionado.")
        return data

class FAQForm(StyledModelForm):
    class Meta: model = FAQ; fields = "__all__"
class TestimonialForm(StyledModelForm):
    class Meta: model = Testimonial; fields = "__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["image"].help_text="Tamanho recomendado: 400 × 400 px. WebP, JPG ou PNG. Até 1 MB."
class SiteSettingsForm(StyledModelForm):
    class Meta: model = SiteSettings; fields = "__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["og_image"].help_text="Tamanho recomendado: 1200 × 630 px. WebP, JPG ou PNG. Até 2 MB."
class ArticleAdminForm(StyledModelForm):
    class Meta: model = Article; exclude = ("created_at", "updated_at")
    def clean(self):
        data=super().clean(); data["slug"]=data.get("slug") or slugify(data.get("title", "")); return data
    def save(self, commit=True):
        instance=super().save(commit=False)
        if instance.status==Article.Status.PUBLISHED and not instance.published_at: instance.published_at=timezone.now()
        if commit: instance.save(); self.save_m2m()
        return instance

class HeroForm(StyledModelForm):
    class Meta: model=Hero; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields["image"].help_text="Tamanho recomendado: 680 × 780 px. Formato recomendado: WebP, JPG ou PNG. Peso recomendado: até 2 MB."
    def clean_image(self):
        image=self.cleaned_data.get("image")
        if image and hasattr(image,"image") and (image.image.width < 680 or image.image.height < 780):
            raise forms.ValidationError(f"A imagem possui {image.image.width} × {image.image.height} px. Para este bloco recomendamos no mínimo 680 × 780 px.")
        return image
class HeroItemForm(StyledModelForm):
    class Meta: model=HeroItem; fields="__all__"
class HomeSectionForm(StyledModelForm):
    class Meta: model=HomeSection; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["image"].help_text="Tamanho recomendado para fundos: 1600 × 700 px. WebP, JPG ou PNG. Até 2 MB."
class ProcessStepForm(StyledModelForm):
    class Meta: model=ProcessStep; fields="__all__"
class NavigationItemForm(StyledModelForm):
    class Meta: model=NavigationItem; fields="__all__"
