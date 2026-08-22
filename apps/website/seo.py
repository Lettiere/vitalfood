import json
from urllib.parse import urljoin

from django.conf import settings


def absolute_url(request, path=None):
    target_path = path or request.path or "/"
    if not target_path.startswith("/"): target_path=f"/{target_path}"
    if settings.PUBLIC_BASE_URL: return urljoin(f"{settings.PUBLIC_BASE_URL}/",target_path.lstrip("/"))
    return request.build_absolute_uri(target_path)


def absolute_static_url(request,path):
    if not path: return ""
    value=str(path)
    if value.startswith(("http://","https://")): return value
    return absolute_url(request,value)


def json_ld(data):
    return json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")


def default_seo(request):
    return {"title":settings.SEO_SITE_NAME,"description":settings.SEO_DEFAULT_DESCRIPTION,"canonical":absolute_url(request,request.path),"robots":settings.SEO_DEFAULT_ROBOTS,"site_name":settings.SEO_SITE_NAME,"locale":"pt_BR","language":"pt-BR","type":"website","image_url":absolute_static_url(request,settings.SEO_DEFAULT_IMAGE),"og_title":settings.SEO_SITE_NAME,"og_description":settings.SEO_DEFAULT_DESCRIPTION,"twitter_site":settings.SEO_TWITTER_SITE,"structured_data_json":""}


def robots_value(index,follow): return f"{'index' if index else 'noindex'},{'follow' if follow else 'nofollow'}"


def institutional_seo(request,*,page,editorial_title="",editorial_description="",active=True,page_image=None):
    from apps.dashboard.models import PageSEO, SiteSettings
    record=PageSEO.objects.filter(page=page).first(); site=SiteSettings.load(); seo=default_seo(request)
    meta_title=(record.meta_title if record else "") or editorial_title or site.meta_title or site.company_name or settings.SEO_SITE_NAME
    meta_description=(record.meta_description if record else "") or editorial_description or site.meta_description or site.company_description or settings.SEO_DEFAULT_DESCRIPTION
    canonical=(record.canonical_url if record else "") or absolute_url(request,request.path)
    og_title=(record.og_title if record else "") or meta_title
    og_description=(record.og_description if record else "") or meta_description
    image=(record.og_image if record and record.og_image else None) or page_image or site.og_image or settings.SEO_DEFAULT_IMAGE
    index=(record.robots_index if record else True) and active; follow=record.robots_follow if record else True
    seo.update({"title":meta_title,"description":meta_description,"canonical":canonical,"robots":robots_value(index,follow),"site_name":site.company_name or settings.SEO_SITE_NAME,"image_url":absolute_static_url(request,image.url if hasattr(image,"url") else image),"og_title":og_title,"og_description":og_description})
    return seo


def noindex_seo(request,*,title,description=""):
    seo=default_seo(request); seo.update({"title":title,"description":description or settings.SEO_DEFAULT_DESCRIPTION,"robots":"noindex,nofollow","structured_data_json":""}); return seo


def home_structured_data(request,seo):
    from apps.dashboard.models import FAQ, HeaderSettings, Service, SiteSettings
    site=SiteSettings.load(); header=HeaderSettings.load(); home_url=absolute_url(request,"/"); organization_id=f"{home_url}#organization"; website_id=f"{home_url}#website"; webpage_id=f"{home_url}#webpage"
    organization={"@type":"Organization","@id":organization_id,"name":site.company_name or seo["site_name"],"url":home_url}
    if site.email: organization["email"]=site.email
    if site.phone: organization["telephone"]=site.phone
    if header.logo: organization["logo"]=absolute_static_url(request,header.logo.url)
    if site.email or site.phone:
        contact={"@type":"ContactPoint","contactType":"customer service","availableLanguage":"Portuguese"}
        if site.phone: contact["telephone"]=site.phone
        if site.email: contact["email"]=site.email
        organization["contactPoint"]=contact
    address={"@type":"PostalAddress"}
    if site.address: address["streetAddress"]=site.address
    if site.city: address["addressLocality"]=site.city
    if site.state: address["addressRegion"]=site.state
    if site.postal_code: address["postalCode"]=site.postal_code
    if len(address)>1: organization["address"]=address
    website={"@type":"WebSite","@id":website_id,"url":home_url,"name":site.company_name or seo["site_name"],"inLanguage":"pt-BR","publisher":{"@id":organization_id}}
    webpage={"@type":"WebPage","@id":webpage_id,"url":home_url,"name":seo["title"],"description":seo["description"],"isPartOf":{"@id":website_id},"about":{"@id":organization_id},"inLanguage":"pt-BR"}
    graph=[organization,website,webpage]
    area=" - ".join(part for part in (site.city,site.state) if part)
    for index,item in enumerate(Service.objects.filter(active=True,featured=True).order_by("home_order","order","id"),start=1):
        service={"@type":"Service","@id":f"{home_url}#service-{index}","name":item.name,"description":item.summary,"provider":{"@id":organization_id}}
        if area: service["areaServed"]={"@type":"AdministrativeArea","name":area}
        graph.append(service)
    questions=[{"@type":"Question","name":item.question,"acceptedAnswer":{"@type":"Answer","text":item.answer}} for item in FAQ.objects.filter(active=True).order_by("order","id")]
    if questions: graph.append({"@type":"FAQPage","@id":f"{home_url}#faq","mainEntity":questions})
    return {"@context":"https://schema.org","@graph":graph}


def build_home_seo(request,*,editorial_title="",editorial_description="",page_image=None):
    from apps.dashboard.models import PageSEO
    seo=institutional_seo(request,page=PageSEO.Page.HOME,editorial_title=editorial_title,editorial_description=editorial_description,page_image=page_image)
    seo["canonical"]=(PageSEO.objects.filter(page=PageSEO.Page.HOME).values_list("canonical_url",flat=True).first() or absolute_url(request,"/"))
    seo["structured_data_json"]=json_ld(home_structured_data(request,seo)); return seo
