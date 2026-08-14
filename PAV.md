# PAV — Vital Food

Atualizado em 2026-08-12 após auditoria completa de CSS, autenticação, redirecionamentos e segurança. Estado local validado; sem deploy, commit, push, alteração de S1/S2 ou remoção de banco.

## Auditorias realizadas

Foram executadas 22 auditorias específicas, uma antes de cada tarefa: estáticos; login; dashboard; login/redirects; `next`; logout; 404; SQL; IDOR; mass assignment; CSRF/XSS/inputs; sessão; hosts/origens; headers; senhas; cache; logs/erros; testes de redirect; testes de assets; testes tenant; deploy check; validação final. Cada etapa teve inspeção, causa, correção quando necessária e validação.

## Causa e correção do CSS

Os finders localizavam os assets, mas o processo local carregava `DEBUG=False` e WhiteNoise buscava `staticfiles/`, ainda inexistente antes de `collectstatic`; por isso CSS/JS retornavam 404. A configuração agora usa `APP_ENV=development` por padrão, com `DEBUG=True` e serving dos finders no localhost. Produção usa `APP_ENV=production`, `DEBUG=False`, manifest e `collectstatic`. Não foi usado `collectstatic` como correção cega.

Assets comprovados com HTTP 200 em DEV: `website/css/vital-food.css`, `website/js/vital-food.js`, `dashboard/css/app.css`, `dashboard/js/app.js`, `js/pwa.js`, manifest e service worker. Asset inexistente permanece 404.

## Login, dashboard, logout e redirecionamentos

Login usa `accounts/login.html` → `_layouts/base_site.html`, visual Vital Food, autenticação Django, CSRF e `no-store`. Usuário autenticado em `/conta/entrar/` vai a `/dashboard/`. `next` seguro é aceito pelo mecanismo Django; host externo é recusado e cai no dashboard.

Dashboard usa `_layouts/base_app.html`, CSS/JS próprios, sidebar, header, usuário atual, layout responsivo e logout POST. Páginas internas usam `protected_web_view`: anônimo vai à Home sem receber conteúdo. Dashboard/tenant/login/logout têm cache privado `no-store`.

Logout é POST+CSRF, chama `django.contrib.auth.logout`, redireciona a `/`; dashboard após logout redireciona a `/`.

## 404 web e erros

Handlers 400/403/404/500 neutros foram configurados. Somente ausência real de rota pública (`Resolver404`) em GET/HEAD HTML redireciona à Home. Assets, media, API, admin, plataforma, dashboard, conta e endpoints técnicos preservam 404. `Http404` de artigo ou objeto tenant permanece 404, evitando mascarar IDOR.

## Segurança

- SQL injection: nenhuma `.raw`, `RawSQL`, `cursor.execute`, `.extra` ou SQL manual próprio; consultas usam ORM.
- XSS: autoescape mantido; artigos são texto com `linebreaks`; JSON-LD interno escapa `<`, `>` e `&` antes do único `safe` controlado.
- CSRF: login, lead e logout protegidos; testes com cliente CSRF confirmam 403 sem token.
- IDOR: tenant é buscado diretamente em `accessible_customers(user)` e recursos usam `scope_queryset`; UUID externo e PK malformado são bloqueados.
- Mass assignment: LeadForm lista campos permitidos; nenhum POST empresarial aceita role/customer/is_staff/is_superuser; POST adulterado recebe 405 e não altera privilégios.
- Inputs: nome, telefone, e-mail, limites de model e tipo de estabelecimento por choices validados server-side.
- Sessão: HttpOnly, SameSite=Lax; cookies Secure, SSL redirect e HSTS apenas em produção HTTPS.
- Hosts/origens: lista restrita, sem `*`; `CSRF_TRUSTED_ORIGINS` configurável; CORS global removido por não ser necessário.
- Headers: SecurityMiddleware, nosniff, DENY e strict-origin-when-cross-origin. CSP não implantada sem política compatível com Google Fonts.
- Senhas: validadores Django; nenhum model/log/PAV armazena senha própria.
- Logs/erros: produção força DEBUG=False; páginas 500 não exibem detalhes; não há logging customizado de credenciais, cookies, SQL ou dados pessoais.

## Multi-tenancy e papéis

Cliente A acessa A e recebe 404 em B. MASTER acessa A/B. CONSULTANT acessa apenas vínculo. CUSTOMER_ADMIN e CUSTOMER_USER ficam no próprio tenant. Usuário sem membership não recebe acesso. O middleware aceita tenant atual apenas dentre vínculos válidos. Segurança é backend, não interface.

