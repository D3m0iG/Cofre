"""Testes das funcionalidades da v0.3.0 (dados fictícios; ponte Android e CoinGecko simuladas)."""
import asyncio, sys, pathlib, json, time
from datetime import date, timedelta
from playwright.async_api import async_playwright
HERE = pathlib.Path(__file__).resolve().parent
URL = HERE.parent.joinpath('index.html').as_uri()
CHROME = sys.argv[1] if len(sys.argv) > 1 else '/usr/bin/google-chrome'
T = date.today(); D1 = (T - timedelta(days=3)).isoformat(); D2 = (T - timedelta(days=2)).isoformat()
CSV = f"""Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance
CARD_PAYMENT,Current,{D1} 12:00:00,{D1} 13:00:00,Continente,-12.59,0.00,EUR,COMPLETED,100
TRANSFER,Current,{D1} 12:00:05,{D1} 13:00:00,Transfer to Revolut Digital Assets,-0.41,0.00,EUR,COMPLETED,99.59
TRANSFER,Current,{D2} 10:00:00,{D2} 10:00:01,Transfer to Revolut Digital Assets,-20.00,0.00,EUR,COMPLETED,79.59
CARD_PAYMENT,Current,{D2} 11:00:00,{D2} 12:00:00,Google Google Play Ap 12,-12.99,0.00,EUR,COMPLETED,66.60
"""
(HERE / '_v3_revolut.csv').write_text(CSV)
MOCK = """window.__rem=[];window.__notify=[];window.__widget=null;window.__shared=[];
window.CofreNative={getNotifications:()=>'[]',clearNotifications:()=>{},hasNotificationAccess:()=>true,openNotificationAccess:()=>{},
 shareFile:(n)=>window.__shared.push(n),scheduleReminders:j=>window.__rem=JSON.parse(j),notifyNow:(t,x)=>window.__notify.push(t),
 updateWidget:j=>window.__widget=JSON.parse(j),notificationsAllowed:()=>true,requestNotificationPermission:()=>{},canBiometric:()=>true,authenticate:()=>setTimeout(()=>onBioResult(true),10)};"""
