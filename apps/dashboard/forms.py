from django import forms
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from django.utils.text import slugify
from urllib.parse import urlparse
from apps.articles.models import Article, Category
from apps.customers.models import Customer
from apps.establishments.models import Establishment
from apps.leads.models import Lead
from .models import (AboutPageSettings, ArticlesPageSettings, CompanyValue, Consultancy, ConsultantProfile, ContactPageSettings, FAQ, FooterSettings, HeaderSettings, Hero, HeroItem, HomeSection, NavigationItem, PageSEO, ProcessPageSettings, ProcessStep, Professional, Service, ServicesPageSettings, SiteSettings, Testimonial)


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
        super().__init__(*args,**kwargs)
        labels={"name":"Nome do serviço","slug":"Endereço amigável (URL)","summary":"Resumo","description":"Descrição completa","category":"Categoria","icon":"Ícone","image":"Imagem","image_alt":"Texto alternativo da imagem","featured":"Destacar na página inicial","home_order":"Ordem na página inicial","order":"Ordem na página de serviços","active":"Exibir no site","seo_title":"Título SEO do serviço","seo_description":"Descrição SEO do serviço"}
        for name,label in labels.items(): self.fields[name].label=label
        self.fields["slug"].required=False; self.fields["slug"].help_text="Endereço utilizado no link do serviço. Se o sistema permitir deixar vazio, ele poderá ser gerado a partir do nome."
        self.fields["image"].help_text="Tamanho recomendado: 600 × 400 px. WebP, JPG ou PNG. Até 2 MB."
    def clean(self):
        data=super().clean()
        if not data.get("slug"):
            base=slugify(data.get("name", "")) or "servico"; candidate=base; suffix=2; queryset=Service.objects.all()
            if self.instance.pk: queryset=queryset.exclude(pk=self.instance.pk)
            while queryset.filter(slug=candidate).exists(): candidate=f"{base}-{suffix}"; suffix+=1
            data["slug"]=candidate
        return data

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
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["active"].label="Exibir no site"; self.fields["order"].label="Ordem na página inicial"
class TestimonialForm(StyledModelForm):
    class Meta: model = Testimonial; fields = "__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); labels={"name":"Nome","role":"Cargo","company":"Empresa","text":"Depoimento","image":"Foto","rating":"Nota de 1 a 5","order":"Ordem na página inicial","active":"Exibir no site"}; [setattr(self.fields[name],"label",label) for name,label in labels.items()]; self.fields["image"].help_text="Tamanho recomendado: 400 × 400 px. WebP, JPG ou PNG. Até 1 MB."
class SiteSettingsForm(StyledModelForm):
    class Meta: model = SiteSettings; fields = "__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["og_image"].help_text="Tamanho recomendado: 1200 × 630 px. WebP, JPG ou PNG. Até 2 MB."
