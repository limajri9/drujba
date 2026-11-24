import json,sys,time,urllib.request
url,model=sys.argv[1],sys.argv[2]
P={'codigo':'Escreva em TypeScript uma função que valida CPF (dígitos verificadores), com testes vitest. Só o código.',
   'texto':'Explique em português, em 5 parágrafos, como funciona a cache de experts num modelo MoE rodando em duas placas de vídeo.',
   'json':'Gere um JSON com 15 objetos {"id","nome","cidade","uf","ativo"} de associados fictícios brasileiros. Só o JSON.'}
big=open(sys.argv[3]).read() if len(sys.argv)>3 else None
def run(msg,mt):
    body=json.dumps({'model':model,'messages':[{'role':'user','content':msg}],'max_tokens':mt,'temperature':0.6,'top_p':0.95,'top_k':20,'min_p':0.05,'stream':True,'stream_options':{'include_usage':True},'reasoning_effort':'low'}).encode()
    r=urllib.request.urlopen(urllib.request.Request(url+'/v1/chat/completions',body,{'Content-Type':'application/json'}),timeout=900)
    t0=time.time(); first=None; n=0; usage=None
    for line in r:
        line=line.decode().strip()
        if not line.startswith('data:') or line.endswith('[DONE]'): continue
        d=json.loads(line[5:])
        if d.get('usage'): usage=d['usage']
        for c in d.get('choices',[]):
            dl=c.get('delta',{})
            if dl.get('content') or dl.get('reasoning_content'):
                if first is None: first=time.time()
    t1=time.time(); ct=usage['completion_tokens'] if usage else 0
    return round(first-t0,2), ct, round(ct/max(t1-first,1e-3),1), usage.get('prompt_tokens') if usage else None
for k,v in ([] if __import__("os").environ.get("SO44") else P.items()):
    print(k, 'ttft=%s tok=%s tok/s=%s prompt=%s'%run(v,700), flush=True)
if big:
    print('44k', 'ttft=%s tok=%s tok/s=%s prompt=%s'%run(big[:]+'\n\nResuma o texto acima em 5 linhas.',300), flush=True)
