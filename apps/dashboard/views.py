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
from apps.articles.models import Article
from apps.customers.models import Customer
from apps.establishments.models import Establishment
from apps.leads.models import Lead
from .forms import ArticleAdminForm, ConsultancyForm, ConsultantForm, CustomerForm, EstablishmentForm, FAQForm, HeroForm, HeroItemForm, HomeSectionForm, LeadAdminForm, NavigationItemForm, ProcessStepForm, ServiceForm, SiteSettingsForm, TestimonialForm
from .models import Activity, Consultancy, ConsultantProfile, FAQ, Hero, HeroItem, HomeSection, NavigationItem, ProcessStep, Service, SiteSettings, Testimonial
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
def site_home(request):
    _admin(request)
    blocks=[]
    hero=Hero.objects.first()
    if hero: blocks.append({"name":"Hero / Destaque principal","active":hero.active,"order":hero.order,"updated_at":hero.updated_at,"url":reverse("dashboard:module_edit",args=["hero",hero.pk]),"toggle_url":reverse("dashboard:cms_toggle",args=["hero",hero.pk])})
    for section in HomeSection.objects.all(): blocks.append({"name":section.get_kind_display(),"active":section.active,"order":section.order,"updated_at":section.updated_at,"url":reverse("dashboard:module_edit",args=["blocos-home",section.pk]),"toggle_url":reverse("dashboard:cms_toggle",args=["blocos-home",section.pk])})
    return render(request,"dashboard/site_home.html",{"blocks":sorted(blocks,key=lambda item:item["order"])})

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
