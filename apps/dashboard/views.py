from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST
from apps.access_control.decorators import protected_web_view
from apps.articles.models import Article, Category
from apps.customers.models import Customer
from apps.establishments.models import Establishment
from apps.leads.models import Lead
from .forms import AboutPageSettingsForm, ArticleAdminForm, ArticlesPageSettingsForm, CategoryForm, CompanyValueForm, ConsultancyForm, ConsultantForm, ContactPageSettingsForm, CustomerForm, EstablishmentForm, FAQForm, FooterSettingsForm, HeaderSettingsForm, HeroForm, HeroItemForm, HomeSectionForm, LeadAdminForm, NavigationItemForm, PageSEOForm, ProcessPageSettingsForm, ProcessStepForm, ProfessionalForm, ServiceForm, ServicesPageSettingsForm, SiteSettingsForm, TestimonialForm
from .models import AboutPageSettings, Activity, ArticlesPageSettings, CompanyValue, Consultancy, ConsultantProfile, ContactPageSettings, FAQ, FooterSettings, HeaderSettings, Hero, HeroItem, HomeSection, NavigationItem, PageSEO, ProcessPageSettings, ProcessStep, Professional, Service, ServicesPageSettings, SiteSettings, Testimonial
from .services import convert_lead

REGISTRY = {
 "leads": (Lead, LeadAdminForm, "Leads"), "clientes": (Customer, CustomerForm, "Clientes"),
 "estabelecimentos": (Establishment, EstablishmentForm, "Estabelecimentos"), "consultores": (ConsultantProfile, ConsultantForm, "Consultores"),
 "servicos": (Service, ServiceForm, "Serviços"), "consultorias": (Consultancy, ConsultancyForm, "Consultorias"),
 "artigos": (Article, ArticleAdminForm, "Artigos"), "faq": (FAQ, FAQForm, "FAQ"), "depoimentos": (Testimonial, TestimonialForm, "Depoimentos"),
 "hero": (Hero, HeroForm, "Hero"), "itens-hero": (HeroItem, HeroItemForm, "Itens do Hero"),
 "blocos-home": (HomeSection, HomeSectionForm, "Blocos da página inicial"), "etapas": (ProcessStep, ProcessStepForm, "Etapas do processo"),
 "navegacao": (NavigationItem, NavigationItemForm, "Navegação"),
}

def _admin(request):
    if not request.user.is_authenticated: return
    if request.user.is_superuser or request.user.is_staff: return
    if request.user.global_roles.filter(active=True, role__in=("MASTER", "ADMIN")).exists(): return
    raise PermissionDenied

@protected_web_view
def index(request):
    today = timezone.localdate()
    consultancies = Consultancy.objects.select_related("customer", "establishment", "service", "consultant")
    context = {
      "customer_count": Customer.objects.filter(status=Customer.Status.ACTIVE).count(), "establishment_count": Establishment.objects.filter(active=True).count(),
      "consultancy_count": consultancies.exclude(status=Consultancy.Status.CANCELED).count(), "consultant_count": ConsultantProfile.objects.filter(active=True).count(),
      "new_leads": Lead.objects.filter(status=Lead.Status.NEW).count(), "consultancy_status": dict(consultancies.values_list("status").annotate(total=Count("id"))),
      "upcoming": consultancies.filter(date__gte=today).exclude(status__in=(Consultancy.Status.COMPLETED, Consultancy.Status.CANCELED))[:6],
      "lead_status": dict(Lead.objects.values_list("status").annotate(total=Count("id"))),
      "origins": Lead.objects.values("source").annotate(total=Count("id")).order_by("-total")[:5],
    }
    return render(request, "dashboard/index.html", context)

