from django.contrib.auth import get_user_model
from django.forms.models import model_to_dict
from django.test import TestCase
from django.urls import reverse
from apps.access_control.models import GlobalRole
from .models import ProcessPageSettings, ProcessStep

class ProcessPublicTests(TestCase):
    def test_process_page_uses_database_header_cta_and_step_label(self):
        settings=ProcessPageSettings.load(); settings.eyebrow="PROCESSO DO BANCO"; settings.title="Título administrável"; settings.description="Descrição administrável"; settings.step_label="Fase"; settings.cta_eyebrow="CTA DO BANCO"; settings.cta_title="CTA administrável"; settings.cta_description="Descrição do CTA"; settings.cta_button_text="Ação segura"; settings.cta_button_url="https://example.com/processo"; settings.cta_button_new_tab=True; settings.save()
        response=self.client.get(reverse("website:process")); self.assertEqual(response.status_code,200)
        for text in ("PROCESSO DO BANCO","Título administrável","Descrição administrável","Fase","CTA DO BANCO","CTA administrável","Ação segura"): self.assertContains(response,text)
        self.assertContains(response,'href="https://example.com/processo" class="btn btn-primary" target="_blank" rel="noopener noreferrer"')
    def test_steps_use_database_number_icon_content_order_and_visibility(self):
        ProcessStep.objects.all().delete(); second=ProcessStep.objects.create(number="20",icon="B",title="Segunda etapa",description="Descrição dois",order=20); first=ProcessStep.objects.create(number="10",icon="A",title="Primeira etapa",description="Descrição um",order=10); ProcessStep.objects.create(number="01",icon="X",title="Etapa oculta",description="Não mostrar",order=1,active=False)
        response=self.client.get(reverse("website:process")); self.assertEqual(list(response.context["process_steps"]),[first,second]); self.assertContains(response,"10"); self.assertContains(response,"A"); self.assertContains(response,"Descrição um"); self.assertNotContains(response,"Etapa oculta")
    def test_empty_number_has_technical_order_fallback_and_empty_icon_is_omitted(self):
        ProcessStep.objects.all().delete(); ProcessStep.objects.create(number="",icon="",title="Sem número",description="Fallback",order=1)
        response=self.client.get(reverse("website:process")); self.assertContains(response,"01"); self.assertNotContains(response,'class="process-page-icon"')
    def test_home_still_uses_active_process_steps(self):
        step=ProcessStep.objects.create(number="99",icon="◇",title="Etapa compartilhada",description="Presente na Home",order=99)
        response=self.client.get(reverse("website:home")); self.assertEqual(response.status_code,200); self.assertContains(response,step.title); self.assertContains(response,step.description)

class ProcessDashboardTests(TestCase):
    def _user(self,role):
        user=get_user_model().objects.create_user(f"process-{role.lower()}",password="senha-segura-123"); GlobalRole.objects.create(user=user,role=role); return user
    def test_admin_access_and_settings_post(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); self.assertEqual(self.client.get(reverse("dashboard:site_process")).status_code,200)
        settings=ProcessPageSettings.load(); data=model_to_dict(settings); data["title"]="Processo salvo no Dashboard"; response=self.client.post(reverse("dashboard:site_process"),data); self.assertRedirects(response,reverse("dashboard:site_process")); self.assertContains(self.client.get(reverse("website:process")),"Processo salvo no Dashboard")
    def test_create_and_edit_step(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); response=self.client.post(reverse("dashboard:site_process_step_create"),{"number":"05","icon":"★","title":"Etapa criada","description":"Criada no Dashboard","order":5,"active":"on"}); self.assertRedirects(response,reverse("dashboard:site_process")); step=ProcessStep.objects.get(title="Etapa criada")
        response=self.client.post(reverse("dashboard:site_process_step_edit",args=(step.pk,)),{"number":"06","icon":"✓","title":"Etapa editada","description":"Editada no Dashboard","order":6,"active":"on"}); self.assertRedirects(response,reverse("dashboard:site_process")); step.refresh_from_db(); self.assertEqual((step.number,step.icon,step.title,step.order),("06","✓","Etapa editada",6))
    def test_toggle_is_post_only(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); step=ProcessStep.objects.first(); url=reverse("dashboard:site_process_step_toggle",args=(step.pk,)); self.assertEqual(self.client.get(url).status_code,405); self.client.post(url); step.refresh_from_db(); self.assertFalse(step.active)
    def test_unsafe_cta_urls_are_rejected(self):
        self.client.force_login(self._user(GlobalRole.Role.ADMIN)); settings=ProcessPageSettings.load()
        for unsafe in ("javascript:alert(1)","data:text/html,test","vbscript:msgbox(1)"):
            data=model_to_dict(settings); data["cta_button_url"]=unsafe; response=self.client.post(reverse("dashboard:site_process"),data); self.assertEqual(response.status_code,200); self.assertContains(response,"Use um link interno")
    def test_user_without_admin_permission_is_denied(self):
        self.client.force_login(self._user(GlobalRole.Role.CONSULTANT)); self.assertEqual(self.client.get(reverse("dashboard:site_process")).status_code,403); self.assertEqual(self.client.get(reverse("dashboard:site_process_step_create")).status_code,403)
