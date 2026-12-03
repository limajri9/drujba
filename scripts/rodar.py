#!/usr/bin/env python3
"""Bancada de código real: rodar.py rotulo provider modelo [casos]. Só escreve no scratchpad."""
import json,os,re,shutil,subprocess as sp,sys,tarfile,time
from pathlib import Path
R=Path(__file__).parent; rot,prov,mod=sys.argv[1:4]; T=json.load(open(R/os.environ.get('TAREFAS','tarefas.json'))); casos=sys.argv[4:] or list(T)
REPO=Path.home()/os.environ.get('REPO_ALVO','repo-a'); DT=os.environ.get('DIR_T','t'); TETO=int(os.environ.get('TETO','900'))  # 15 min por bug, a régua do ranking
def g(*a): return sp.run(['git','-C',str(REPO),*a],capture_output=True)
def arvore(h,d):
    shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True)
    p=sp.Popen(['git','-C',str(REPO),'archive',h],stdout=sp.PIPE); sp.run(['tar','-x','-C',str(d)],stdin=p.stdout); p.wait()
    (d/'node_modules').symlink_to(REPO/'node_modules')
def limpar(s): return re.sub(r'\x1b\[[0-9;]*m','',s)
def vitest(d,alvos):
    q=sp.Popen(['npx','vitest','run','--reporter=json',*alvos],cwd=d,stdout=sp.PIPE,stderr=sp.DEVNULL,text=True,start_new_session=True)
    try: out,_=q.communicate(timeout=400)
    except sp.TimeoutExpired:
        os.killpg(q.pid,9); q.communicate(); return 0,0
    r=type('R',(),{'stdout':out})
    m=re.search(r'\{.*"numTotalTests".*\}',r.stdout,re.S)
    if not m: return 0,0
    j=json.loads(m.group(0)); return j['numPassedTests'],j['numTotalTests']
PED="""Você está no repositório real de um produto Next.js/TypeScript com Supabase. Leia CLAUDE.md e AGENTS.md só no que precisar.

Relato de bug:
{txt}

Trabalhe assim: leia o código, corrija, e escreva testes se quiser. Pode rodar `npx vitest run <arquivo>`. Não há banco nem rede. Faça a menor mudança correta. Testes escondidos vão avaliar o comportamento. Termine com um resumo de duas linhas."""
saida=R/'res'/f'{rot}.json'; res=json.load(open(saida)) if saida.exists() else {}
for h in casos:
    if h in res: continue
    txt,pasta=T[h]; d=R/'w'/rot/h; arvore(h+'~1',d)
    certo=R/DT/h/'certo'; testes=(R/DT/h/'testes.txt').read_text().split('\n'); testes=[t for t in testes if t]
    env=dict(os.environ,PI_CODING_AGENT_DIR=str(R/'agent'),PI_OFFLINE='1',PI_TELEMETRY='0')
    t0=time.time(); estouro=False
    try:
        real=os.environ.get('CMD_REAL')
        if real:
            env=dict(os.environ); env.pop('PI_CODING_AGENT_DIR',None)
            cmd=[real,'-p','--no-session',PED.format(txt=txt)]
        elif os.environ.get('AGENTE')=='hermes':   # drujba 24/11: o mesmo bug pelo agente Hermes (terminal + arquivos), sem persona nem regras pessoais
            base=json.load(open(R/'agent'/'models.json'))['providers'][prov]['baseUrl']
            env=dict(os.environ); env.pop('PI_CODING_AGENT_DIR',None)
            cmd=['hermes','chat','-q',PED.format(txt=txt),'--oneshot','-Q','--ignore-user-config','--ignore-rules','--provider','custom',
                 '--base-url',base,'-m',mod,'-t','terminal,file','--reasoning',os.environ.get('THINKING','medium'),'--in',str(d),'--yolo','--max-turns','100']
        else:
            cmd=['pi','-p','--no-session','--provider',prov,'--model',mod,'--thinking',os.environ.get('THINKING','medium'),'--no-skills','--no-prompt-templates','--no-mcp','--tools','read,bash,edit,write,grep,find,ls',PED.format(txt=txt)]
        r=sp.run(cmd,cwd=d,env=env,capture_output=True,text=True,timeout=TETO,start_new_session=True,stdin=sp.DEVNULL)
        log=r.stdout+r.stderr
    except sp.TimeoutExpired as e:
        estouro=True; log=limpar((e.stdout or b'').decode(errors='replace'))
    seg=round(time.time()-t0)
    (R/'res'/f'{rot}-{h}.log').write_text(log[-20000:])
    base=R/'w'/rot/(h+'-base'); arvore(h+'~1',base)
    diff=sp.run(['diff','-ru','-x','node_modules','-x','.next','-x','*.tsbuildinfo',str(base),str(d)],capture_output=True,text=True).stdout
    (R/'res'/f'{rot}-{h}.diff').write_text(diff)
    linhas=sum(1 for l in diff.split('\n') if l and l[0] in '+-' and l[:3] not in('+++','---'))   # 25/11: diff vazio contava 1
    mexeu=sorted(set(re.findall(r'^\+\+\+ \S+?/w/[^/]+/[^/]+/(\S+)',diff,re.M)))
    shutil.rmtree(base,ignore_errors=True)
    for t in testes:
        (d/t).parent.mkdir(parents=True,exist_ok=True); shutil.copy(certo/t,d/t)
    ok,tot=vitest(d,testes); viz_ok,viz=vitest(d,[pasta])
    res[h]={'escondidos':[ok,tot],'pasta':[viz_ok,viz],'seg':seg,'estouro':estouro,'linhas':linhas,'arquivos':mexeu}
    print(rot,h,res[h],flush=True); json.dump(res,open(saida,'w'),indent=1)
    shutil.rmtree(d,ignore_errors=True)
