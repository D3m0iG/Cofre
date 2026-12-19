# Passagem de trabalho — My Ledger (repo D3m0iG/Cofre)

**Atualizado:** 2026-12-19 · **Agente:** Claude (sessão na nuvem)
**Progresso estimado:** v0.3.0 publicada em APK; v0.3.1 (inclui cópia automática semanal) implementada e testada no navegador; APK v0.3.1 publicado em 2026-12-19 (execução 50540269990, mesma chave da v0.3.0 restaurada da cache): https://github.com/D3m0iG/Cofre/releases/download/v0.3.1/Cofre-0.3.1.apk

## Estado
- `index.html` v0.3.0 em `main` (GitHub Pages: https://d3m0ig.github.io/Cofre/).
- `android/`: Java, AGP 8.7.3, compileSdk/targetSdk 35, minSdk 26, `applicationId com.d3m0ig.cofre` (não mudar), nome «My Ledger».
- APK: Actions › APK › Run workflow (`publicar=false` só testa). A versão vem de `APP_VERSION`. Com `publicar=true` falha de propósito se faltar o segredo da chave.
- Assinatura: a pedido do Luis, sem segredos. O workflow cria a chave na 1.ª compilação e guarda-a na cache do Actions (`myledger-keystore-v1`, privada ao repositório); `keep-key.yml` corre todas as semanas para a cache não expirar (expira após 7 dias sem uso; o GitHub desliga tarefas agendadas após 60 dias sem atividade no repositório → nesse caso a chave pode perder-se). NÃO adicionar os segredos `COFRE_KEYSTORE_*` (teriam prioridade e mudariam a assinatura). A pasta Transferências › MyLedger-chave (chave criada antes) deixou de ser usada. A v0.2.0 usou chave temporária → a v0.3.0 exige desinstalar uma vez.
- Testes 2026-12-19: test_app 11/11, test_notifications 15/15, test_v3 31/31, test_v31 23/23 (Chrome headless). Não testado: telemóvel real, código Java só compilado no CI.

## Regras do utilizador
- Regras globais: D3m0iG/global-rules (lido no commit 886bce2), regra 5.1 de open source aplicada (dependências registadas no README).
- APK/AAB só com autorização explícita. Dados financeiros reais nunca no repositório.

## Estrutura (index.html)
Estado `S` em IndexedDB (`cofre-financas`/`state`); `migrate()` + `postMigrate()` (v3: cripto→transferências, nomes limpos, arredondamentos). Módulos: dinheiro · planeados · previsões · gráficos · páginas · formulários · importação (CSV/Excel/PDF) · cópias · PIN/biometria · notificações (`parseNotif`, `syncNotifications`) · v0.3.0 (investimentos `invUnits/invValue/fetchPrices`, `linkRoundups`, `cleanPayee`, `uncatGroups`, `detectSubs`, `findDups`, `insights`, `calendarView`, `txParts`, `buildReminders`, `pushNative`). Ponte Android: `window.CofreNative`.

- Cópia automática: `MainActivity` → `chooseBackupFile`/`writeBackup` (modo "wt" e recurso a "w"); falta confirmar no telemóvel que o Google Drive aceita reescrever o mesmo ficheiro.

## Próximos passos
2. Luis desinstala a v0.2.0 (depois de guardar cópia), instala a v0.3.0, restaura, acerta a quantidade de ADA e o total investido.
3. Afinar com feedback real (notificações, preços, widget).
