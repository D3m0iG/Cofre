"""Testes da v0.3.1: transferências entre contas minhas (nome fictício) e apostas."""
import asyncio, sys, pathlib, json, time
from datetime import date, timedelta
from playwright.async_api import async_playwright
HERE = pathlib.Path(__file__).resolve().parent
URL = HERE.parent.joinpath('index.html').as_uri()
CHROME = sys.argv[1] if len(sys.argv) > 1 else '/usr/bin/google-chrome'
T = date.today(); D = lambda n: (T - timedelta(days=n)).isoformat()
dm = lambda n: (T - timedelta(days=n)).strftime('%d-%m-%Y')
REV = f"""Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance
TRANSFER,Current,{D(6)} 10:00:00,{D(6)} 10:00:01,Transfer to LUIS TESTE,-30.00,0.00,EUR,COMPLETED,0
CARD_PAYMENT,Current,{D(5)} 10:00:00,{D(5)} 11:00:00,Betano,-10.00,0.00,EUR,COMPLETED,0
TRANSFER,Current,{D(4)} 10:00:00,{D(4)} 10:00:01,Payment from Betano,25.00,0.00,EUR,COMPLETED,0
"""
NB = f"""Data Mov.;Data Valor;Descrição;Débito;Crédito;Saldo
{dm(6)};{dm(6)};TRF IMEDIATA SEPA+ DE LUIS TESTE;;30,00;0
{dm(2)};{dm(2)};TRF IMEDIATA SEPA+ PARA LUIS TESTE;40,00;;0
"""
(HERE / '_v31_rev.csv').write_text(REV); (HERE / '_v31_nb.csv').write_text(NB)
now = int(time.time() * 1000)
MOCK = """window.__q=[];window.CofreNative={getNotifications:()=>JSON.stringify(window.__q),clearNotifications:t=>{window.__q=window.__q.filter(n=>n.time>t)},hasNotificationAccess:()=>true,openNotificationAccess:()=>{},shareFile:()=>{},scheduleReminders:()=>{},notifyNow:()=>{},updateWidget:()=>{},notificationsAllowed:()=>true,requestNotificationPermission:()=>{},canBiometric:()=>false,authenticate:()=>{},__t:'',__w:0,backupTargetName:()=>CofreNative.__t,chooseBackupFile:()=>setTimeout(()=>{CofreNative.__t='myledger-copia-automatica.json';onBackupTarget(true,CofreNative.__t)},20),writeBackup:j=>{if(!JSON.parse(j).state)return false;CofreNative.__w++;return true},clearBackupTarget:()=>{CofreNative.__t=''}};"""
fails = []
def check(name, cond, extra=''):
    print(('OK   ' if cond else 'FALHA ') + name + (f' ({extra})' if extra else '')); cond or fails.append(name)
