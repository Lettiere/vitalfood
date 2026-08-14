from django.db import migrations

def seed_home(apps, schema_editor):
    Hero=apps.get_model("dashboard", "Hero"); HeroItem=apps.get_model("dashboard", "HeroItem")
    Section=apps.get_model("dashboard", "HomeSection"); Service=apps.get_model("dashboard", "Service")
    FAQ=apps.get_model("dashboard", "FAQ"); Step=apps.get_model("dashboard", "ProcessStep")
    Nav=apps.get_model("dashboard", "NavigationItem"); Settings=apps.get_model("dashboard", "SiteSettings")
    hero,_=Hero.objects.get_or_create(pk=1, defaults={"eyebrow":"Consultoria em segurança alimentar","title_line_one":"Cozinhas seguras.","title_line_two":"Marcas","highlighted_text":"confiáveis.","description":"Consultoria em qualidade e conformidade para restaurantes, cafeterias e cozinhas industriais.","primary_button_text":"Solicitar orçamento →","primary_button_url":"#lead","secondary_button_text":"Conhecer serviços","secondary_button_url":"#servicos","active":True,"order":10})
    for order,text in enumerate(("Boas Práticas de Fabricação","Controle de temperatura","Rotulagem e validade","Higienização de equipe"),1): HeroItem.objects.get_or_create(hero=hero,text=text,defaults={"order":order})
    sections={
      "SERVICES":dict(eyebrow="Como podemos ajudar",title="Soluções completas para a sua cozinha",description="Da conformidade regulatória à experiência do cardápio — cuidamos de cada etapa da segurança alimentar do seu negócio.",order=20),
      "PROCESS":dict(eyebrow="Como funciona",title="Da visita técnica ao selo de qualidade",quote='"Qualidade que nutre, ciência que transforma."',quote_author="Equipe Vital Food, nutricionistas responsáveis técnicas",order=30),
      "TESTIMONIALS":dict(eyebrow="Depoimentos",title="Quem já passou pela consultoria",order=35,active=False),
      "ARTICLES":dict(eyebrow="Central de conhecimento",title="Notícias e artigos",description="Conteúdos sobre normas e boas práticas do setor de alimentação.",button_text="Ver todos os artigos →",button_url="/artigos/",article_limit=3,order=40),
      "LEAD":dict(eyebrow="Fale com a gente",title="Peça um diagnóstico",description="Conte um pouco sobre o seu estabelecimento e entraremos em contato.",button_text="Enviar solicitação",order=50),
      "FAQ":dict(eyebrow="Dúvidas frequentes",title="Perguntas frequentes",order=60),
      "CTA":dict(title="Pronta para elevar a segurança do seu negócio?",description="Entre em contato e descubra como a Vital Food pode fortalecer a segurança alimentar e a reputação da sua marca.",button_text="Agendar uma conversa",button_url="#lead",secondary_button_text="Chamar no WhatsApp",secondary_button_url="https://wa.me/5511975862033",order=70),
    }
    for kind,defaults in sections.items(): Section.objects.get_or_create(kind=kind,defaults=defaults)
    services=(("Segurança Alimentar","seguranca-alimentar","Implantação de BPF e APPCC para garantir alimentos seguros e conformes com a legislação vigente."),("Auditoria e Inspeção","auditoria-e-inspecao","Avaliações técnicas detalhadas para identificar riscos, não conformidades e oportunidades de melhoria."),("Treinamento de Equipes","treinamento-de-equipes","Capacitação prática e contínua para colaboradores e gestores de cozinha."),("Consultoria de Cardápio","consultoria-de-cardapio","Desenvolvimento de cardápios equilibrados, nutritivos, rentáveis e alinhados à identidade da marca."))
    for order,(name,slug,summary) in enumerate(services,1): Service.objects.get_or_create(slug=slug,defaults={"name":name,"summary":summary,"active":True,"featured":True,"order":order,"home_order":order})
    steps=(("Diagnóstico inicial","Visitamos o estabelecimento e mapeamos riscos, processos e pontos críticos de controle."),("Plano de ação","Entregamos um plano claro e priorizado, com prazos realistas para cada ajuste necessário."),("Implementação e treinamento","Acompanhamos a equipe na prática, com treinamentos aplicados à rotina real da cozinha."),("Certificação e acompanhamento","Auditoria final e acompanhamento periódico para manter a conformidade a longo prazo."))
    for order,(title,description) in enumerate(steps,1): Step.objects.get_or_create(title=title,defaults={"description":description,"order":order})
    faqs=(("Preciso fechar o estabelecimento durante a consultoria?","Não. A maior parte do trabalho é feita em paralelo à operação, com visitas agendadas para minimizar qualquer impacto na rotina."),("Vocês emitem laudo técnico?","Sim, entregamos relatórios técnicos assinados por nutricionistas responsáveis, que podem ser usados como referência em fiscalizações."),("Atendem fora da região de Botucatu?","Atendemos presencialmente a região da Cuesta Paulista e, para outras regiões de São Paulo, oferecemos consultoria híbrida com visitas pontuais."),("Quanto tempo leva um processo completo de consultoria?","Depende do ponto de partida, mas em média entre 30 e 60 dias, do diagnóstico até a certificação final."))
    for order,(question,answer) in enumerate(faqs,1): FAQ.objects.get_or_create(question=question,defaults={"answer":answer,"order":order})
    for order,(text,url) in enumerate((("Início","/#inicio"),("Serviços","/#servicos"),("Como funciona","/#processo"),("Artigos","/artigos/"),("Contato","/#contato")),1): Nav.objects.get_or_create(text=text,location="HEADER",defaults={"url":url,"order":order})
    settings,_=Settings.objects.get_or_create(pk=1,defaults={"company_name":"Vital Food","email":"vitalfoodconsultoria@gmail.com","phone":"(11) 97586-2033","whatsapp":"5511975862033","city":"São Paulo","state":"SP","company_description":"Consultoria em qualidade e segurança alimentar para restaurantes, cafeterias e cozinhas industriais.","copyright_text":"Vital Food — Qualidade que nutre, ciência que transforma."})

class Migration(migrations.Migration):
    dependencies=[("dashboard","0002_hero_homesection_navigationitem_processstep_and_more")]
    operations=[migrations.RunPython(seed_home,migrations.RunPython.noop)]
