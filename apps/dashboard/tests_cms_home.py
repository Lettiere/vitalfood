from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.access_control.models import GlobalRole
from apps.articles.models import Article, Category
from apps.leads.models import Lead
from .models import Activity, FAQ, Hero, HomeSection, ProcessStep, Service, Testimonial


class HomePublicCMS27Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author=get_user_model().objects.create_user("home-author",is_staff=True)
        cls.category=Category.objects.create(name="Home",slug="home")

    def setUp(self):
        self.hero=Hero.objects.first()
        self.sections={section.kind:section for section in HomeSection.objects.all()}

    def test_hero_all_content_and_new_tabs_come_from_database(self):
        self.hero.eyebrow="EYEBROW CONTROLADO"; self.hero.title_line_one="Título controlado"; self.hero.title_line_two="Linha dois"; self.hero.highlighted_text="Destaque"; self.hero.description="Descrição controlada"; self.hero.primary_button_text="Botão externo"; self.hero.primary_button_url="https://example.com/primario"; self.hero.primary_button_new_tab=True; self.hero.secondary_button_text="Botão interno"; self.hero.secondary_button_url="/contato/"; self.hero.experience_title="15 anos de experiência"; self.hero.experience_text="Experiência registrada no banco"; self.hero.image_alt="Equipe técnica Vital Food"; self.hero.save()
        response=self.client.get("/"); self.assertEqual(response.status_code,200)
        for text in (self.hero.eyebrow,self.hero.title_line_one,self.hero.title_line_two,self.hero.highlighted_text,self.hero.description,self.hero.primary_button_text,self.hero.secondary_button_text,self.hero.experience_title,self.hero.experience_text): self.assertContains(response,text)
        self.assertContains(response,'href="https://example.com/primario" class="btn btn-primary" target="_blank" rel="noopener noreferrer"',html=False)

    def test_services_process_testimonials_and_faq_respect_sources(self):
        service=Service.objects.create(name="Serviço da Home",slug="servico-home",summary="Resumo",image="services/teste.webp",image_alt="Alt vindo do serviço",featured=True,home_order=1,active=True)
        hidden_service=Service.objects.create(name="Serviço oculto",slug="servico-oculto",featured=True,active=False)
        step=ProcessStep.objects.create(number="09",icon="✓",title="Etapa controlada",description="Descrição da etapa",order=1,active=True)
        active=Testimonial.objects.create(name="Cliente ativo",role="Chef",company="Restaurante",text="Depoimento público",rating=5,order=1,active=True)
        hidden=Testimonial.objects.create(name="Cliente oculto",text="Não publicar",active=False)
        faq=FAQ.objects.create(question="Pergunta pública?",answer="Resposta pública",order=1,active=True)
        hidden_faq=FAQ.objects.create(question="Pergunta oculta?",answer="Não publicar",active=False)
        self.sections[HomeSection.Kind.TESTIMONIALS].active=True; self.sections[HomeSection.Kind.TESTIMONIALS].save()
        response=self.client.get("/")
        for text in (service.name,service.image_alt,step.number,step.icon,step.title,active.name,active.role,active.company,"★★★★★",faq.question,faq.answer): self.assertContains(response,text)
        for text in (hidden_service.name,hidden.name,hidden_faq.question): self.assertNotContains(response,text)

    def test_articles_limit_and_cta_content_come_from_sections(self):
        article_section=self.sections[HomeSection.Kind.ARTICLES]; article_section.article_limit=2; article_section.save()
        for index in range(3): Article.objects.create(title=f"Artigo {index}",slug=f"artigo-{index}",summary="Resumo",content="Conteúdo",author=self.author,category=self.category,status=Article.Status.PUBLISHED,published_at=timezone.now()-timedelta(minutes=index))
        cta=self.sections[HomeSection.Kind.CTA]; cta.eyebrow="CTA PEQUENO"; cta.title="CTA do banco"; cta.description="Descrição do CTA"; cta.button_text="Ação principal"; cta.button_url="/contato/"; cta.secondary_button_text="Ação secundária"; cta.secondary_button_url="/servicos/"; cta.save()
        response=self.client.get("/"); self.assertEqual(len(response.context["featured_articles"]),2)
        self.assertContains(response,"Artigo 0"); self.assertContains(response,"Artigo 1"); self.assertNotContains(response,"Artigo 2")
        for text in (cta.eyebrow,cta.title,cta.description,cta.button_text,cta.secondary_button_text): self.assertContains(response,text)

    def test_home_form_preserves_source_and_tracking(self):
        self.client.get("/?utm_source=google&utm_medium=cpc&utm_campaign=home-c2-7&gclid=abc123",HTTP_REFERER="https://example.com/origem")
        response=self.client.post("/",{"name":"Pessoa Home","email":"home@example.com","phone":"(11) 99999-9999","company":"Restaurante","service_interest":"Consultoria","message":"Mensagem"})
        self.assertRedirects(response,"/"); lead=Lead.objects.get(); self.assertEqual(lead.source,"home"); self.assertEqual(lead.utm_source,"google"); self.assertEqual(lead.utm_medium,"cpc"); self.assertEqual(lead.utm_campaign,"home-c2-7"); self.assertEqual(lead.gclid,"abc123"); self.assertIn("utm_source=google",lead.landing_page); self.assertEqual(lead.referrer,"https://example.com/origem")