@protected_web_view
@require_http_methods(["GET", "POST"])
def module(request, module, pk=None, action="list"):
    _admin(request)
    if module not in REGISTRY: raise Http404
    model, form_class, title = REGISTRY[module]
    obj = get_object_or_404(model, pk=pk) if pk else None
    if action == "delete":
        if request.method == "POST":
            if hasattr(obj,"active"): obj.active=False; obj.save(update_fields=("active",)); message="Conteúdo arquivado com segurança."
            elif isinstance(obj,Article): obj.status=Article.Status.ARCHIVED; obj.save(update_fields=("status",)); message="Artigo arquivado com segurança."
            else: obj.delete(); message="Registro removido com sucesso."
            Activity.objects.create(kind="cms",object_id=pk,action=message,user=request.user); messages.success(request,message); return redirect("dashboard:module", module=module)
        return render(request, "dashboard/confirm_delete.html", {"object":obj, "title":title, "module":module})
    if action in ("create", "edit"):
        form = form_class(request.POST or None, request.FILES or None, instance=obj)
        if request.method == "POST" and form.is_valid():
            saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action=f"{title}: registro salvo",user=request.user); messages.success(request, "Registro salvo com sucesso."); return redirect("dashboard:module_detail", module=module, pk=saved.pk)
        image_previews=[]
        if obj:
            for field in obj._meta.fields:
                value=getattr(obj,field.name,None)
                if field.get_internal_type()=="ImageField" and value:
                    try: image_previews.append({"label":field.verbose_name,"url":value.url,"width":value.width,"height":value.height})
                    except (FileNotFoundError,ValueError): pass
        return render(request, "dashboard/form.html", {"form":form, "title":title, "module":module, "object":obj,"image_previews":image_previews})
    if action == "detail":
        fields = [(field.verbose_name, field.value_from_object(obj)) for field in obj._meta.fields if field.name not in ("id",)]
        return render(request, "dashboard/detail.html", {"object":obj, "fields":fields, "title":title, "module":module})
    items=model.objects.all(); q=request.GET.get("q", "").strip(); status=request.GET.get("status", "")
    text_fields=[f.name for f in model._meta.fields if f.get_internal_type() in ("CharField", "TextField", "EmailField", "SlugField")]
    if q and text_fields:
        query=Q()
        for field in text_fields[:5]: query |= Q(**{f"{field}__icontains":q})
        items=items.filter(query)
    if status and any(f.name == "status" for f in model._meta.fields): items=items.filter(status=status)
    return render(request, "dashboard/list.html", {"items":items[:100], "title":title, "module":module, "q":q, "status":status, "status_choices":getattr(getattr(model, "Status", None), "choices", ())})

@protected_web_view
@require_POST
def lead_convert(request, pk):
    _admin(request); lead=get_object_or_404(Lead, pk=pk); customer, created=convert_lead(lead, request.user)
    messages.success(request, "Lead convertido e cliente criado." if created else "Lead relacionado ao cliente existente.")
    return redirect("dashboard:module_detail", module="clientes", pk=customer.pk)

