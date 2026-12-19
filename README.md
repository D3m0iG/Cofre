# My Ledger (repositório Cofre)
App pessoal de finanças (uso pessoal do Luis). Inspirada nas funções da Wallet (BudgetBakers), sem copiar marca, design ou código.

**Versão atual:** 0.3.1 · **Web:** https://d3m0ig.github.io/Cofre/ · **APK:** página [Releases](https://github.com/D3m0iG/Cofre/releases)

## Como funciona
- Um único ficheiro `index.html`, sem servidor e sem dependências obrigatórias.
- Os dados ficam **só no dispositivo** (IndexedDB do navegador; recurso a localStorage).
- Cópia de segurança: Mais › Guardar cópia no Drive (partilha do Android → Drive; ou transferência do ficheiro `.json`). Restaurar em Mais › Restaurar cópia.

## Novidades v0.3.1
- **Transferências entre contas minhas**: o nome do utilizador (guardado só no dispositivo, pedido num cartão do Início ou em Mais) é reconhecido na descrição de extratos e notificações → transferência Novo Banco ↔ Revolut (conta do outro lado configurável); dados antigos convertidos e os dois lados juntos; botão manual em «Por categorizar» e no formulário.
- **Sem duplicados** ao importar o outro lado de uma transferência já registada (estado «já registado como transferência»; as chaves de importação começam pelo id da conta).
- Categorias **Apostas** e **Prémios de apostas**, com regras para sites de apostas.
- **Cópia automática semanal** (APK): ficheiro escolhido uma vez (ex.: Google Drive, via Storage Access Framework com permissão persistente), reescrito ao abrir/voltar à app quando passaram 7 dias; últimas 4 cópias guardadas também dentro da app. O lembrete semanal de cópia desliga-se quando a automática está ativa.
- «Por categorizar»: escolher «Outros» confirma a categoria (`catOk`); categorizar cada movimento de um grupo e **Aplicar todas as escolhas** de uma vez.

## Novidades v0.3.0
- Novo nome **My Ledger** e ícone novo (o `applicationId` continua `com.d3m0ig.cofre` e a base de dados `cofre-financas`, para manter dados e atualizações).
- **Investimentos (cripto)**: conta do tipo investimento (Cardano por defeito). Compras na *Revolut Digital Assets*, incluindo arredondamentos, passam a transferências Revolut → Cardano (não contam como gasto). Quantidade em ADA = último acerto manual + compras posteriores ao preço do dia (CoinGecko, API pública sem chave, com atribuição). Valor de mercado, investido, ganho, evolução; Início mostra Disponível e Património.
- **Arredondamentos** ligados à compra («Continente −12,59 € · +0,41 € 🪙») e escondidos da lista (resumo por período).
- **Nomes de lojas limpos** (marcas conhecidas, valores e máscaras de cartão removidos, maiúsculas) e renomear «em todos e nos próximos» (aliases).
- **Por categorizar**: grupos por descrição, uma categoria aplica-se a todos e cria regra.
- **Subscrições detetadas** → pagamentos planeados num toque.
- **Verificar duplicados**; **resumo do mês** (comparação com o mesmo período do mês anterior); **calendário** em Movimentos; **dividir um movimento por categorias** (orçamentos e estatísticas usam as partes); gráfico do saldo começa no primeiro movimento.
- Barra de baixo: Início, Movimentos, +, **Estatísticas**, Mais; Planear passou para atalhos no Início (e Mais).
- APK: **alertas** (pagamentos no dia anterior às 9h, orçamento a 80 %/100 %, cópia semanal), **impressão digital** com PIN de recurso, **widget** (disponível, gasto do mês, património, botão +), canal de notificações, reagendamento após reiniciar.
- Assinatura estável sem trabalho para o Luis: o workflow cria a chave na 1.ª compilação e guarda-a na cache do Actions (`myledger-keystore-v1`); `keep-key.yml` (semanal) impede que a cache expire. Se existirem os segredos `COFRE_KEYSTORE_*`, têm prioridade (mudariam a assinatura: não os adicionar sem planear).

## Novidades v0.2.0 (APK Android)
- App Android (`android/`): WebView com a mesma `index.html` (servida por `WebViewAssetLoader` em `https://appassets.androidplatform.net`), ícone adaptativo, barras do sistema e teclado tratados, botão voltar fecha folhas.
- **Leitura de notificações** (`BankNotificationListener`): só apps de bancos/pagamentos (Revolut, Google Wallet, Novo Banco, MB Way, outros bancos) e só notificações com valor. Fila local → a app interpreta valor, loja, conta e tipo; ignora saldos, promoções e recusados; junta avisos repetidos (ex.: Google Wallet + Revolut); deteta movimentos já registados; liga a pagamentos planeados. Caixa «pagamentos detetados» no Início ou registo automático (Mais › Leitura de notificações).
- Cópia de segurança e CSV pela partilha do Android (Drive, etc.).
- Os dados da versão web não passam sozinhos para o APK: exportar a cópia na web e restaurá-la no APK.