class HomeDashboardCMS27Tests(TestCase):
    def setUp(self):
        self.admin=get_user_model().objects.create_user("home-admin",password="senha-segura-123"); GlobalRole.objects.create(user=self.admin,role=GlobalRole.Role.ADMIN); self.client.force_login(self.admin)

    def _hero_data(self,hero,**changes):
        data={"eyebrow":hero.eyebrow,"title_line_one":hero.title_line_one,"title_line_two":hero.title_line_two,"highlighted_text":hero.highlighted_text,"description":hero.description,"primary_button_text":hero.primary_button_text,"primary_button_url":hero.primary_button_url,"primary_button_new_tab":hero.primary_button_new_tab,"secondary_button_text":hero.secondary_button_text,"secondary_button_url":hero.secondary_button_url,"secondary_button_new_tab":hero.secondary_button_new_tab,"experience_title":hero.experience_title,"experience_text":hero.experience_text,"image_alt":hero.image_alt,"active":hero.active,"order":hero.order}; data.update(changes); return data

    def test_dashboard_home_has_block_layout_and_management_links(self):
        response=self.client.get(reverse("dashboard:site_home_alias")); self.assertEqual(response.status_code,200)
        for text in ("Hero","Como podemos ajudar","Como funciona","Depoimentos","Notícias e artigos","Diagnóstico","Perguntas frequentes","CTA final","Gerenciar serviços","Gerenciar etapas"): self.assertContains(response,text)

    def test_hero_edit_reflects_publicly_and_records_activity(self):
        hero=Hero.objects.first(); before=Activity.objects.count(); data=self._hero_data(hero,title_line_one="Hero alterado no Dashboard",experience_title="Experiência alterada")
        response=self.client.post(reverse("dashboard:site_home_hero"),data); self.assertRedirects(response,reverse("dashboard:site_home")); self.assertEqual(Activity.objects.count(),before+1); self.assertContains(self.client.get("/"),data["title_line_one"]); self.assertContains(self.client.get("/"),data["experience_title"])

    def test_section_edit_updates_status_order_and_public_content(self):
        section=HomeSection.objects.get(kind=HomeSection.Kind.FAQ); url=reverse("dashboard:site_home_section",args=[section.kind]); data={"kind":section.kind,"eyebrow":"FAQ editável","title":"Perguntas do Dashboard","description":"Descrição","active":"on","order":7}
        response=self.client.post(url,data); self.assertRedirects(response,reverse("dashboard:site_home")); section.refresh_from_db(); self.assertEqual(section.order,7); self.assertTrue(section.active); self.assertContains(self.client.get("/"),"Perguntas do Dashboard")

    def test_testimonial_management_and_post_only_toggle(self):
        create=reverse("dashboard:site_home_testimonial_create"); response=self.client.post(create,{"name":"Novo cliente","company":"Empresa","role":"Gestora","text":"Ótimo trabalho","rating":4,"order":2,"active":"on"}); self.assertRedirects(response,reverse("dashboard:site_home_testimonials")); item=Testimonial.objects.get(name="Novo cliente")
        toggle=reverse("dashboard:site_home_toggle",args=["testimonial",item.pk]); self.assertEqual(self.client.get(toggle).status_code,405); self.client.post(toggle); item.refresh_from_db(); self.assertFalse(item.active)

    def test_faq_management_and_post_only_toggle(self):
        response=self.client.post(reverse("dashboard:site_home_faq_create"),{"question":"FAQ criada?","answer":"Sim","order":3,"active":"on"}); self.assertRedirects(response,reverse("dashboard:site_home_faqs")); item=FAQ.objects.get(question="FAQ criada?")
        toggle=reverse("dashboard:site_home_toggle",args=["faq",item.pk]); self.assertEqual(self.client.get(toggle).status_code,405); self.client.post(toggle); item.refresh_from_db(); self.assertFalse(item.active)

    def test_dangerous_urls_are_rejected(self):
        hero=Hero.objects.first(); response=self.client.post(reverse("dashboard:site_home_hero"),self._hero_data(hero,primary_button_url="javascript:alert(1)")); self.assertEqual(response.status_code,200); self.assertFormError(response.context["form"],"primary_button_url","Use um link interno iniciado por / ou #, ou uma URL completa com http:// ou https://.")

    def test_unauthorized_user_receives_403(self):
        self.client.logout(); consultant=get_user_model().objects.create_user("home-consultant"); GlobalRole.objects.create(user=consultant,role=GlobalRole.Role.CONSULTANT); self.client.force_login(consultant)
        for url in (reverse("dashboard:site_home_alias"),reverse("dashboard:site_home_hero"),reverse("dashboard:site_home_testimonials"),reverse("dashboard:site_home_faqs")): self.assertEqual(self.client.get(url).status_code,403)
