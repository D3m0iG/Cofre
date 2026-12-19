"""Testes de ponta a ponta do Cofre (Playwright + Chrome), só com dados fictícios.

Uso:  python3 tests/test_app.py [caminho_do_chrome]
Cobre: saldos iniciais, despesa, transferência, pagamento planeado, orçamento,
objetivo, dívida, importação CSV Revolut/Novo Banco (incl. Windows-1252),
deteção de duplicados, ligação a pagamento planeado, transferência entre contas,
cópia de segurança, exportação CSV e persistência após recarregar.
"""
import asyncio, sys, pathlib
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).resolve().parent
URL = HERE.parent.joinpath('index.html').as_uri()
CHROME = sys.argv[1] if len(sys.argv) > 1 else '/usr/bin/google-chrome'
fails = []

def check(name, cond, extra=''):
    print(('OK   ' if cond else 'FALHA ') + name + (f' ({extra})' if extra else ''))
    if not cond: fails.append(name)

async def importar(pg, f):
    await pg.click('[data-act=nav][data-p=more]')
    async with pg.expect_file_chooser() as fc: await pg.click('text=Importar extrato')
    await (await fc.value).set_files(str(HERE / f)); await pg.wait_for_timeout(400)
    await pg.click('#iNext'); await pg.wait_for_timeout(300)
    return await pg.eval_on_selector_all('#ov .tag', 'e=>e.map(x=>x.textContent)')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={'width': 412, 'height': 900}, accept_downloads=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(500)
        # saldos iniciais
        await pg.click('text=Definir saldos')
        for i, v in zip(await pg.query_selector_all('#ov [data-acc]'), ['2500', '900', '40']): await i.fill(v)
        await pg.click('#obOk'); await pg.wait_for_timeout(200)
        # despesa + modelo
        await pg.click('[data-act=newTx]'); await pg.fill('#tAmt', '12,40')
        await pg.click('.catb:has-text("Alimentação")'); await pg.click('.pill:has-text("Restaurantes")')
        await pg.fill('#tPayee', 'Tasca Teste'); await pg.check('#tTpl'); await pg.click('[data-act=saveTx]')
        # transferência Novo Banco -> Revolut
        await pg.click('[data-act=newTx]'); await pg.click('[data-act=txType][data-t=transfer]')
        await pg.fill('#tAmt', '100'); await pg.click('[data-act=saveTx]')
        # pagamento planeado Netflix
        await pg.click('[data-act=nav][data-p=home]'); await pg.click('[data-act=goPlan][data-t=planned]')
        await pg.click('button:has-text("＋ Novo")'); await pg.fill('#pName', 'Netflix'); await pg.fill('#pAmt', '13,99')
        await pg.fill('#pNext', '2026-12-05'); await pg.select_option('#pAcc', label='Revolut')
        opts = await pg.eval_on_selector('#pCat', 's=>[...s.options].map(o=>[o.value,o.text])')
        await pg.select_option('#pCat', [o for o in opts if 'Subscri' in o[1]][0][0]); await pg.click('#pSave')
        # orçamento, objetivo, dívida
        await pg.click('[data-act=planTab][data-t=budgets]'); await pg.click('button:has-text("＋ Novo")')
        await pg.fill('#bAmt', '100'); await pg.click('#ov .pill:has-text("Alimentação")'); await pg.click('#bSave')
        await pg.click('[data-act=planTab][data-t=goals]'); await pg.click('button:has-text("＋ Novo")')
        await pg.fill('#gName', 'Fundo'); await pg.fill('#gT', '5000'); await pg.fill('#gS', '1200'); await pg.click('#gSave')
        await pg.click('[data-act=planTab][data-t=debts]'); await pg.click('button:has-text("＋ Nova")')
        await pg.fill('#dP', 'Amigo'); await pg.fill('#dA', '50'); await pg.click('#dSave')
        # importações
        t = await importar(pg, 'revolut.csv'); check('Revolut CSV: 4 novos e Netflix ligado', '4 novos' in t and any('Netflix' in x for x in t), t)
        await pg.click('#iGo'); await pg.wait_for_timeout(300)
        t = await importar(pg, 'revolut.csv'); check('Reimportação deteta duplicados', '0 novos' in t, t[:2])
        await pg.mouse.click(200, 20)
        t = await importar(pg, 'novobanco.csv'); check('Novo Banco CSV (Windows-1252, débito/crédito)', '3 novos' in t, t)
        await pg.click('#iGo'); await pg.wait_for_timeout(300)
        t = await importar(pg, 'nb2.csv'); check('Carregamento junta-se numa transferência', any('transferências entre contas' in x for x in t), t)
        await pg.click('#iGo'); await pg.wait_for_timeout(300)
        bal = await pg.evaluate('S.accounts.map(a=>accBalance(a))')
        check('Saldos corretos', bal == [3151.25, 1880.71, 40], bal)
        cats = await pg.evaluate('S.txs.filter(t=>t.payee==="Continente").map(t=>catLabel(catById(t.categoryId)))')
        check('Regra automática (Continente → Supermercado)', cats == ['Alimentação › Supermercado'], cats)
        # cópia e exportação
        await pg.click('[data-act=nav][data-p=more]')
        async with pg.expect_download() as dl: await pg.click('text=Guardar cópia no Drive')
        check('Cópia de segurança transferida', (await dl.value).suggested_filename.startswith('myledger-copia-'))
        async with pg.expect_download() as dl: await pg.click('text=Exportar movimentos')
        check('Exportação CSV', (await dl.value).suggested_filename.endswith('.csv'))
        # persistência
        n = await pg.evaluate('S.txs.length'); await pg.reload(); await pg.wait_for_timeout(600)
        check('Dados persistem após recarregar', await pg.evaluate('S.txs.length') == n)
        check('Netflix avançou para janeiro', await pg.evaluate('S.planned[0].next') == '2027-01-05')
        for page in ['home', 'txs', 'stats', 'more']:
            await pg.click(f'[data-act=nav][data-p={page}]')
        check('Sem erros de JavaScript', not errs, errs)
        await b.close()
    print('\n' + ('TUDO OK' if not fails else f'{len(fails)} FALHA(S): {fails}'))
    sys.exit(1 if fails else 0)

asyncio.run(main())