@protected_web_view
@require_http_methods(["GET", "POST"])
def settings_view(request):
    _admin(request); instance=SiteSettings.objects.first(); form=SiteSettingsForm(request.POST or None, request.FILES or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        if not instance and SiteSettings.objects.exists(): raise PermissionDenied
        form.save(); messages.success(request, "Configurações atualizadas."); return redirect("dashboard:settings")
    return render(request, "dashboard/form.html", {"form":form, "title":"Configurações", "module":"configuracoes"})

@protected_web_view
def marketing(request, page):
    _admin(request); leads=Lead.objects.all(); total=leads.count(); won=leads.filter(status=Lead.Status.WON).count()
    return render(request, "dashboard/marketing.html", {"page":page, "total":total, "qualified":leads.filter(status=Lead.Status.QUALIFIED).count(), "won":won, "rate":round(won*100/total,1) if total else 0, "origins":leads.values("source").annotate(total=Count("id")).order_by("-total"), "campaigns":leads.exclude(utm_campaign="").values("utm_campaign").annotate(total=Count("id")).order_by("-total")})

@protected_web_view
@require_http_methods(["GET"])
def site_home(request):
    _admin(request)
    blocks=[]
    hero=Hero.objects.first()
    if hero: blocks.append({"name":"Hero","active":hero.active,"order":hero.order,"summary":hero.title_line_one,"url":reverse("dashboard:site_home_hero"),"toggle_url":reverse("dashboard:site_home_toggle",args=["hero",hero.pk])})
    manage={HomeSection.Kind.SERVICES:(reverse("dashboard:site_services"),"Gerenciar serviços"),HomeSection.Kind.PROCESS:(reverse("dashboard:site_process"),"Gerenciar etapas"),HomeSection.Kind.TESTIMONIALS:(reverse("dashboard:site_home_testimonials"),"Gerenciar depoimentos"),HomeSection.Kind.ARTICLES:(reverse("dashboard:site_articles"),"Gerenciar artigos"),HomeSection.Kind.FAQ:(reverse("dashboard:site_home_faqs"),"Gerenciar perguntas")}
    for section in HomeSection.objects.all():
        manage_url,manage_label=manage.get(section.kind,("","")); blocks.append({"name":section.get_kind_display(),"active":section.active,"order":section.order,"summary":section.title,"url":reverse("dashboard:site_home_section",args=[section.kind]),"toggle_url":reverse("dashboard:site_home_toggle",args=["secao",section.pk]),"manage_url":manage_url,"manage_label":manage_label})
    return render(request,"dashboard/site_home.html",{"blocks":sorted(blocks,key=lambda item:item["order"]),"featured_services":Service.objects.filter(featured=True).order_by("home_order","order"),"process_steps":ProcessStep.objects.all(),"testimonials":Testimonial.objects.all(),"faqs":FAQ.objects.all()})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_home_hero(request):
    _admin(request); instance=Hero.objects.first()
    if instance is None: raise Http404
    form=HeroForm(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Home — Hero: configuração atualizada",user=request.user); messages.success(request,"Hero atualizado com sucesso."); return redirect("dashboard:site_home")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":"Hero da página inicial","description":"Edite textos, botões, imagem, destaque de experiência, visibilidade e ordem.","object":instance,"image_previews":_settings_image_previews(instance),"public_url":reverse("website:home"),"cancel_url":reverse("dashboard:site_home")})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_home_section(request,kind):
    _admin(request); instance=get_object_or_404(HomeSection,kind=kind); form=HomeSectionForm(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action=f"Home — {saved.get_kind_display()}: configuração atualizada",user=request.user); messages.success(request,"Bloco atualizado com sucesso."); return redirect("dashboard:site_home")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":instance.get_kind_display(),"description":"Edite somente os campos utilizados por este bloco da página inicial.","object":instance,"image_previews":_settings_image_previews(instance),"public_url":reverse("website:home"),"cancel_url":reverse("dashboard:site_home")})

def _home_entity_edit(request,*,model,form_class,pk,title,list_route):
    _admin(request); instance=get_object_or_404(model,pk=pk) if pk else None; form=form_class(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action=f"Home — {title}: registro salvo",user=request.user); messages.success(request,"Registro salvo com sucesso."); return redirect(list_route)
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":title,"description":"Edite conteúdo, ordem e visibilidade sem criar uma nova fonte de dados.","object":instance,"image_previews":_settings_image_previews(instance) if instance else [],"public_url":reverse("website:home"),"cancel_url":reverse(list_route)})

@protected_web_view
@require_http_methods(["GET"])
def site_home_testimonials(request):
    _admin(request); return render(request,"dashboard/site_home_entities.html",{"title":"Depoimentos da Home","description":"Gerencie os depoimentos existentes, sua ordem e visibilidade.","items":Testimonial.objects.all(),"kind":"testimonial","create_url":reverse("dashboard:site_home_testimonial_create"),"back_url":reverse("dashboard:site_home")})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_home_testimonial(request,pk=None): return _home_entity_edit(request,model=Testimonial,form_class=TestimonialForm,pk=pk,title="Depoimento",list_route="dashboard:site_home_testimonials")

@protected_web_view
@require_http_methods(["GET"])
def site_home_faqs(request):
    _admin(request); return render(request,"dashboard/site_home_entities.html",{"title":"FAQ da Home","description":"Gerencie as perguntas existentes, sua ordem e visibilidade.","items":FAQ.objects.all(),"kind":"faq","create_url":reverse("dashboard:site_home_faq_create"),"back_url":reverse("dashboard:site_home")})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_home_faq(request,pk=None): return _home_entity_edit(request,model=FAQ,form_class=FAQForm,pk=pk,title="Pergunta frequente",list_route="dashboard:site_home_faqs")

@protected_web_view
@require_POST
def site_home_toggle(request,kind,pk):
    _admin(request); model={"hero":Hero,"secao":HomeSection,"testimonial":Testimonial,"faq":FAQ}.get(kind)
    if model is None: raise Http404
    obj=get_object_or_404(model,pk=pk); obj.active=not obj.active; obj.save(update_fields=("active",)); Activity.objects.create(kind="cms",object_id=obj.pk,action=f"Home — {kind}: {'ativado' if obj.active else 'desativado'}",user=request.user); messages.success(request,"Conteúdo ativado." if obj.active else "Conteúdo desativado.")
    return redirect({"testimonial":"dashboard:site_home_testimonials","faq":"dashboard:site_home_faqs"}.get(kind,"dashboard:site_home"))