class ArticleAdminForm(StyledModelForm):
    class Meta: model = Article; exclude = ("created_at", "updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields["slug"].label="Endereço amigável (URL)"; self.fields["slug"].help_text="Endereço usado no link do artigo. Se deixar vazio, o sistema gera automaticamente a partir do título."
        self.fields["summary"].label="Resumo"; self.fields["summary"].help_text="Texto curto utilizado nas listagens e compartilhamentos do artigo. Este campo é obrigatório na estrutura atual."
        self.fields["content"].label="Conteúdo do artigo"; self.fields["cover_image"].label="Imagem de capa"; self.fields["featured"].label="Destacar artigo"; self.fields["seo_title"].label="Título para buscadores"; self.fields["seo_description"].label="Descrição para buscadores"; self.fields["canonical_url"].label="URL canônica"; self.fields["og_image"].label="Imagem para compartilhamento"
        allowed=Q(is_superuser=True)|Q(is_staff=True)|Q(global_roles__active=True,global_roles__role__in=("MASTER","ADMIN"))
        if self.instance and self.instance.author_id: allowed|=Q(pk=self.instance.author_id)
        self.fields["author"].queryset=get_user_model().objects.filter(allowed).distinct().order_by("first_name","username")
    def clean(self):
        data=super().clean()
        if not data.get("slug"):
            base=slugify(data.get("title", "")) or "artigo"; candidate=base; suffix=2; queryset=Article.objects.all()
            if self.instance.pk: queryset=queryset.exclude(pk=self.instance.pk)
            while queryset.filter(slug=candidate).exists(): candidate=f"{base}-{suffix}"; suffix+=1
            data["slug"]=candidate
        return data
    def save(self, commit=True):
        instance=super().save(commit=False)
        if instance.status==Article.Status.PUBLISHED and not instance.published_at: instance.published_at=timezone.now()
        if commit: instance.save(); self.save_m2m()
        return instance

class CategoryForm(StyledModelForm):
    class Meta: model=Category; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["slug"].required=False; self.fields["slug"].label="Endereço amigável (URL)"; self.fields["slug"].help_text="Se deixar vazio, o sistema gera automaticamente a partir do nome da categoria."; self.fields["description"].help_text="Descrição curta exibida na página da categoria."
    def clean(self):
        data=super().clean()
        if not data.get("slug"):
            base=slugify(data.get("name", "")) or "categoria"; candidate=base; suffix=2; queryset=Category.objects.all()
            if self.instance.pk: queryset=queryset.exclude(pk=self.instance.pk)
            while queryset.filter(slug=candidate).exists(): candidate=f"{base}-{suffix}"; suffix+=1
            data["slug"]=candidate
        return data

class HeroForm(StyledModelForm):
    class Meta: model=Hero; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        labels={"title_line_one":"Primeira linha do título","title_line_two":"Segunda linha do título","highlighted_text":"Texto em destaque","primary_button_new_tab":"Abrir botão principal em nova aba","secondary_button_new_tab":"Abrir botão secundário em nova aba","image_alt":"Texto alternativo da imagem","experience_title":"Título do destaque de experiência","experience_text":"Texto do destaque de experiência","active":"Exibir no site","order":"Ordem na página inicial"}
        for name,label in labels.items(): self.fields[name].label=label
        self.fields["image"].help_text="Tamanho recomendado: 680 × 780 px. Formato recomendado: WebP, JPG ou PNG. Peso recomendado: até 2 MB."
        self.fields["image_alt"].help_text="Descreva a imagem para pessoas que utilizam leitores de tela."
    def clean_image(self):
        image=self.cleaned_data.get("image")
        if image and hasattr(image,"image") and (image.image.width < 680 or image.image.height < 780):
            raise forms.ValidationError(f"A imagem possui {image.image.width} × {image.image.height} px. Para este bloco recomendamos no mínimo 680 × 780 px.")
        return image
    def clean(self):
        data=super().clean()
        for name in ("primary_button_url","secondary_button_url"):
            value=(data.get(name) or "").strip()
            if value and not value.startswith(("/","#")) and urlparse(value).scheme not in ("http","https"):
                self.add_error(name,"Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")
        return data
class HeroItemForm(StyledModelForm):
    class Meta: model=HeroItem; fields="__all__"
class HomeSectionForm(StyledModelForm):
    class Meta: model=HomeSection; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        kind=getattr(self.instance,"kind",None); common={"kind","eyebrow","title","description","active","order"}; contextual={"SERVICES":{"button_text","button_url"},"PROCESS":{"quote","quote_author","button_text","button_url"},"TESTIMONIALS":set(),"ARTICLES":{"button_text","button_url","article_limit"},"LEAD":{"button_text","success_message"},"FAQ":set(),"CTA":{"button_text","button_url","secondary_button_text","secondary_button_url","image"}}
        if kind in contextual:
            for name in tuple(self.fields):
                if name not in common|contextual[kind]: self.fields.pop(name)
        labels={"kind":"Bloco","eyebrow":"Texto pequeno acima do título","button_text":"Texto do botão principal","button_url":"Link do botão principal","secondary_button_text":"Texto do botão secundário","secondary_button_url":"Link do botão secundário","quote":"Frase de destaque","quote_author":"Autor da frase","article_limit":"Quantidade de artigos na Home","success_message":"Mensagem após envio do formulário","active":"Exibir no site","order":"Ordem na página inicial"}
        for name,label in labels.items():
            if name in self.fields: self.fields[name].label=label
        if "kind" in self.fields: self.fields["kind"].disabled=True
        if "image" in self.fields: self.fields["image"].help_text="Tamanho recomendado para fundos: 1600 × 700 px. WebP, JPG ou PNG. Até 2 MB."
    def clean(self):
        data=super().clean()
        for name in ("button_url","secondary_button_url"):
            value=(data.get(name) or "").strip()
            if value and not value.startswith(("/","#")) and urlparse(value).scheme not in ("http","https"):
                self.add_error(name,"Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")
        return data
class ProcessStepForm(StyledModelForm):
    class Meta: model=ProcessStep; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["active"].label="Exibir no site"; self.fields["number"].help_text="Número mostrado na timeline, por exemplo: 01."; self.fields["icon"].help_text="Símbolo mostrado no card, por exemplo: ✓. Deixe vazio para não exibir ícone."
class NavigationItemForm(StyledModelForm):
    class Meta: model=NavigationItem; fields="__all__"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); labels={"text":"Texto","url":"Link","location":"Localização","order":"Ordem","active":"Exibir no site","new_tab":"Abrir em nova aba"}; helps={"text":"Texto exibido para o visitante.","url":"Use um link interno iniciado por /, uma âncora iniciada por # ou uma URL completa com http:// ou https://.","location":"Escolha Menu principal para o Header ou Navegação do rodapé.","order":"Itens com menor número aparecem primeiro.","new_tab":"Ao ativar, o link será aberto com proteção noopener/noreferrer."}
        self.fields["location"].choices=((NavigationItem.Location.HEADER,"Menu principal (Header)"),(NavigationItem.Location.FOOTER,"Navegação do rodapé"))
        for name,label in labels.items(): self.fields[name].label=label
        for name,help_text in helps.items(): self.fields[name].help_text=help_text
    def clean_url(self):
        value=self.cleaned_data.get("url","").strip()
        if value and not value.startswith(("/","#")) and urlparse(value).scheme not in ("http","https"):
            raise forms.ValidationError("Use um link interno iniciado por /, uma âncora iniciada por # ou uma URL completa com http:// ou https://.")
        return value