fails = []
def check(name, cond, extra=''):
    print(('OK   ' if cond else 'FALHA ') + name + (f' ({extra})' if extra else '')); cond or fails.append(name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={'width': 412, 'height': 900}, device_scale_factor=2)
        async def gecko(route):
            u = route.request.url
            if 'simple/price' in u: body = {'cardano': {'eur': 0.5}}
            else: body = {'prices': [[int(time.mktime((T - timedelta(days=i)).timetuple())) * 1000, 0.5] for i in range(10)]}
            await route.fulfill(status=200, body=json.dumps(body), headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'})
        await ctx.route('https://api.coingecko.com/**', gecko)
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(600)
        check('Nome My Ledger no título', 'My Ledger' in await pg.title())
        check('Estatísticas na barra de baixo', await pg.query_selector('nav.bot [data-p=stats]') is not None and await pg.query_selector('nav.bot [data-p=plan]') is None)
        check('Atalhos de Planear no Início', len(await pg.query_selector_all('.tile[data-act=goPlan]')) == 4)
        # nomes limpos
        names = await pg.evaluate("['Google Google Play Ap 12,99 Eur','Chatgpt','COMPRA PINGO DOCE LISBOA','FOKKER ELMO BV','Pagamento 5,00 Eur Loja'].map(cleanPayee)")
        check('Nomes de lojas limpos', names[:4] == ['Google Play', 'ChatGPT', 'Pingo Doce', 'Fokker Elmo Bv'], names)
        # importação com arredondamento e compra manual de cripto
        await pg.click('[data-act=nav][data-p=more]')
        async with pg.expect_file_chooser() as fc: await pg.click('text=Importar extrato')
        await (await fc.value).set_files(str(HERE / '_v3_revolut.csv')); await pg.wait_for_timeout(400)
        await pg.click('#iNext'); await pg.wait_for_timeout(300)
        tags = await pg.eval_on_selector_all('#ov .tag', 'e=>e.map(x=>x.textContent)')
        check('Pré-visualização mostra cripto', any('para cripto' in t for t in tags), tags[:4])
        await pg.click('#iGo'); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""()=>{const inv=invAccount();const tr=S.txs.filter(t=>t.toAccountId===(inv&&inv.id));const cont=S.txs.find(t=>t.payee==='Continente');
          return {inv:inv&&inv.name,n:tr.length,rnd:tr.filter(t=>t.isRoundup).length,linked:!!(cont&&cont.roundupId),gp:S.txs.some(t=>t.payee==='Google Play'),
          exp:sums(monthBounds(0)[0],today()).exp,units:invUnits(inv),val:invValue(inv),price:inv.lastPrice,rev:accBalance(accByName('revolut'))}}""")
        print('   ', r)
        check('Conta Cardano criada com 2 transferências', r['inv'] == 'Cardano' and r['n'] == 2, r)
        check('Arredondamento ligado à compra', r['rnd'] == 1 and r['linked'])
        check('Cripto não conta como gasto', abs(r['exp'] - 25.58) < 0.01, r['exp'])
        check('Preço da CoinGecko e quantidade estimada', r['price'] == 0.5 and abs(r['units'] - 40.82) < 0.01, r['units'])
        check('Saldo Revolut inclui o que foi para cripto', abs(r['rev'] - (-45.99)) < 0.01, r['rev'])
        # lista esconde arredondamentos
        await pg.click('[data-act=nav][data-p=txs]'); await pg.wait_for_timeout(200)
        check('Movimentos escondem arredondamentos', 'arredondamento' in (await pg.inner_text('#main')).lower() and await pg.query_selector('[data-act=showRoundups]') is not None)
        sub = await pg.inner_text('#main')
        check('Compra mostra o arredondamento', '0,41' in sub)
        # acertar quantidade
        inv_id = await pg.evaluate('invAccount().id')
        await pg.evaluate(f"accDetail('{inv_id}')"); await pg.wait_for_timeout(200)
        await pg.fill('#iUnits', '1000'); await pg.click('#iUnitsOk'); await pg.wait_for_timeout(200)
        v = await pg.evaluate('[invUnits(invAccount()),invValue(invAccount()),patrimonio()-totalBalance()]')
        check('Acertar quantidade: 1000 ADA = 500 €', abs(v[0] - 1000) < 1e-6 and abs(v[1] - 500) < 0.01 and abs(v[2] - 500) < 0.01, v)
        await pg.screenshot(path='/home/claude/test/v3-invest.png'); await pg.evaluate('closeSheet()')
        # migração de dados antigos (cripto como despesa)
        await pg.evaluate("""async()=>{const st=JSON.parse(JSON.stringify(S));delete st.v3;st.accounts=st.accounts.filter(a=>a.kind!=='invest');st.txs=st.txs.filter(t=>t.type!=='transfer');
          const c=st.categories.find(x=>x.name==='Cripto e investimentos');const r=st.accounts.find(a=>a.name==='Revolut');
          st.txs.push({id:'old1',type:'expense',amount:0.41,accountId:r.id,categoryId:c.id,date:today(),payee:'Transfer to Revolut Digital Assets',labels:[]});
          st.txs.push({id:'old2',type:'expense',amount:3.59,accountId:r.id,categoryId:st.categories.find(x=>x.name==='Subscrições').id,date:today(),payee:'Chatgpt',labels:[]});
          S=st;clearTimeout(saveT);await Store.set('state',st)}""")
        await pg.reload(); await pg.wait_for_timeout(800)
        m = await pg.evaluate("()=>{const o=S.txs.find(t=>t.id==='old1');const g=S.txs.find(t=>t.id==='old2');return [o.type,!!invAccount(),o.isRoundup,o.roundupOf===g.id,g.payee]}")
        check('Migração: cripto antigo vira transferência e liga ao arredondamento', m == ['transfer', True, True, True, 'ChatGPT'], m)
        # por categorizar
        await pg.evaluate("""()=>{const o=S.categories.find(c=>c.name==='Outros'&&!c.parent);for(let i=0;i<3;i++)S.txs.push({id:'u'+i,type:'expense',amount:5+i,accountId:S.accounts[0].id,categoryId:o.id,date:today(),payee:'Loja Xpto',labels:[]});save();render()}""")
        await pg.wait_for_timeout(300)
        check('Início avisa movimentos sem categoria', await pg.query_selector('[data-act=uncat]') is not None)
        await pg.click('[data-act=uncat]'); await pg.wait_for_timeout(200)
        idx = await pg.evaluate("UI.ug.findIndex(g=>g.payee==='Loja Xpto')")
        opts = await pg.eval_on_selector(f'#ov [data-ug="{idx}"]', 's=>[...s.options].map(o=>[o.value,o.text])')
        await pg.select_option(f'#ov [data-ug="{idx}"]', [o for o in opts if 'Roupa' in o[1]][0][0])
        await pg.click(f'#ov [data-act=uncatApply][data-i="{idx}"]'); await pg.wait_for_timeout(200)
        u = await pg.evaluate("[S.txs.filter(t=>t.payee==='Loja Xpto').map(t=>catById(t.categoryId).name),guessCategory('Loja Xpto','expense')&&catById(guessCategory('Loja Xpto','expense')).name]")
        check('Por categorizar aplica a todos e aprende', u == [['Roupa', 'Roupa', 'Roupa'], 'Roupa'], u)
        await pg.evaluate('closeSheet()')
        # subscrições
        subs = await pg.evaluate("detectSubs().map(s=>s.name)")
        check('Subscrições detetadas (Google Play, ChatGPT)', 'Google Play' in subs and 'ChatGPT' in subs, subs)
        await pg.evaluate("UI.page='plan';UI.planTab='planned';render()"); await pg.wait_for_timeout(200)
        await pg.click('[data-act=subAddAll]'); await pg.wait_for_timeout(200)
        check('Criar subscrições gera planeados', await pg.evaluate("S.planned.length") >= 2 and await pg.evaluate("detectSubs().length") == 0)
        # duplicados
        await pg.evaluate("""()=>{const c=S.categories.find(x=>x.name==='Subscrições');S.txs.push({id:'d1',type:'expense',amount:24.6,accountId:S.accounts[1].id,categoryId:c.id,date:today(),payee:'Metricool',labels:[]},{id:'d2',type:'expense',amount:24.6,accountId:S.accounts[1].id,categoryId:c.id,date:today(),payee:'Metricool',labels:[]});save()}""")
        check('Duplicado encontrado', await pg.evaluate("findDups().some(d=>d.key==='d1|d2')"))
        await pg.evaluate("dupSheet()"); idx = await pg.evaluate("UI.dups.findIndex(d=>d.key==='d1|d2')")
        await pg.click(f'#ov [data-act=dupKeep][data-i="{idx}"]'); await pg.wait_for_timeout(150)
        check('Manter ambos esconde o par', not await pg.evaluate("findDups().some(d=>d.key==='d1|d2')"))
        await pg.evaluate('closeSheet()')
        # divisão por categorias
        await pg.click('[data-act=newTx]'); await pg.fill('#tAmt', '30'); await pg.click('.catb:has-text("Alimentação")')
        await pg.click('[data-act=splitOn]'); await pg.wait_for_timeout(100)
        await pg.fill('#ov [data-sa="0"]', '20'); o2 = await pg.eval_on_selector('#ov [data-sc="1"]', 's=>[...s.options].map(o=>[o.value,o.text])')
        await pg.select_option('#ov [data-sc="1"]', [o for o in o2 if 'Casa' in o[1] and 'Eletric' not in o[1]][0][0]); await pg.fill('#ov [data-sa="1"]', '10')
        await pg.fill('#tPayee', 'Compra Mista'); await pg.click('[data-act=saveTx]'); await pg.wait_for_timeout(300)
        sp = await pg.evaluate("()=>{const t=S.txs.find(x=>x.payee==='Compra Mista');return t&&t.splits?t.splits.map(x=>[catById(x.categoryId).name,x.amount]):null}")
        check('Movimento dividido por categorias', sp == [['Alimentação', 20], ['Casa', 10]], sp)
        bc = await pg.evaluate("Object.fromEntries(byCategory(today(),today()).map(c=>[c.label,c.value]))")
        check('Estatísticas usam as partes', bc.get('Casa', 0) >= 10 and bc.get('Alimentação', 0) >= 20, bc)
        # alterar nome em todos
        await pg.evaluate("S.txs.push({id:'n1',type:'expense',amount:2,accountId:S.accounts[0].id,categoryId:S.categories[0].id,date:today(),payee:'Xyz Shop',labels:[]},{id:'n2',type:'expense',amount:3,accountId:S.accounts[0].id,categoryId:S.categories[0].id,date:today(),payee:'Xyz Shop',labels:[]});save();rerender()")
        await pg.evaluate("openTx(S.txs.find(t=>t.id==='n1'))"); await pg.fill('#tPayee', 'XYZ Loja'); await pg.click('[data-act=saveTx]'); await pg.wait_for_timeout(600)
        await pg.click('#nOk'); await pg.wait_for_timeout(200)
        al = await pg.evaluate("[S.txs.find(t=>t.id==='n2').payee,cleanPayee('XYZ SHOP 4,00 EUR')]")
        check('Renomear todos e futuros', al == ['XYZ Loja', 'XYZ Loja'], al)
        # resumo, calendário e gráfico
        check('Resumo do mês sem erros', isinstance(await pg.evaluate('insights()'), list))
        await pg.evaluate("UI.page='txs';UI.txView='cal';render()"); await pg.wait_for_timeout(150)
        check('Calendário mostra o mês', len(await pg.query_selector_all('.cal-d')) >= 28)
        await pg.click(f'.cal-d[data-d="{T.isoformat()}"]'); await pg.wait_for_timeout(150)
        check('Toque no dia filtra a lista', await pg.evaluate("UI.txFilter.day") == T.isoformat() and await pg.query_selector('[data-act=clearDay]') is not None)
        check('Gráfico do saldo começa no 1.º movimento', await pg.evaluate("balanceTrend(90).length") <= 5, await pg.evaluate("balanceTrend(90).length"))
        # Android: lembretes, widget, orçamento, impressão digital
        await pg.evaluate("""()=>{const c=S.categories.find(x=>x.name==='Alimentação');S.budgets.push({id:'bb',name:'Comida',amount:20,period:'month',categoryIds:[c.id]});save()}""")
        await pg.wait_for_timeout(500)
        rem = await pg.evaluate('window.__rem'); wid = await pg.evaluate('window.__widget'); nt = await pg.evaluate('window.__notify')
        check('Lembretes de planeados enviados ao Android', any('Amanhã' in x['title'] for x in rem), len(rem))
        check('Widget atualizado', wid and 'available' in wid and wid['worth'] != '', wid)
        check('Alerta de orçamento', any('Comida' in x for x in nt), nt)
        await pg.evaluate("S.settings.pin='x';S.settings.bio=true;lockApp()"); await pg.wait_for_timeout(400)
        check('Impressão digital desbloqueia', await pg.query_selector('.lock') is None)
        await pg.evaluate("UI.page='home';render()"); await pg.screenshot(path='/home/claude/test/v3-home.png', full_page=True)
        check('Sem erros de JavaScript', not errs, errs)
        await b.close()
    (HERE / '_v3_revolut.csv').unlink(missing_ok=True)
    print('\n' + ('TUDO OK' if not fails else f'{len(fails)} FALHA(S): {fails}')); sys.exit(1 if fails else 0)
asyncio.run(main())
