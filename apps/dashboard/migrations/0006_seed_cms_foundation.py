from django.db import migrations

def seed_cms_foundation(apps, schema_editor):
    About=apps.get_model("dashboard","AboutPageSettings"); Services=apps.get_model("dashboard","ServicesPageSettings"); Process=apps.get_model("dashboard","ProcessPageSettings")
    Contact=apps.get_model("dashboard","ContactPageSettings"); Articles=apps.get_model("dashboard","ArticlesPageSettings"); Value=apps.get_model("dashboard","CompanyValue")
    Header=apps.get_model("dashboard","HeaderSettings"); Footer=apps.get_model("dashboard","FooterSettings"); Hero=apps.get_model("dashboard","Hero"); Step=apps.get_model("dashboard","ProcessStep"); PageSEO=apps.get_model("dashboard","PageSEO")
    About.objects.update_or_create(pk=1,defaults={
        "active":True,"mission_eyebrow":"NOSSA MISSÃO","mission_title":"Levar segurança, ciência e excelência para dentro de cada cozinha",
        "mission_description":"Existimos para que nenhum estabelecimento precise escolher entre operar bem e servir com segurança. Traduzimos exigências sanitárias e conhecimento nutricional em rotinas simples, aplicáveis e sustentáveis — protegendo quem come e fortalecendo quem serve.",
        "mission_quote":"Qualidade que nutre, ciência que transforma.","about_eyebrow":"Quem somos","about_title":"Duas nutricionistas, uma missão",
        "about_description":"A Vital Food nasceu da união entre duas amigas e profissionais apaixonadas por nutrição e gastronomia, com mais de 15 anos somados de atuação em qualidade e segurança dos alimentos.",
        "about_image_alt":"Imagem das nutricionistas","values_eyebrow":"Nossos valores","values_title":"O que guia a Vital Food","values_description":""})
    values=(("Segurança","Decisões técnicas voltadas à proteção de quem consome e de quem produz."),("Ciência","Conhecimento técnico traduzido em soluções práticas e aplicáveis."),("Excelência","Compromisso com qualidade, melhoria contínua e resultados sustentáveis."))
    for order,(title,description) in enumerate(values,1): Value.objects.update_or_create(title=title,defaults={"description":description,"order":order,"active":True})
    Services.objects.update_or_create(pk=1,defaults={"active":True,"eyebrow":"SERVIÇOS","title":"Soluções para cada etapa do seu negócio","description":"Consultoria especializada para elevar a qualidade, a segurança e a eficiência do seu estabelecimento.","cta_eyebrow":"PROJETO PERSONALIZADO","cta_title":"Não encontrou o que precisa?","cta_description":"Cada estabelecimento tem demandas únicas. Fale conosco e montamos um projeto sob medida.","cta_button_text":"Solicitar proposta personalizada","cta_button_url":"/#lead","cta_button_new_tab":False})
    Process.objects.update_or_create(pk=1,defaults={"active":True,"eyebrow":"COMO FUNCIONA","title":"Uma consultoria estruturada do início ao fim","description":"Nosso processo foi desenhado para entregar resultados claros, mensuráveis e sustentáveis no seu dia a dia operacional.","step_label":"Passo","cta_eyebrow":"PRONTO PARA COMEÇAR?","cta_title":"Vamos transformar a qualidade do seu estabelecimento?","cta_description":"Fale com a Vital Food e dê o primeiro passo para uma operação mais segura, organizada e eficiente.","cta_button_text":"Comece agora","cta_button_url":"/#lead","cta_button_new_tab":False})
    Contact.objects.update_or_create(pk=1,defaults={"active":True,"eyebrow":"CONTATO","title":"Vamos conversar?","description":"Entre em contato e descubra como a Vital Food pode ajudar a transformar a qualidade do seu estabelecimento.","email_label":"E-mail","phone_label":"Telefone","location_label":"Localização","business_hours_label":"Atendimento","whatsapp_button_text":"Falar pelo WhatsApp","name_label":"Nome","name_placeholder":"Seu nome","email_label_form":"E-mail","email_placeholder":"seu@email.com","phone_label_form":"Telefone","phone_placeholder":"(11) 99999-9999","company_label":"Empresa","company_placeholder":"Nome do estabelecimento","subject_label":"Assunto","subject_placeholder":"Orçamento, dúvida, visita técnica...","message_label":"Mensagem","message_placeholder":"Conte um pouco sobre o que você precisa...","submit_button_text":"Enviar mensagem","success_message":"Sua mensagem foi enviada com sucesso."})
    Articles.objects.update_or_create(pk=1,defaults={"active":True,"eyebrow":"Central de conhecimento","title":"Artigos","description":"","read_more_text":"Ler artigo →"})
    Header.objects.update_or_create(pk=1,defaults={"cta_text":"Fale conosco","cta_url":"/#lead","cta_active":True,"cta_new_tab":False})
    Footer.objects.update_or_create(pk=1,defaults={"navigation_title":"Navegação","contact_title":"Contato","social_title":"Redes sociais","rights_text":"Todos os direitos reservados.","show_navigation":True,"show_contact":True,"show_social":True})
    Hero.objects.update(experience_title="+ de 10 anos",experience_text="de experiência combinadas em consultoria alimentar.")
    for index,step in enumerate(Step.objects.order_by("order","id"),1):
        step.number=f"{index:02d}"; step.icon=("☎","⌕","✓","◷")[index-1] if index <= 4 else "◷"; step.save(update_fields=("number","icon"))
    for page in ("HOME","ABOUT","SERVICES","PROCESS","CONTACT","ARTICLES"): PageSEO.objects.get_or_create(page=page)

class Migration(migrations.Migration):
    dependencies=[("dashboard","0005_aboutpagesettings_articlespagesettings_companyvalue_and_more")]
    operations=[migrations.RunPython(seed_cms_foundation,migrations.RunPython.noop)]