class AboutPageSettingsForm(StyledModelForm):
    class Meta: model=AboutPageSettings; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["active"].label="Exibir página"
        helps={"mission_title":"Título principal da seção Missão.","mission_description":"Texto institucional exibido na seção Missão.","mission_quote":"Frase destacada abaixo do texto da missão.","about_eyebrow":"Texto exibido acima do título da apresentação.","about_title":"Título principal da apresentação institucional.","about_description":"Conte a história e a proposta institucional da Vital Food.","values_eyebrow":"Texto exibido acima do título dos valores.","values_title":"Título da seção de valores.","values_description":"Texto opcional de introdução aos valores."}
        for name,text in helps.items(): self.fields[name].help_text=text
class ProfessionalForm(StyledModelForm):
    class Meta: model=Professional; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs): super().__init__(*args,**kwargs); self.fields["active"].label="Exibir no site"
class CompanyValueForm(StyledModelForm):
    class Meta: model=CompanyValue; fields="__all__"
    def __init__(self,*args,**kwargs): super().__init__(*args,**kwargs); self.fields["active"].label="Exibir no site"
class ServicesPageSettingsForm(StyledModelForm):
    class Meta: model=ServicesPageSettings; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); labels={"active":"Exibir página","eyebrow":"Texto pequeno acima do título","title":"Título principal","description":"Descrição da página","cta_eyebrow":"Texto pequeno do CTA","cta_title":"Título do CTA","cta_description":"Descrição do CTA","cta_button_text":"Texto do botão do CTA","cta_button_url":"Link do botão do CTA","cta_button_new_tab":"Abrir botão do CTA em nova aba"}; [setattr(self.fields[name],"label",label) for name,label in labels.items()]
        self.fields["cta_button_url"].help_text="Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://."
    def clean_cta_button_url(self):
        value=self.cleaned_data.get("cta_button_url","").strip()
        if value and not value.startswith(("/","#")) and urlparse(value).scheme not in ("http","https"):
            raise forms.ValidationError("Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")
        return value
