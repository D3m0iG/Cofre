"""Testa a leitura de notificações simulando a ponte Android (window.CofreNative) com exemplos fictícios."""
import asyncio, sys, pathlib, json, time
from playwright.async_api import async_playwright
HERE = pathlib.Path(__file__).resolve().parent
URL = HERE.parent.joinpath('index.html').as_uri()
CHROME = sys.argv[1] if len(sys.argv) > 1 else '/usr/bin/google-chrome'
now = int(time.time() * 1000)
NOTIFS = [
  {'pkg': 'com.revolut.revolut', 'title': 'Continente', 'text': 'Pagaste 7,57 € com o cartão ••0000', 'time': now - 60000, 'key': 'a'},
  {'pkg': 'com.google.android.apps.walletnfcrel', 'title': 'Continente', 'text': '€7.57 with Revolut Mastercard ••0000', 'time': now - 50000, 'key': 'b'},
  {'pkg': 'com.revolut.revolut', 'title': 'Transferência recebida', 'text': 'Recebeste 50,00 € de Amigo Teste', 'time': now - 40000, 'key': 'c'},
  {'pkg': 'pt.novobanco.nbapp', 'title': 'Novo Banco', 'text': 'Compra de 23,40 EUR em PINGO DOCE TESTE com o cartão ****000', 'time': now - 30000, 'key': 'd'},
  {'pkg': 'com.revolut.revolut', 'title': 'Revolut', 'text': 'O teu saldo é 1.234,56 €', 'time': now - 20000, 'key': 'e'},
  {'pkg': 'com.revolut.revolut', 'title': 'Pagamento recusado', 'text': '12,00 € em Loja X foi recusado', 'time': now - 10000, 'key': 'f'},
  {'pkg': 'com.revolut.revolut', 'title': 'Netflix', 'text': '€13.99 paid at Netflix', 'time': now - 5000, 'key': 'g'},
]
MOCK = """
window.__q = %s; window.__shared = [];
window.CofreNative = {
  getNotifications: () => JSON.stringify(window.__q),
  clearNotifications: (t) => { window.__q = window.__q.filter(n => n.time > t); },
  hasNotificationAccess: () => true, openNotificationAccess: () => {},
  shareFile: (n, c, m) => window.__shared.push(n), version: () => '0.2.0'
};""" % json.dumps(NOTIFS)
fails = []
def check(name, cond, extra=''):
    print(('OK   ' if cond else 'FALHA ') + name + (f' ({extra})' if extra else '')); cond or fails.append(name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={'width': 412, 'height': 900}, device_scale_factor=2)
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(700)
        # plano Netflix na Revolut para testar ligação
        await pg.evaluate("""()=>{const r=accByName('revolut');const c=S.categories.find(x=>x.name==='Subscrições');S.planned.push({id:'pn',name:'Netflix',type:'expense',amount:13.99,accountId:r.id,categoryId:c.id,freq:'monthly',interval:1,next:today(),active:true,autoAdd:false});S.inbox=[];S.notifLog=[];window.__q=%s;onNativeResume()}""" % json.dumps(NOTIFS))
        await pg.wait_for_timeout(300)
        inbox = await pg.evaluate("S.inbox.map(i=>[i.merchant,i.amount,i.type,accById(i.accountId).name,i.categoryId?catLabel(catById(i.categoryId)):null,i.pkg])")
        for r in inbox: print('   ', r)
        check('4 pagamentos detetados (saldo e recusado ignorados, Google Wallet junto com Revolut)', len(inbox) == 4, len(inbox))
        check('Continente na Revolut', any(r[0] == 'Continente' and r[3] == 'Revolut' and r[1] == 7.57 for r in inbox))
        check('Receita de transferência', any(r[2] == 'income' and r[1] == 50 for r in inbox))
        check('Novo Banco: loja e categoria', any(r[0] == 'PINGO DOCE TESTE' and r[3] == 'Novo Banco' and r[4] == 'Alimentação › Supermercado' for r in inbox))
        check('Fila nativa limpa', await pg.evaluate('window.__q.length') == 0)
        await pg.screenshot(path='/home/claude/test/notif-home.png')
        # registar todos
        await pg.click('[data-act=inboxAll]') if await pg.query_selector('[data-act=inboxAll]') else None
        await pg.evaluate("S.inbox.filter(i=>i.status==='pending').forEach(i=>acceptInbox(i));save();rerender()")
        tx = await pg.evaluate("S.txs.map(t=>[t.payee,t.amount,t.source,t.plannedId||'',t.payment])")
        check('Transações criadas', len(tx) == 4, tx)
        check('Forma de pagamento (Google Pay e Transferência)', any(t[0]=='Continente' and t[4]=='Google Pay' for t in tx) and any(t[0]=='Amigo Teste' and t[4]=='Transferência' for t in tx))
        check('Netflix ligada ao pagamento planeado', any(t[0] == 'Netflix' and t[3] == 'pn' for t in tx))
        check('Planeado avançou', await pg.evaluate("S.planned[0].next") > await pg.evaluate("today()"))
        # repetir as mesmas notificações não duplica
        await pg.evaluate("window.__q=%s;onNativeResume()" % json.dumps(NOTIFS))
        check('Notificações repetidas não duplicam', await pg.evaluate("S.inbox.filter(i=>i.status==='pending').length") == 0)
        # definições, cópia via partilha nativa, botão voltar
        await pg.click('[data-act=nav][data-p=more]'); await pg.click('text=Leitura de notificações'); await pg.wait_for_timeout(200)
        await pg.screenshot(path='/home/claude/test/notif-settings.png')
        check('Voltar fecha a folha', await pg.evaluate('onNativeBack()') and not await pg.query_selector('#ov'))
        await pg.click('text=Guardar cópia no Drive'); await pg.wait_for_timeout(200)
        check('Cópia usa a partilha do Android', (await pg.evaluate('window.__shared'))[-1].startswith('cofre-copia-'))
        check('Voltar regressa ao início', await pg.evaluate('onNativeBack()') and await pg.evaluate('UI.page') == 'home')
        check('Sem erros de JavaScript', not errs, errs)
        await b.close()
    print('\n' + ('TUDO OK' if not fails else f'{len(fails)} FALHA(S): {fails}')); sys.exit(1 if fails else 0)
asyncio.run(main())