## Configuração DEV x PRODUÇÃO

DEV: `APP_ENV=development`, HTTP local, DEBUG ativo, cookies Secure/HSTS/SSL redirect desativados, assets por finders. PRODUÇÃO: `APP_ENV=production`, DEBUG falso, SSL redirect, HSTS anual com subdomínios/preload, cookies Secure e manifest estático. Produção requer segredo forte, hosts/origens reais e `collectstatic` no processo de implantação.

## Testes e checks

27 testes automatizados aprovados, zero falhas. Cobertura: site, artigos, lead, login, logout, safe/external next, CSRF, cache, 404 seletivo, assets/PWA e matriz tenant/roles/UUID/PK/POST adulterado.

`manage.py check`: zero issues. `check --deploy` em DEV: seis avisos esperados (DEBUG/HTTPS/chave dev/cookies/HSTS). `check --deploy` em produção simulada: zero issues. `makemigrations --check`: sem mudanças.

## Arquivos criados nesta auditoria

- `apps/access_control/decorators.py`
- `apps/access_control/tests_security.py`
- `apps/core/error_views.py`
- `apps/core/tests_static.py`
- `apps/dashboard/static/dashboard/css/app.css`
- `apps/dashboard/static/dashboard/js/app.js`
- `templates/errors/400.html`, `403.html`, `404.html`, `500.html`
- patches/artefatos auditáveis de execução sob `.codex/`

## Arquivos alterados nesta auditoria

- `config/settings.py`, `config/urls.py`
- `apps/accounts/views.py`, `tests.py`, template de login
- `apps/dashboard/views.py`, template do dashboard
- `apps/access_control/views.py`
- `apps/leads/forms.py`
- `apps/website/seo.py`
- `templates/_layouts/base_app.html`
- partials `app_sidebar.html` e `app_header.html`
- `PAV.md`

## Estado e pendências reais

O localhost em `127.0.0.1:8700` está preparado para servir CSS/JS com DEV. Na implantação futura: definir `APP_ENV=production`, segredo forte, hosts/origens HTTPS reais e executar `collectstatic`. CSP pode ser avaliada futuramente com inventário completo de origens. Nenhuma outra pendência desta etapa foi identificada.

## Homologação temporária por IP/HTTP — 2026-08-12

Motivo: permitir homologação com `DEBUG=False` e acesso por IP antes da disponibilidade de domínio e certificado, sem remover o suporte futuro a HTTPS.

Arquivos alterados: `config/settings.py`, `.env.example` e este `PAV.md`. A porta do projeto permanece 8700.

Configuração temporária: `APP_ENV=production`, `SECURE_SSL_REDIRECT=False`, `SESSION_COOKIE_SECURE=False`, `CSRF_COOKIE_SECURE=False` e `SECURE_HSTS_SECONDS=0`. Essa matriz foi validada com `IS_PRODUCTION=True` e `DEBUG=False` sem redirecionamento obrigatório para HTTPS.

Configuração futura HTTPS: definir os três booleanos como `True` e `SECURE_HSTS_SECONDS=31536000`. Os defaults continuam seguros quando os overrides não são fornecidos em produção; HSTS de subdomínios/preload e demais headers foram preservados.

Validação: `manage.py check` sem issues; `manage.py makemigrations --check` sem mudanças; 27 testes executados e aprovados, zero falhas. Nenhuma migration foi criada.

## Navbar mobile — 2026-08-12

Causa: abaixo de 680px, `.navlinks` e `.nav-login` eram ocultados, mas não havia estado CSS aberto nem JavaScript associado ao botão `.burger`.

Correção: `website/js/vital-food.js` agora alterna `.nav-open`, `aria-expanded` e o rótulo Abrir/Fechar; fecha em segundo clique, links, Escape e retorno ao desktop, preservando o FAQ. No CSS, somente o breakpoint mobile recebeu layout quebrável e vertical, com `.navlinks` e `.nav-actions` visíveis no estado aberto. Entrar/Dashboard e Fale conosco permanecem disponíveis. Desktop não foi alterado e não foi criado overlay ou bloqueio de scroll.

Arquivos alterados/criados: `apps/website/static/website/css/vital-food.css`, `apps/website/static/website/js/vital-food.js`, `apps/website/tests_mobile_nav.py` e `PAV.md`.

Validação: `manage.py check` sem issues; 30 testes executados e aprovados; `node --check` aprovado; asset JavaScript retornou HTTP 200 contendo o controlador `nav-open`.