## Funcionalidades (v0.1.0)
- Contas (Novo Banco, Revolut, Dinheiro por defeito), várias moedas, saldo inicial, corrigir saldo (ajuste fora das estatísticas), arquivar.
- Movimentos: despesa, receita, transferência; categorias e subcategorias editáveis; descrição, nota, etiquetas, forma de pagamento, foto do recibo; duplicar; modelos.
- Regras automáticas de categoria (palavras inteiras), pré-carregadas com lojas comuns PT/NL e aprendidas ao escolher/corrigir categorias.
- Pagamentos planeados (diário/semanal/mensal/anual/uma vez): lembrete «por confirmar» ou registo automático; entram na previsão do saldo.
- Orçamentos (semanal/mensal/anual, por categorias) com avisos de 80 %, ultrapassado e «ao ritmo atual vais ultrapassar».
- Objetivos de poupança (com valor mensal necessário até à data limite) e dívidas (emprestei/pedi, pagamentos parciais).
- Início: saldo total, contas, mês atual, previsão para o fim do mês, gastos por categoria, evolução do saldo, próximos pagamentos, últimos movimentos.
- Estatísticas: períodos, despesas por categoria com detalhe por subcategoria, receitas, entradas vs saídas (6 meses), saldo 90 dias, onde gastas mais, etiquetas.
- Importação de extratos: CSV (deteção de separador, cabeçalho e codificação UTF-8/Windows-1252), Excel e **PDF da Revolut e do Novo Banco**.
  - Deteta já importados, possíveis duplicados de movimentos manuais, transferências entre contas (ex.: carregamento Revolut a partir do Novo Banco) e cobranças de pagamentos planeados (marca como pago).
  - PDF: propõe acertar o saldo da conta pelo saldo final do extrato.
- Exportar movimentos em CSV; PIN de 4 dígitos (bloqueia após 1 min em segundo plano); tema claro/escuro.

## Decisões
| Data | Decisão |
|---|---|
| 2026-12-19 | Só para o Luis (sem partilha nem servidor); investimentos fora do âmbito. |
| 2026-12-19 | Começar em HTML para testar rápido; leitura de notificações só na versão APK. |
| 2026-12-19 | Sem conta Google: basta exportar a cópia para o Drive. |
| 2026-12-19 | Opção C (app própria) em vez de usar ou fazer fork do Cashew (Flutter, GPL-3.0). |
| 2026-12-19 | APK com projeto Android próprio e mínimo (WebView + serviço de notificações) em vez de Capacitor: menos dependências, mesmo `index.html`. |
| 2026-12-19 | v0.3.0: todas as melhorias propostas exceto ícones desenhados (15); cripto como transferência para conta de investimento com acompanhamento de quantidade e valor; arredondamento normal; só Cardano; sem lembrete de acerto. |
| 2026-12-19 | Nome «My Ledger» e ícone enviado pelo Luis. |
| 2026-12-19 | APK compilado no GitHub Actions (repositório público, sem custo), só com etiqueta `v*` ou execução manual. |

## Bibliotecas externas (carregadas só quando necessárias, não incluídas no repositório)
| Biblioteca | Versão | Licença | Origem | Uso |
|---|---|---|---|---|
| pdf.js (Mozilla) | 6.2.108 | Apache-2.0 | https://cdn.jsdelivr.net/npm/pdfjs-dist@6.2.108/ | Ler extratos PDF |
| androidx.webkit / androidx.core | 1.12.1 / 1.13.1 | Apache-2.0 | Google Maven | APK: WebViewAssetLoader, FileProvider, insets |
| SheetJS Community | 0.18.5 | Apache-2.0 | https://cdn.jsdelivr.net/npm/xlsx@0.18.5/ | Ler extratos Excel |
| CoinGecko (API pública sem chave) | v3 | Termos CoinGecko; atribuição obrigatória (link «Preços: CoinGecko» na conta de investimento) | https://api.coingecko.com/api/v3 | Preço atual e histórico do Cardano |
| Ícone «attach_money» (Material Icons) | — | Apache-2.0 | Google | Ícone das notificações |
| Câmbios BCE (Frankfurter) | — | dados públicos | https://api.frankfurter.app | Atualizar câmbios (opcional) |

Gráficos, leitura de CSV e restante interface foram escritos de raiz (sem dependências).

## Testes
`python3 tests/test_app.py`, `tests/test_notifications.py`, `tests/test_v3.py` e `tests/test_v31.py` (Playwright + Chrome; ponte Android e CoinGecko simuladas), apenas com dados fictícios.
Os leitores de PDF foram validados em 2026-12-19 com extratos reais (contagens e totais iguais aos dos extratos); esses ficheiros **não** estão no repositório.

## Roteiro
1. Luis testa a v0.1 no telemóvel (GitHub Pages).
2. Afinar regras/categorias com extratos reais e o feedback dele.
3. Afinar a leitura com notificações reais (Mais › Leitura de notificações › Copiar exemplos).
4. Validar no telemóvel: widget, alertas, impressão digital e preços do Cardano.
