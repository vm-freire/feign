import asyncio, subprocess, time, os, sys
from playwright.async_api import async_playwright
SRV='/home/claude/shot/srv'; OUT='/home/claude/shot/out3'; os.makedirs(OUT,exist_ok=True)
PORT=8770
srv=subprocess.Popen(['python3','-m','http.server',str(PORT),'-d',SRV],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
B=f'http://localhost:{PORT}'
open(SRV+'/fonts.css','w').write(open(SRV+'/fonts.css').read().replace('8765',str(PORT)).replace('8766',str(PORT)))
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=await br.new_context(viewport={'width':1600,'height':900})
    async def rt(route):
      u=route.request.url
      if 'fonts.googleapis' in u: await route.fulfill(path=SRV+'/fonts.css',content_type='text/css')
      elif 'fonts.gstatic' in u: await route.abort()
      elif 'peerjs' in u: await route.fulfill(path=SRV+'/mock.js',content_type='application/javascript')
      elif 'qrcode' in u: await route.fulfill(path=SRV+'/qrcode.min.js',content_type='application/javascript')
      else: await route.continue_()
    await ctx.route('**/*',rt)
    errs=[]
    host=await ctx.new_page(); host.on('pageerror',lambda e:errs.append('host:'+str(e)))
    await host.goto(B+'/'); await host.wait_for_timeout(1000)
    await host.click('#bHost'); await host.wait_for_selector('.lob .code'); code=(await host.inner_text('.lob .code')).strip(); print('code',code,flush=True)
    ctx2=await br.new_context(viewport={'width':400,'height':860},is_mobile=True,has_touch=True); await ctx2.route('**/*',rt)
    ph=await ctx2.new_page(); ph.on('pageerror',lambda e:errs.append('phone:'+str(e)))
    # phone uses separate context -> BroadcastChannel would not reach; so use same context instead
    await ctx2.close()
    ph=await ctx.new_page(); await ph.set_viewport_size({'width':400,'height':860}); ph.on('pageerror',lambda e:errs.append('phone:'+str(e)))
    await ph.goto(B+'/?sala='+code); await ph.wait_for_timeout(400)
    await ph.screenshot(path=OUT+'/p1_codigo.png')
    await ph.click('#fCode button[type=submit]'); await ph.wait_for_selector('#iName'); await ph.fill('#iName','Professor')
    await ph.click('.sp[data-s="5"]'); await ph.click('.cl[data-c="6"]'); await ph.wait_for_timeout(200)
    await ph.screenshot(path=OUT+'/p2_nome.png')
    await ph.click('#fJoin button[type=submit]'); await ph.wait_for_timeout(600)
    bots=await ctx.new_page(); await bots.goto(B+'/bots.html')
    names=['Ana','Leo','Bia','Caio','Duda','Rafa','Lia','Gabi','Theo','Nina','Joca']
    await bots.evaluate(f'makeBots("{code}",{names})')
    await host.bring_to_front(); await host.wait_for_timeout(3000)
    await host.screenshot(path=OUT+'/01_sala.png')
    await host.click('#bRoles'); await host.wait_for_timeout(400); await host.screenshot(path=OUT+'/01b_funcoes.png'); await host.click('#hpX')
    await host.click('#bNext'); await host.wait_for_timeout(800)
    await ph.bring_to_front(); await ph.click('#card'); await ph.wait_for_timeout(900); await ph.screenshot(path=OUT+'/p3_funcao.png')
    await bots.evaluate('botOk()'); await ph.click('#bOk')
    for rnd in range(1,6):
      await host.bring_to_front(); await host.click('#bNext'); await host.wait_for_timeout(2700)
      if rnd==1: await host.screenshot(path=OUT+'/02_noite.png')
      await ph.bring_to_front()
      tg=await ph.query_selector('.grid .tg[data-t]')
      if tg:
        await tg.click(); await ph.wait_for_timeout(400)
        rg=await ph.query_selector('.rg')
        if rg: await rg.click()
      if rnd==1: await ph.wait_for_timeout(600); await ph.screenshot(path=OUT+'/p4_noite.png')
      await bots.evaluate('botAct()')
      if rnd==1:
        await ph.wait_for_function("document.body.textContent.includes('acabando')",timeout=60000)
        await ph.wait_for_timeout(2300); await ph.screenshot(path=OUT+'/p5_replay_a.png')
        await ph.wait_for_timeout(1400); await ph.screenshot(path=OUT+'/p5_replay_b.png')
        await ph.wait_for_timeout(3500); await ph.screenshot(path=OUT+'/p6_manha.png')
        await host.bring_to_front(); await host.wait_for_timeout(600); await host.screenshot(path=OUT+'/03_manha.png')
      else:
        await host.bring_to_front()
        await host.wait_for_function("!/dorme/.test(document.querySelector('.pcard h2').textContent)",timeout=60000)
        await host.wait_for_timeout(2700)
        if rnd==2: await host.screenshot(path=OUT+'/03b_manha_ataque.png')
        await host.wait_for_timeout(2500)
      if 'final' in await host.inner_text('#bNext'): await host.click('#bNext'); break
      await host.click('#bNext'); await host.wait_for_timeout(2200)
      if rnd==1: await host.screenshot(path=OUT+'/04_conversa.png'); await ph.bring_to_front(); await ph.wait_for_timeout(300); await ph.screenshot(path=OUT+'/p7_conversa.png'); await host.bring_to_front()
      await host.click('#bNext'); await host.wait_for_timeout(2600)
      target=await bots.evaluate("(()=>{const v=bots.find(b=>b.state&&b.state.me.alive).state;const a=v.players.filter(p=>p.alive&&p.name!=='Professor');return a[(Math.random()*a.length)|0].pid})()")
      await bots.evaluate(f'bots.slice(0,6).forEach(b=>{{const v=b.state;if(v&&v.me.alive&&v.me.pid!=="{target}")b.c.send({{t:"vote",target:"{target}"}})}})')
      await host.wait_for_timeout(600)
      if rnd==1: await host.screenshot(path=OUT+'/05_votacao.png')
      await ph.bring_to_front(); tg=await ph.query_selector(f'.tg[data-t="{target}"]') or await ph.query_selector('.grid .tg[data-t]')
      if tg: await tg.click()
      if rnd==1: await ph.wait_for_timeout(300); await ph.screenshot(path=OUT+'/p8_voto.png')
      await host.bring_to_front(); await bots.evaluate(f'botVoteFor("{target}")')
      await host.wait_for_function("/saiu|Ninguém/.test(document.querySelector('.pcard h2').textContent)",timeout=60000)
      await host.wait_for_timeout(2600)
      if rnd==1: await host.screenshot(path=OUT+'/06_resultado.png')
      await host.wait_for_timeout(3200)
      if 'final' in await host.inner_text('#bNext'): await host.click('#bNext'); break
    await host.wait_for_timeout(1500); await host.screenshot(path=OUT+'/07_fim.png'); await ph.bring_to_front(); await ph.wait_for_timeout(600); await ph.screenshot(path=OUT+'/p9_fim.png')
    await host.bring_to_front(); await host.click('#bHelp'); await host.wait_for_timeout(400); await host.screenshot(path=OUT+'/08_instrucoes.png'); await host.click('#hpX')
    # queda do telão
    host.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    await host.reload(); await host.wait_for_timeout(800)
    rs=await host.query_selector('#bResume'); print('resume button:', bool(rs),flush=True)
    if rs:
      await rs.click(); await host.wait_for_timeout(9000)
      print('after resume:', await host.inner_text('.pcard h2'), flush=True)
      await host.screenshot(path=OUT+'/09_recuperado.png')
    print('errors',errs,flush=True)
    await br.close()
asyncio.run(main()); srv.kill()
