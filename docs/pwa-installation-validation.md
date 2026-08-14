# Validação manual da instalação PWA

Use HTTPS ou `127.0.0.1:8700`, limpe `vitalfood_pwa_install_dismissed_at` antes de repetir e confirme que o modo standalone nunca mostra o modal.

| Plataforma | Resultado esperado |
|---|---|
| Chrome desktop / Edge | Modal somente após `beforeinstallprompt`; “Instalar VitalFood” abre o prompt nativo. |
| Chrome Android / Edge Android | Prompt nativo quando emitido; caso contrário, instrução curta pelo menu após o carregamento. |
| Samsung Internet | Menu ☰ → Adicionar página a → Tela inicial. |
| Safari iPhone/iPad | Modal após o layout: Compartilhar → Adicionar à Tela de Início → Adicionar. |
| Safari 17+ macOS | Arquivo → Adicionar ao Dock → Adicionar. |
| Firefox Android | Menu ⋮ → Instalar. |
| Firefox desktop | Nenhum modal automático. |
| PWA instalada | Nenhum modal em qualquer navegador. |

Ao escolher “Agora não”, confirme a chave no `localStorage` e a supressão por sete dias. Confirme também os eventos `pwa_install_prompt` e `pwa_installed` no `dataLayer`, sem dados pessoais.