def _settings_image_previews(instance):
    previews=[]
    for field in instance._meta.fields:
        value=getattr(instance,field.name,None)
        if field.get_internal_type()=="ImageField" and value:
            try: previews.append({"field_name":field.name,"label":field.verbose_name,"url":value.url,"name":value.name.rsplit("/",1)[-1],"width":value.width,"height":value.height,"help_text":field.help_text})
            except (FileNotFoundError,ValueError): pass
    return previews

def _site_settings_edit(request, *, model, form_class, title, description, route_name):
    _admin(request); instance=model.load(); form=form_class(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action=f"{title}: configuração atualizada",user=request.user); messages.success(request,f"{title} atualizado com sucesso."); return redirect(route_name)
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":title,"description":description,"image_previews":_settings_image_previews(instance),"public_url":reverse("website:home")})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_header(request):
    return _site_settings_edit(request,model=HeaderSettings,form_class=HeaderSettingsForm,title="Header",description="Edite o logo e o botão principal do cabeçalho. Os itens do menu são gerenciados em Navegação.",route_name="dashboard:site_header")

@protected_web_view
@require_http_methods(["GET","POST"])
def site_footer(request):
    return _site_settings_edit(request,model=FooterSettings,form_class=FooterSettingsForm,title="Footer",description="Edite o logo, títulos, direitos e visibilidade dos blocos. Contatos e redes permanecem em Configurações.",route_name="dashboard:site_footer")

