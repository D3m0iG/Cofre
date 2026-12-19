# Cofre
App pessoal de finanças (uso pessoal do Luis). Inspirada nas funções da Wallet (BudgetBakers), sem copiar marca, design ou código.

**Versão atual:** 0.2.0 · **Web:** https://d3m0ig.github.io/Cofre/ · **APK:** página [Releases](https://github.com/D3m0iG/Cofre/releases)

## Como funciona
- Um único ficheiro `index.html`, sem servidor e sem dependências obrigatórias.
- Os dados ficam **só no dispositivo** (IndexedDB do navegador; recurso a localStorage).
- Cópia de segurança: Mais › Guardar cópia no Drive (partilha do Android → Drive; ou transferência do ficheiro `.json`). Restaurar em Mais › Restaurar cópia.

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
| 2026-12-19 | APK compilado no GitHub Actions (repositório público, sem custo), só com etiqueta `v*` ou execução manual. |

## Bibliotecas externas (carregadas só quando necessárias, não incluídas no repositório)
| Biblioteca | Versão | Licença | Origem | Uso |
|---|---|---|---|---|
| pdf.js (Mozilla) | 6.2.108 | Apache-2.0 | https://cdn.jsdelivr.net/npm/pdfjs-dist@6.2.108/ | Ler extratos PDF |
| androidx.webkit / androidx.core | 1.12.1 / 1.13.1 | Apache-2.0 | Google Maven | APK: WebViewAssetLoader, FileProvider, insets |
| SheetJS Community | 0.18.5 | Apache-2.0 | https://cdn.jsdelivr.net/npm/xlsx@0.18.5/ | Ler extratos Excel |
| Câmbios BCE (Frankfurter) | — | dados públicos | https://api.frankfurter.app | Atualizar câmbios (opcional) |

Gráficos, leitura de CSV e restante interface foram escritos de raiz (sem dependências).

## Testes
`python3 tests/test_app.py` e `python3 tests/test_notifications.py` (Playwright + Chrome; o segundo simula a ponte Android), apenas com dados fictícios.
Os leitores de PDF foram validados em 2026-12-19 com extratos reais (contagens e totais iguais aos dos extratos); esses ficheiros **não** estão no repositório.

## Roteiro
1. Luis testa a v0.1 no telemóvel (GitHub Pages).
2. Afinar regras/categorias com extratos reais e o feedback dele.
3. Afinar a leitura com notificações reais (Mais › Leitura de notificações › Copiar exemplos).
4. Chave de assinatura estável (segredos `COFRE_KEYSTORE_B64` e `COFRE_KEYSTORE_PASSWORD`) para atualizar sem desinstalar.
