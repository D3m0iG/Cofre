# Cofre
App pessoal de finanças (uso pessoal do Luis). Inspirada nas funções da Wallet (BudgetBakers), sem copiar marca, design ou código.

**Versão atual:** 0.1.0 (HTML) · **Abrir:** https://d3m0ig.github.io/Cofre/ (GitHub Pages)

## Como funciona
- Um único ficheiro `index.html`, sem servidor e sem dependências obrigatórias.
- Os dados ficam **só no dispositivo** (IndexedDB do navegador; recurso a localStorage).
- Cópia de segurança: Mais › Guardar cópia no Drive (partilha do Android → Drive; ou transferência do ficheiro `.json`). Restaurar em Mais › Restaurar cópia.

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
| 2026-12-19 | APK previsto com Capacitor (mesmo código HTML) + plugin nativo de notificações. |

## Bibliotecas externas (carregadas só quando necessárias, não incluídas no repositório)
| Biblioteca | Versão | Licença | Origem | Uso |
|---|---|---|---|---|
| pdf.js (Mozilla) | 6.2.108 | Apache-2.0 | https://cdn.jsdelivr.net/npm/pdfjs-dist@6.2.108/ | Ler extratos PDF |
| SheetJS Community | 0.18.5 | Apache-2.0 | https://cdn.jsdelivr.net/npm/xlsx@0.18.5/ | Ler extratos Excel |
| Câmbios BCE (Frankfurter) | — | dados públicos | https://api.frankfurter.app | Atualizar câmbios (opcional) |

Gráficos, leitura de CSV e restante interface foram escritos de raiz (sem dependências).

## Testes
`python3 tests/test_app.py` (Playwright + Chrome), apenas com dados fictícios em `tests/`.
Os leitores de PDF foram validados em 2026-12-19 com extratos reais (contagens e totais iguais aos dos extratos); esses ficheiros **não** estão no repositório.

## Roteiro
1. Luis testa a v0.1 no telemóvel (GitHub Pages).
2. Afinar regras/categorias com extratos reais e o feedback dele.
3. APK com Capacitor: leitura de notificações (Revolut, Google Wallet, Novo Banco), cópia automática, ícone e nome definitivos.