@protected_web_view
@require_http_methods(["GET","POST"])
def site_about(request):
    _admin(request); instance=AboutPageSettings.load(); form=AboutPageSettingsForm(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Quem somos: configuração atualizada",user=request.user); messages.success(request,"Página Quem somos atualizada com sucesso."); return redirect("dashboard:site_about")
    return render(request,"dashboard/site_about.html",{"form":form,"image_previews":_settings_image_previews(instance),"professionals":Professional.objects.all(),"company_values":CompanyValue.objects.all()})

def _about_entity_form(request, *, model, form_class, pk, title):
    _admin(request); instance=get_object_or_404(model,pk=pk) if pk else None; form=form_class(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action=f"Quem somos — {title}: registro salvo",user=request.user); messages.success(request,"Registro salvo com sucesso."); return redirect("dashboard:site_about")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":title,"description":"Preencha somente os campos que devem aparecer no site.","object":instance,"image_previews":_settings_image_previews(instance) if instance else [],"public_url":reverse("website:about"),"cancel_url":reverse("dashboard:site_about")})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_about_professional(request,pk=None): return _about_entity_form(request,model=Professional,form_class=ProfessionalForm,pk=pk,title="Profissional")

@protected_web_view
@require_http_methods(["GET","POST"])
def site_about_value(request,pk=None): return _about_entity_form(request,model=CompanyValue,form_class=CompanyValueForm,pk=pk,title="Valor institucional")

@protected_web_view
@require_POST
def site_about_toggle(request,kind,pk):
    _admin(request); model={"profissional":Professional,"valor":CompanyValue}.get(kind)
    if model is None: raise Http404
    obj=get_object_or_404(model,pk=pk); obj.active=not obj.active; obj.save(update_fields=("active",)); Activity.objects.create(kind="cms",object_id=obj.pk,action=f"Quem somos — {kind}: {'ativado' if obj.active else 'desativado'}",user=request.user); messages.success(request,"Conteúdo ativado." if obj.active else "Conteúdo desativado."); return redirect("dashboard:site_about")

@protected_web_view
@require_http_methods(["GET","POST"])
def site_process(request):
    _admin(request); instance=ProcessPageSettings.load(); form=ProcessPageSettingsForm(request.POST or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Como funciona: configuração atualizada",user=request.user); messages.success(request,"Página Como funciona atualizada com sucesso."); return redirect("dashboard:site_process")
    return render(request,"dashboard/site_process.html",{"form":form,"process_steps":ProcessStep.objects.all()})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_process_step(request,pk=None):
    _admin(request); instance=get_object_or_404(ProcessStep,pk=pk) if pk else None; form=ProcessStepForm(request.POST or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Como funciona — etapa: registro salvo",user=request.user); messages.success(request,"Etapa salva com sucesso."); return redirect("dashboard:site_process")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":"Etapa do processo","description":"Edite número, ícone, conteúdo, ordem e visibilidade da etapa.","object":instance,"image_previews":[],"public_url":reverse("website:process"),"cancel_url":reverse("dashboard:site_process")})

@protected_web_view
@require_POST
def site_process_step_toggle(request,pk):
    _admin(request); step=get_object_or_404(ProcessStep,pk=pk); step.active=not step.active; step.save(update_fields=("active",)); Activity.objects.create(kind="cms",object_id=step.pk,action=f"Como funciona — etapa: {'ativada' if step.active else 'desativada'}",user=request.user); messages.success(request,"Etapa ativada." if step.active else "Etapa desativada."); return redirect("dashboard:site_process")

@protected_web_view
@require_http_methods(["GET","POST"])
def site_contact(request):
    _admin(request); instance=ContactPageSettings.load(); form=ContactPageSettingsForm(request.POST or None,instance=instance); company=SiteSettings.load()
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Contato: configuração atualizada",user=request.user); messages.success(request,"Página Contato atualizada com sucesso."); return redirect("dashboard:site_contact")
    return render(request,"dashboard/site_contact.html",{"form":form,"company":company})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_services(request):
    _admin(request); instance=ServicesPageSettings.load(); form=ServicesPageSettingsForm(request.POST or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Serviços: configuração da página atualizada",user=request.user); messages.success(request,"Página de Serviços atualizada com sucesso."); return redirect("dashboard:site_services")
    return render(request,"dashboard/site_services.html",{"form":form,"services":Service.objects.all().order_by("order","name","id")})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_service_edit(request,pk=None):
    _admin(request); instance=get_object_or_404(Service,pk=pk) if pk else None; form=ServiceForm(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Serviços: serviço salvo",user=request.user); messages.success(request,"Serviço salvo com sucesso."); return redirect("dashboard:site_services")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":"Editar serviço" if instance else "Novo serviço","description":"Edite conteúdo, imagem, visibilidade, destaque, ordenação e SEO individual.","object":instance,"image_previews":_settings_image_previews(instance) if instance else [],"public_url":reverse("website:services"),"cancel_url":reverse("dashboard:site_services")})

@protected_web_view
@require_POST
def site_service_toggle(request,pk):
    _admin(request); service=get_object_or_404(Service,pk=pk); service.active=not service.active; service.save(update_fields=("active",)); Activity.objects.create(kind="cms",object_id=service.pk,action=f"Serviços: {'ativado' if service.active else 'desativado'}",user=request.user); messages.success(request,"Serviço ativado." if service.active else "Serviço desativado."); return redirect("dashboard:site_services")

SEO_ROUTE_MAP={"home":PageSEO.Page.HOME,"quem-somos":PageSEO.Page.ABOUT,"servicos":PageSEO.Page.SERVICES,"como-funciona":PageSEO.Page.PROCESS,"contato":PageSEO.Page.CONTACT,"artigos":PageSEO.Page.ARTICLES}

@protected_web_view
@require_http_methods(["GET"])
def site_seo(request):
    _admin(request); records={record.page:record for record in PageSEO.objects.all()}; cards=[]
    for slug,page in SEO_ROUTE_MAP.items():
        record=records.get(page)
        if record is None: record=PageSEO.objects.create(page=page)
        cards.append({"record":record,"slug":slug})
    return render(request,"dashboard/site_seo.html",{"cards":cards})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_seo_edit(request,page):
    _admin(request); page_value=SEO_ROUTE_MAP.get(page)
    if page_value is None: raise Http404
    instance,_=PageSEO.objects.get_or_create(page=page_value); form=PageSEOForm(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action=f"SEO — {saved.get_page_display()}: configuração atualizada",user=request.user); messages.success(request,"SEO atualizado com sucesso."); return redirect("dashboard:site_seo")
    return render(request,"dashboard/site_seo_form.html",{"form":form,"object":instance,"image_previews":_settings_image_previews(instance),"page_slug":page})

@protected_web_view
@require_http_methods(["GET"])
def site_navigation(request):
    _admin(request); items=NavigationItem.objects.all().order_by("location","order","id")
    return render(request,"dashboard/site_navigation.html",{"header_items":items.filter(location=NavigationItem.Location.HEADER),"footer_items":items.filter(location=NavigationItem.Location.FOOTER)})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_navigation_edit(request,pk=None):
    _admin(request); instance=get_object_or_404(NavigationItem,pk=pk) if pk else None; form=NavigationItemForm(request.POST or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Navegação: item salvo",user=request.user); messages.success(request,"Item de navegação salvo com sucesso."); return redirect("dashboard:site_navigation")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":"Editar item de navegação" if instance else "Novo item de navegação","description":"Configure texto, link, localização, ordem, visibilidade e abertura em nova aba.","object":instance,"image_previews":[],"public_url":reverse("website:home"),"cancel_url":reverse("dashboard:site_navigation")})