async def imp(pg, f, acc):
    await pg.click('[data-act=nav][data-p=more]')
    async with pg.expect_file_chooser() as fc: await pg.click('text=Importar extrato')
    await (await fc.value).set_files(str(HERE / f)); await pg.wait_for_timeout(400)
    await pg.eval_on_selector('#iAcc', '(s,n)=>{s.value=[...s.options].find(o=>o.text.includes(n)).value}', acc)
    await pg.click('#iNext'); await pg.wait_for_timeout(300)
    tags = await pg.eval_on_selector_all('#ov .tag', 'e=>e.map(x=>x.textContent)')
    if await pg.is_enabled('#iGo'): await pg.click('#iGo')
    else: await pg.evaluate('closeSheet()')
    await pg.wait_for_timeout(700)
    if await pg.query_selector('#nNo'): await pg.click('#nNo')
    return tags
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={'width': 412, 'height': 900})
        await ctx.route('https://api.coingecko.com/**', lambda r: r.abort())
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(600)
        cats = await pg.evaluate("S.categories.filter(c=>/apostas/i.test(c.name)).map(c=>c.name+'/'+c.type)")
        check('Categorias de apostas criadas', cats == ['Apostas/expense', 'Prémios de apostas/income'], cats)
        # dados antigos: despesa sem categoria com o nome, e o outro lado no Novo Banco
        await pg.evaluate("""()=>{const r=accByName('revolut'),n=accByName('novo banco'),o=S.categories.find(c=>c.name==='Outros'&&!c.parent),oi=S.categories.find(c=>c.name==='Outros rendimentos');
          S.txs.push({id:'a1',type:'expense',amount:100,accountId:r.id,categoryId:o.id,date:today(),payee:'Transfer to LUIS TESTE',labels:[]},
                     {id:'a2',type:'income',amount:100,accountId:n.id,categoryId:oi.id,date:today(),payee:'Trf De Luis Teste',labels:[]},
                     {id:'a3',type:'expense',amount:15,accountId:r.id,categoryId:o.id,date:today(),payee:'Transfer to Luis Teste',labels:[]});save();render()}""")
        await pg.wait_for_timeout(300)
        check('Cartão para indicar o nome no Início', await pg.query_selector('#owQuick') is not None)
        await pg.fill('#owQuick', 'Luis Teste'); await pg.click('[data-act=ownQuick]'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("""()=>{const a1=S.txs.find(t=>t.id==='a1'),a3=S.txs.find(t=>t.id==='a3');return {a1:a1&&[a1.type,accById(a1.accountId).name,accById(a1.toAccountId).name],a2:!!S.txs.find(t=>t.id==='a2'),a3:a3&&[a3.type,accById(a3.toAccountId).name],exp:sums(today(),today()).exp,inc:sums(today(),today()).inc}}""")
        check('Os dois lados juntam-se numa transferência', r['a1'] == ['transfer', 'Revolut', 'Novo Banco'] and not r['a2'], r)
        check('Lado único vira transferência para o Novo Banco', r['a3'] == ['transfer', 'Novo Banco'], r)
        check('Deixam de contar como despesa/receita', r['exp'] == 0 and r['inc'] == 0, r)
        # importação Revolut: transferência com o nome + apostas
        tags = await imp(pg, '_v31_rev.csv', 'Revolut')
        check('Importação reconhece transferência própria', any('entre contas tuas' in t for t in tags), tags)
        k = await pg.evaluate("""()=>{const t=S.txs.find(x=>x.rawPayee==='Transfer to LUIS TESTE');const b=S.txs.filter(x=>/betano/i.test(x.rawPayee||x.payee||'')).map(x=>x.type+':'+catById(x.categoryId).name);return {t:t&&[t.type,accById(t.accountId).name,accById(t.toAccountId).name],b}}""")
        check('Transferência Revolut → Novo Banco criada', k['t'] == ['transfer', 'Revolut', 'Novo Banco'], k)
        check('Apostas e prémios categorizados', sorted(k['b']) == ['expense:Apostas', 'income:Prémios de apostas'], k['b'])
        # importação Novo Banco: o outro lado já existe (não duplica) e uma saída nova
        tags = await imp(pg, '_v31_nb.csv', 'Novo Banco')
        check('Outro lado reconhecido como já registado', any('já registados como transferência' in t for t in tags) and any('entre contas tuas' in t for t in tags), tags)
        c = await pg.evaluate("S.txs.filter(t=>t.type==='transfer'&&t.own&&t.amount===30).length")
        check('Não duplica a transferência de 30 €', c == 1, c)
        tags = await imp(pg, '_v31_nb.csv', 'Novo Banco')
        check('Reimportar não duplica nada', any(t.startswith('0 novos') for t in tags) and any('já importados' in t for t in tags), tags)
        # notificação
        await pg.evaluate("window.__q=[{pkg:'com.revolut.revolut',title:'Transferência recebida',text:'Recebeste 20,00 € de Luis Teste',time:%d,key:'z'}];onNativeResume()" % now)
        n = await pg.evaluate("()=>{const t=S.txs.find(x=>x.type==='transfer'&&x.amount===20&&x.source==='notification');return t&&[accById(t.accountId).name,accById(t.toAccountId).name,S.inbox.filter(i=>i.status==='pending').length]}")
        check('Notificação com o nome vira transferência', n == ['Novo Banco', 'Revolut', 0], n)
        # botão manual em Por categorizar
        await pg.evaluate("""()=>{const o=S.categories.find(c=>c.name==='Outros'&&!c.parent);S.txs.push({id:'m1',type:'expense',amount:7,accountId:accByName('revolut').id,categoryId:o.id,date:today(),payee:'Poupanca Mensal',labels:[]});save()}""")
        await pg.evaluate('uncatSheet()'); idx = await pg.evaluate("UI.ug.findIndex(g=>g.payee==='Poupanca Mensal')")
        await pg.click(f'#ov [data-act=uncatOwn][data-i="{idx}"]'); await pg.wait_for_timeout(200)
        check('Botão «É transferência entre contas minhas»', await pg.evaluate("S.txs.find(t=>t.id==='m1').type") == 'transfer')
        # escolher «Outros» de propósito tira o grupo da lista
        await pg.evaluate("""()=>{const o=S.categories.find(c=>c.name==='Outros'&&!c.parent);for(let i=0;i<2;i++)S.txs.push({id:'o'+i,type:'expense',amount:3,accountId:S.accounts[0].id,categoryId:o.id,date:today(),payee:'Coisa Rara',labels:[]});save()}""")
        await pg.evaluate('uncatSheet()'); idx = await pg.evaluate("UI.ug.findIndex(g=>g.payee==='Coisa Rara')")
        ops = await pg.eval_on_selector(f'#ov [data-ug="{idx}"]', 's=>[...s.options].map(o=>[o.value,o.text])')
        await pg.select_option(f'#ov [data-ug="{idx}"]', [o for o in ops if o[1].strip().endswith('Outros')][0][0])
        await pg.click(f'#ov [data-act=uncatApply][data-i="{idx}"]'); await pg.wait_for_timeout(200)
        check('Escolher «Outros» confirma e sai de Por categorizar', not await pg.evaluate("uncatGroups().some(g=>g.payee==='Coisa Rara')"))
        # categorizar cada um e aplicar todas as escolhas de uma vez
        await pg.evaluate("""()=>{const o=S.categories.find(c=>c.name==='Outros'&&!c.parent);S.txs.push({id:'p1',type:'expense',amount:4,accountId:S.accounts[0].id,categoryId:o.id,date:today(),payee:'Loja Dupla',labels:[]},{id:'p2',type:'expense',amount:6,accountId:S.accounts[0].id,categoryId:o.id,date:today(),payee:'Loja Dupla',labels:[]},{id:'p3',type:'expense',amount:9,accountId:S.accounts[0].id,categoryId:null,date:today(),payee:'Outra Loja',labels:[]});save()}""")
        await pg.evaluate("UI.ugSel={};UI.ugOpen={};uncatSheet()")
        gi = await pg.evaluate("UI.ug.findIndex(g=>g.payee==='Loja Dupla')"); oi = await pg.evaluate("UI.ug.findIndex(g=>g.payee==='Outra Loja')")
        await pg.click(f'#ov [data-act=uncatToggle][data-i="{gi}"]'); await pg.wait_for_timeout(150)
        def pick(opts, name): return [o for o in opts if o[1].strip().endswith(name)][0][0]
        op = await pg.eval_on_selector('#ov [data-ut="p1"]', 's=>[...s.options].map(o=>[o.value,o.text])')
        await pg.select_option('#ov [data-ut="p1"]', pick(op, 'Roupa')); await pg.select_option('#ov [data-ut="p2"]', pick(op, 'Farmácia'))
        oi = await pg.evaluate("UI.ug.findIndex(g=>g.payee==='Outra Loja')")
        await pg.select_option(f'#ov [data-ug="{oi}"]', pick(op, 'Jogos'))
        btn = await pg.inner_text('#ov [data-act=uncatApplyAll]')
        check('Botão «Aplicar todas as escolhas» conta as escolhas', '(3)' in btn, btn)
        await pg.click('#ov [data-act=uncatApplyAll]'); await pg.wait_for_timeout(200)
        res = await pg.evaluate("['p1','p2','p3'].map(i=>catById(S.txs.find(t=>t.id===i).categoryId).name)")
        check('Cada movimento fica com a sua categoria', res == ['Roupa', 'Farmácia', 'Jogos'], res)
        check('Saem de Por categorizar', not await pg.evaluate("uncatGroups().some(g=>['Loja Dupla','Outra Loja'].includes(g.payee))"))
        # cópia automática semanal
        check('Cópia automática desligada de início', not await pg.evaluate('autoBackupOn()'))
        await pg.evaluate("ACT.autoBackup()"); await pg.click('#ov [data-act=abChoose]'); await pg.wait_for_timeout(300)
        w = await pg.evaluate("[CofreNative.__w,autoBackupOn(),!!S.settings.autoBackup.lastAuto]")
        check('Escolher o ficheiro ativa e guarda logo', w == [1, True, True], w)
        await pg.evaluate("onNativeResume()")
        check('Não repete antes de uma semana', await pg.evaluate("CofreNative.__w") == 1)
        await pg.evaluate("S.settings.autoBackup.lastAuto=new Date(Date.now()-8*864e5).toISOString();S.settings.autoBackup.lastTry=0;onNativeResume()")
        check('Volta a guardar passada uma semana', await pg.evaluate("CofreNative.__w") == 2)
        check('Lembrete semanal de cópia deixa de ser preciso', not any(x['id'] == 900001 for x in await pg.evaluate('buildReminders()')))
        await pg.evaluate('closeSheet()')
        check('Sem erros de JavaScript', not errs, errs)
        await b.close()
    for f in ['_v31_rev.csv', '_v31_nb.csv']: (HERE / f).unlink(missing_ok=True)
    print('\n' + ('TUDO OK' if not fails else f'{len(fails)} FALHA(S): {fails}')); sys.exit(1 if fails else 0)
asyncio.run(main())