class ProcessPageSettingsForm(StyledModelForm):
    class Meta: model=ProcessPageSettings; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["active"].label="Exibir página"; self.fields["eyebrow"].help_text="Texto pequeno exibido acima do título principal."; self.fields["title"].help_text="Título principal da página Como funciona."; self.fields["description"].help_text="Texto introdutório exibido abaixo do título."; self.fields["step_label"].help_text="Rótulo exibido antes do número de cada etapa, por exemplo: Passo."; self.fields["cta_eyebrow"].help_text="Texto pequeno exibido no CTA final."; self.fields["cta_button_url"].help_text="Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://."
    def clean_cta_button_url(self):
        value=self.cleaned_data.get("cta_button_url","").strip()
        if value and not value.startswith(("/","#")) and urlparse(value).scheme not in ("http","https"):
            raise forms.ValidationError("Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")
        return value
class ContactPageSettingsForm(StyledModelForm):
    class Meta: model=ContactPageSettings; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["active"].label="Exibir página"
        helps={"eyebrow":"Texto pequeno exibido acima do título principal.","description":"Texto introdutório da página Contato.","email_label":"Título mostrado no card do e-mail empresarial.","phone_label":"Título mostrado no card do telefone.","location_label":"Título mostrado no card do endereço.","business_hours_label":"Título mostrado no card do horário de atendimento.","whatsapp_button_text":"Texto do botão; o número vem das Configurações do Site.","form_eyebrow":"Texto pequeno opcional acima do formulário.","form_title":"Título opcional do formulário.","form_description":"Descrição opcional antes dos campos.","success_message":"Mensagem exibida após o envio válido do formulário."}
        for name,text in helps.items(): self.fields[name].help_text=text
class ArticlesPageSettingsForm(StyledModelForm):
    class Meta: model=ArticlesPageSettings; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields["active"].label="Exibir página"; self.fields["eyebrow"].help_text="Texto pequeno exibido acima do título da listagem."; self.fields["description"].help_text="Texto introdutório da central de artigos."; self.fields["read_more_text"].label="Texto do botão/link de leitura"; self.fields["read_more_text"].help_text="Texto exibido nos cards para acessar o artigo completo."
class PageSEOForm(StyledModelForm):
    class Meta: model=PageSEO; fields="__all__"; exclude=("created_at","updated_at")
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); labels={"page":"Página","meta_title":"Título para buscadores","meta_description":"Descrição para buscadores","canonical_url":"URL canônica","og_title":"Título para compartilhamento","og_description":"Descrição para compartilhamento","og_image":"Imagem para compartilhamento","robots_index":"Permitir indexação","robots_follow":"Permitir seguir links"}; helps={"meta_title":"Texto mostrado como título nos resultados de pesquisa. Recomendação aproximada: até 60 caracteres.","meta_description":"Resumo usado por mecanismos de busca. Pode ser adaptado pelo próprio buscador. Recomendação aproximada: até 160 caracteres.","canonical_url":"Endereço principal que representa esta página. Use uma URL completa com http:// ou https://.","og_title":"Título usado ao compartilhar a página em redes sociais e mensageiros.","og_description":"Descrição usada ao compartilhar a página.","og_image":"Imagem utilizada ao compartilhar a página em redes sociais e mensageiros. Recomendado: 1200 × 630 px, até 2 MB.","robots_index":"Desative para solicitar que mecanismos de busca não indexem esta página.","robots_follow":"Desative para solicitar que mecanismos de busca não sigam os links desta página."}
        for name,label in labels.items(): self.fields[name].label=label
        for name,help_text in helps.items(): self.fields[name].help_text=help_text
        self.fields["page"].disabled=True
        self.fields["meta_title"].widget.attrs["data-character-counter"]="60"; self.fields["meta_description"].widget.attrs["data-character-counter"]="160"
    def clean_canonical_url(self):
        value=self.cleaned_data.get("canonical_url","").strip()
        if value and urlparse(value).scheme not in ("http","https"):
            raise forms.ValidationError("Use uma URL completa iniciada por http:// ou https://.")
        return value
class HeaderSettingsForm(StyledModelForm):
    class Meta: model=HeaderSettings; fields="__all__"
    def clean_cta_url(self):
        value=self.cleaned_data.get("cta_url","").strip()
        if value and not value.startswith(("/","#")) and urlparse(value).scheme not in ("http","https"):
            raise forms.ValidationError("Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")
        return value
class FooterSettingsForm(StyledModelForm):
    class Meta: model=FooterSettings; fields="__all__"
