# Passagem de trabalho — Cofre

**Atualizado:** 2026-12-19 · **Agente:** Claude (Claude Code, sessão na nuvem)
**Progresso estimado do projeto:** 60 % (versão HTML completa e testada; falta teste no telemóvel, APK e notificações)

## Estado
- `index.html` v0.1.0 em `main`, servido por GitHub Pages (raiz, `.nojekyll`).
- Testes: `tests/test_app.py` — 11/11 OK em 2026-12-19 (Chrome headless, ecrã 412×900).
- Não testado ainda: telemóvel real (S25 Ultra), partilha Web Share → Drive no Android, PDFs com outros layouts/idiomas.

## Regras do utilizador relevantes
- Regras globais: repo privado D3m0iG/global-rules (GLOBAL_RULES.md; lido no commit 886bce2).
- Nada de APK/AAB/bateria de testes sem autorização explícita do Luis.
- Uso pessoal; dados financeiros reais nunca entram no repositório (nem em testes, commits ou memória).

## Estrutura do código (index.html)
Estado persistente `S` (IndexedDB, chave `state`, versão `v:1`, `migrate()` acrescenta campos novos).
Blocos: armazenamento · dinheiro/câmbios · planeados · previsões/alertas · gráficos SVG · páginas (`PAGES.home/txs/plan/stats/more`) · formulários (folhas) · importação (`importStart → importMapSheet → importPreview → importCommit`; PDF: `readPdfStatement`, `parseRevolutPdf`, `parseNovoBancoPdf`) · cópias · PIN · `ACT` (ações por `data-act`).

## Próximos passos
1. Recolher feedback do Luis após teste no telemóvel.
2. Se a partilha para o Drive falhar no Android, oferecer transferência do ficheiro como alternativa principal.
3. Planear APK (Capacitor + NotificationListenerService) — só com autorização.
