# Passagem de trabalho — Cofre

**Atualizado:** 2026-12-19 · **Agente:** Claude (Claude Code, sessão na nuvem)
**Progresso estimado do projeto:** 85 % (web v0.1 validada pelo Luis no telemóvel; v0.2 com APK e notificações implementada, falta validar no telemóvel)

## Estado
- `index.html` v0.2.0 em `main`, servido por GitHub Pages (raiz, `.nojekyll`); o Luis confirmou que a web correu bem.
- APK v0.2.0 publicado em 2026-12-19 (execução 50520476354, sucesso): https://github.com/D3m0iG/Cofre/releases/download/v0.2.0/Cofre-0.2.0.apk
- Compilar: Actions › APK › Run workflow (a versão vem de APP_VERSION no index.html; a release é criada pelo GitHub). Enviar etiquetas a partir da sessão na nuvem falha (proxy).
- `android/`: projeto Android (Java, AGP 8.7.3, compileSdk/targetSdk 35, minSdk 26). APK gerado por `.github/workflows/apk.yml` (etiqueta `v*` → Release com `Cofre-X.Y.Z.apk`).
- Assinatura: sem segredos `COFRE_KEYSTORE_*` o APK usa chave temporária → cada versão exige desinstalar (fazer cópia antes). O modo automático bloqueou a criação dos segredos pelo agente; pendente decisão do Luis.
- Testes: `tests/test_app.py` 11/11 e `tests/test_notifications.py` 15/15 OK em 2026-12-19 (Chrome headless; notificações com ponte simulada e textos fictícios — formatos reais das apps ainda por confirmar).
- Não testado ainda: telemóvel real (S25 Ultra), partilha Web Share → Drive no Android, PDFs com outros layouts/idiomas.

## Regras do utilizador relevantes
- Regras globais: repo privado D3m0iG/global-rules (GLOBAL_RULES.md; lido no commit 886bce2).
- Nada de APK/AAB/bateria de testes sem autorização explícita do Luis.
- Uso pessoal; dados financeiros reais nunca entram no repositório (nem em testes, commits ou memória).

## Estrutura do código (index.html)
Estado persistente `S` (IndexedDB, chave `state`, versão `v:1`, `migrate()` acrescenta campos novos).
Blocos: notificações (`parseNotif`, `syncNotifications`, `acceptInbox`, `window.onNativeResume/onNativeBack`; ponte `window.CofreNative`) · armazenamento · dinheiro/câmbios · planeados · previsões/alertas · gráficos SVG · páginas (`PAGES.home/txs/plan/stats/more`) · formulários (folhas) · importação (`importStart → importMapSheet → importPreview → importCommit`; PDF: `readPdfStatement`, `parseRevolutPdf`, `parseNovoBancoPdf`) · cópias · PIN · `ACT` (ações por `data-act`).

## Próximos passos
1. Luis instala o APK, dá acesso às notificações e envia exemplos reais (Copiar exemplos) para afinar `parseNotif`.
2. Decidir a chave de assinatura estável.
3. Novos APK só com autorização explícita do Luis.
