import json
from urllib.parse import urljoin

from django.conf import settings


SITE_EMAIL = "vitalfoodconsultoria@gmail.com"
SITE_PHONE = "+5511975862033"


HOME_SERVICES = [
    {
        "name": "Segurança Alimentar",
        "description": (
            "Implantação de Boas Práticas de Fabricação e APPCC "
            "para estabelecimentos de alimentação."
        ),
    },
    {
        "name": "Auditoria e Inspeção",
        "description": (
            "Avaliações técnicas para identificação de riscos, "
            "não conformidades e oportunidades de melhoria."
        ),
    },
    {
        "name": "Treinamento de Equipes",
        "description": (
            "Capacitação prática em segurança alimentar para "
            "colaboradores e gestores de cozinha."
        ),
    },
    {
        "name": "Consultoria de Cardápio",
        "description": (
            "Desenvolvimento de cardápios equilibrados, nutritivos "
            "e alinhados ao negócio."
        ),
    },
]


HOME_FAQ = [
    {
        "question": (
            "Preciso fechar o estabelecimento durante a consultoria?"
        ),
        "answer": (
            "Não. A maior parte do trabalho é feita em paralelo à operação, "
            "com visitas agendadas para minimizar qualquer impacto na rotina."
        ),
    },
    {
        "question": "Vocês emitem laudo técnico?",
        "answer": (
            "Sim, entregamos relatórios técnicos assinados por "
            "nutricionistas responsáveis, que podem ser usados "
            "como referência em fiscalizações."
        ),
    },
    {
        "question": "Atendem fora da região de Botucatu?",
        "answer": (
            "Atendemos presencialmente a região da Cuesta Paulista e, "
            "para outras regiões de São Paulo, oferecemos consultoria "
            "híbrida com visitas pontuais."
        ),
    },
    {
        "question": (
            "Quanto tempo leva um processo completo de consultoria?"
        ),
        "answer": (
            "Depende do ponto de partida, mas em média entre "
            "30 e 60 dias, do diagnóstico até a certificação final."
        ),
    },
]


def absolute_url(request, path=None):
    """
    Retorna uma URL absoluta sem depender do host de desenvolvimento
    quando PUBLIC_BASE_URL estiver configurada.
    """

    target_path = path or request.path or "/"

    if not target_path.startswith("/"):
        target_path = f"/{target_path}"

    if settings.PUBLIC_BASE_URL:
        return urljoin(
            f"{settings.PUBLIC_BASE_URL}/",
            target_path.lstrip("/"),
        )

    return request.build_absolute_uri(target_path)


def absolute_static_url(request, path):
    if not path:
        return ""

    if path.startswith("http://") or path.startswith("https://"):
        return path

    return absolute_url(
        request,
        path,
    )


def json_ld(data):
    """
    Serialização segura para inclusão dentro de
    <script type="application/ld+json">.
    """

    return (
        json.dumps(
            data,
            ensure_ascii=False,
            separators=(",", ":"),
        )
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def default_seo(request):
    canonical = absolute_url(
        request,
        request.path,
    )

    image_url = absolute_static_url(
        request,
        settings.SEO_DEFAULT_IMAGE,
    )

    return {
        "title": settings.SEO_SITE_NAME,
        "description": settings.SEO_DEFAULT_DESCRIPTION,
        "canonical": canonical,
        "robots": settings.SEO_DEFAULT_ROBOTS,
        "site_name": settings.SEO_SITE_NAME,
        "locale": "pt_BR",
        "language": "pt-BR",
        "type": "website",
        "image_url": image_url,
        "twitter_site": settings.SEO_TWITTER_SITE,
        "structured_data_json": "",
    }


def noindex_seo(
    request,
    *,
    title,
    description="",
):
    seo = default_seo(request)

    seo.update(
        {
            "title": title,
            "description": (
                description
                or settings.SEO_DEFAULT_DESCRIPTION
            ),
            "robots": "noindex,nofollow,noarchive",
            "structured_data_json": "",
        }
    )

    return seo


def home_structured_data(request):
    home_url = absolute_url(request, "/")

    organization_id = f"{home_url}#organization"
    website_id = f"{home_url}#website"
    webpage_id = f"{home_url}#webpage"

    organization = {
        "@type": "Organization",
        "@id": organization_id,
        "name": settings.SEO_SITE_NAME,
        "url": home_url,
        "email": SITE_EMAIL,
        "telephone": SITE_PHONE,
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer service",
            "telephone": SITE_PHONE,
            "email": SITE_EMAIL,
            "availableLanguage": "Portuguese",
        },
    }

    website = {
        "@type": "WebSite",
        "@id": website_id,
        "url": home_url,
        "name": settings.SEO_SITE_NAME,
        "inLanguage": "pt-BR",
        "publisher": {
            "@id": organization_id,
        },
    }

    webpage = {
        "@type": "WebPage",
        "@id": webpage_id,
        "url": home_url,
        "name": (
            "Vital Food — Consultoria em Segurança Alimentar"
        ),
        "description": (
            "Consultoria em segurança alimentar, auditoria, "
            "treinamento e qualidade para restaurantes, "
            "cafeterias e cozinhas industriais."
        ),
        "isPartOf": {
            "@id": website_id,
        },
        "about": {
            "@id": organization_id,
        },
        "inLanguage": "pt-BR",
    }

    services = []

    for index, item in enumerate(
        HOME_SERVICES,
        start=1,
    ):
        services.append(
            {
                "@type": "Service",
                "@id": f"{home_url}#service-{index}",
                "name": item["name"],
                "description": item["description"],
                "provider": {
                    "@id": organization_id,
                },
                "areaServed": {
                    "@type": "AdministrativeArea",
                    "name": "São Paulo",
                },
            }
        )

    faq = {
        "@type": "FAQPage",
        "@id": f"{home_url}#faq",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": item["answer"],
                },
            }
            for item in HOME_FAQ
        ],
    }

    return {
        "@context": "https://schema.org",
        "@graph": [
            organization,
            website,
            webpage,
            *services,
            faq,
        ],
    }


def build_home_seo(request):
    seo = default_seo(request)

    seo.update(
        {
            "title": (
                "Vital Food — Consultoria em Segurança Alimentar"
            ),
            "description": (
                "Consultoria em segurança alimentar, auditoria, "
                "treinamento e qualidade para restaurantes, "
                "cafeterias e cozinhas industriais."
            ),
            "canonical": absolute_url(
                request,
                "/",
            ),
            "structured_data_json": json_ld(
                home_structured_data(request)
            ),
        }
    )

    return seo
