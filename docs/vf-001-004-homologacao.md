# VitalFood — VF-001 a VF-004

Base homologada: `276d09d0e79ff87445f6f348ca3db22de10493ff` (main).
Este documento não autoriza implantação. O ambiente efetivo de produção deve ser
comparado com a base Git antes de qualquer merge ou migração.

## VF-001 — Interface pública

- Nota de depoimento em cinco estrelas, mantendo o número original e texto
  acessível. Uma nota não cadastrada continua sem apresentação.
- CTA com título branco e alternativa de e-mail apenas quando o endereço
  institucional está configurado. Botões já configurados são preservados.
- Rodapé com ícones vetoriais de redes sociais, texto visível e URLs já cadastradas.

## VF-002 — Dashboard

- Novo campo opcional Nome público do autor no artigo. A FK do autor real e as
  permissões administrativas não são alteradas. Sem pseudônimo: nome completo,
  ou Equipe VitalFood caso o nome esteja vazio, sem divulgar o login.
- A migração de artigo acrescenta uma coluna; não altera vinculações existentes.
- Orientação para imagens: redimensionar antes de enviar, por exemplo usando
  https://www.iloveimg.com/pt/redimensionar-imagem; seguir os tamanhos mostrados
  no formulário. Não foi adicionada dependência nem processamento automático de
  imagens. Evitar enviar imagens sensíveis a ferramentas externas.
- Conferir os perfis de consultoria no banco real sem criar duplicatas.

## VF-003 — Registro de estabelecimentos

A estrutura versionada contém cadastro vinculado ao cliente, identificador
público UUID, slug único por cliente, dados de identificação, contato, endereço e
observações. O CRUD administrativo usa a guarda de função administrativa;
a listagem de cliente passa por filtragem de permissões de associação.

Pendência de revisão: a tela inicial do Dashboard usa consultas globais a
clientes, estabelecimentos, leads e consultorias e verifica autenticação,
mas não a função administrativa. A regra de visibilidade das funções não
administrativas precisa ser definida e testada. A política de acesso ao
cadastro deve ser conferida no ambiente real, inclusive no banco: RLS/FORCE
quando aplicável, papéis sem BYPASSRLS, privilégios e isolamento entre clientes.
Nenhuma alteração de schema de estabelecimento foi incorporada nesta proposta.

## VF-004 — Domínio e produção

Pendente: domínio oficial, endereço de e-mail de atendimento e pseudônimo,
conferência do código real, DNS, certificado e revisão de Nginx/Django/PWA.
Não modificar produção sem aprovação específica. Antes da aplicação,
realizar backup privado verificável do banco, código, configuração e mídia,
comparar versões, testar restauração e homologar em ambiente isolado.
Conferir os hosts permitidos, origens CSRF, HTTPS, URLs canônicas, sitemap,
manifesto e acesso administrativo. Não registrar credenciais no Git.

## Validação isolada

- Django check: OK.
- Makemigrations --check --dry-run: sem alterações faltantes.
- Base original: 141 testes aprovados.
- Versão proposta: 146 testes aprovados (5 novos).
- Migração com artigo preexistente em SQLite: título, conteúdo, slug e
  vínculo do autor preservados; pseudônimo inicialmente vazio.
- Pendente: renderização visual em navegador funcional, homologação em PostgreSQL
  real ou cópia restaurada e verificação da configuração em produção.

Não houve deploy, alteração de DNS, alteração da VPS ou migração de produção.