@protected_web_view
@require_POST
def site_navigation_toggle(request,pk):
    _admin(request); item=get_object_or_404(NavigationItem,pk=pk); item.active=not item.active; item.save(update_fields=("active",)); Activity.objects.create(kind="cms",object_id=item.pk,action=f"Navegação: {'ativado' if item.active else 'desativado'}",user=request.user); messages.success(request,"Item ativado." if item.active else "Item desativado."); return redirect("dashboard:site_navigation")

@protected_web_view
@require_http_methods(["GET","POST"])
def site_articles(request):
    _admin(request); instance=ArticlesPageSettings.load(); form=ArticlesPageSettingsForm(request.POST or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Artigos: configuração da página atualizada",user=request.user); messages.success(request,"Página de Artigos atualizada com sucesso."); return redirect("dashboard:site_articles")
    articles=Article.objects.select_related("category","author").all()[:100]; categories=Category.objects.all()
    return render(request,"dashboard/site_articles.html",{"form":form,"articles":articles,"categories":categories})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_article_edit(request,pk=None):
    _admin(request); instance=get_object_or_404(Article,pk=pk) if pk else None; form=ArticleAdminForm(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Artigos: artigo salvo",user=request.user); messages.success(request,"Artigo salvo com sucesso."); return redirect("dashboard:site_articles")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":"Editar artigo" if instance else "Novo artigo","description":"Crie o conteúdo, escolha a categoria, o autor e a situação de publicação.","object":instance,"image_previews":_settings_image_previews(instance) if instance else [],"public_url":instance.get_absolute_url() if instance else reverse("articles:list"),"cancel_url":reverse("dashboard:site_articles")})

@protected_web_view
@require_http_methods(["GET"])
def site_article_categories(request):
    _admin(request); return render(request,"dashboard/site_article_categories.html",{"categories":Category.objects.all()})

@protected_web_view
@require_http_methods(["GET","POST"])
def site_article_category_edit(request,pk=None):
    _admin(request); instance=get_object_or_404(Category,pk=pk) if pk else None; form=CategoryForm(request.POST or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        saved=form.save(); Activity.objects.create(kind="cms",object_id=saved.pk,action="Artigos: categoria salva",user=request.user); messages.success(request,"Categoria salva com sucesso."); return redirect("dashboard:site_article_categories")
    return render(request,"dashboard/site_settings_form.html",{"form":form,"title":"Editar categoria" if instance else "Nova categoria","description":"Organize os artigos em categorias claras para o público.","object":instance,"image_previews":[],"public_url":instance.get_absolute_url() if instance else reverse("articles:list"),"cancel_url":reverse("dashboard:site_article_categories")})

@protected_web_view
@require_POST
def cms_toggle(request, module, pk):
    _admin(request)
    if module not in REGISTRY: raise Http404
    model,_,title=REGISTRY[module]; obj=get_object_or_404(model,pk=pk)
    if not hasattr(obj,"active"): raise Http404
    obj.active=not obj.active; obj.save(update_fields=("active",))
    Activity.objects.create(kind="cms",object_id=obj.pk,action=f"{title}: {'ativado' if obj.active else 'desativado'}",user=request.user)
    messages.success(request,"Conteúdo ativado." if obj.active else "Conteúdo desativado.")
    return redirect(request.META.get("HTTP_REFERER") or reverse("dashboard:module",args=[module]))
