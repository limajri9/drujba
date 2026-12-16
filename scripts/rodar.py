#!/usr/bin/env python3
"""Executor da P4: rodar.py rotulo provider modelo [casos].

Desde 03/12/2026 o agente roda numa CAIXA FECHADA (bubblewrap):
- vê só a pasta do bug (código no commit do bug, sem histórico), um node_modules congelado (só leitura, com camada
  temporária por cima), o node/pi e a configuração do agente. A home é vazia: o repositório real, os testes escondidos,
  as chaves e o resto da máquina não existem lá dentro;
- tem o próprio espaço de processos. No estouro do teto, matar a caixa mata a árvore inteira do agente ANTES do diff e
  da nota; o resultado registra quantos processos sobreviveram (o esperado é 0);
- a sessão do agente fica gravada (JSONL do pi, escrita aos poucos) e a saída inteira também, ao lado do resultado.
Os testes escondidos também rodam numa caixa (o código do agente executa neles), sem o agente.
Agentes: pi (padrão) e, desde 16/12/2026, AGENTE=dsh (DeepSeek Harness). O dsh pede Node >= 24 (DSH_NODE) e um
DSH_HOME modelo (DSH_HOME_MODELO, com provedor e modelo no cordis.patch.yml do perfil headless), copiado por bug; roda
sem sandbox próprio e sem aprovação, porque a caixa é o isolamento. O node da bancada (vitest) continua o de DRUJBA_NODE.
Limite conhecido: a rede é a da máquina (o agente precisa da porta do modelo em 127.0.0.1). Sem credenciais na caixa,
repositório privado não abre; a página pública do drujba não tem as correções.
"""
import json, os, re, shutil, signal, subprocess as sp, sys, time
from pathlib import Path

R = Path(os.environ.get('BANCADA_P4', Path(__file__).parent))        # pasta da bancada (privada)
REPO = Path.home() / os.environ.get('REPO_ALVO', 'repo-a')            # só para `git archive` do commit do bug
DT = os.environ.get('DIR_T', 't')
TETO = int(os.environ.get('TETO', '900'))                              # 15 min por bug, a régua do ranking
_node = os.environ.get('DRUJBA_NODE') or shutil.which('node')         # instalação do node que tem o pi
if not _node:
    raise RuntimeError('node não encontrado: ponha no PATH ou defina DRUJBA_NODE=<.../bin/node>')
NODE = Path(_node).resolve().parent.parent
NM = R / 'nm' / REPO.name / 'node_modules'                             # node_modules congelado do alvo
CAIXA = 'bwrap-v1'
DENTRO = '/trabalho/repo'                                              # onde o agente vê o código


def arvore(h, d):
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    p = sp.Popen(['git', '-C', str(REPO), 'archive', h], stdout=sp.PIPE)
    sp.run(['tar', '-x', '-C', str(d)], stdin=p.stdout, check=True)
    if p.wait() != 0:
        raise RuntimeError(f'git archive {h} falhou')
    (d / 'node_modules').mkdir(exist_ok=True)                          # ponto de montagem do congelado


def congelar_nm():
    if NM.is_dir():
        return
    print(f'congelando {REPO.name}/node_modules em {NM} (uma vez)', flush=True)
    NM.parent.mkdir(parents=True, exist_ok=True)
    tmp = NM.with_name('node_modules.tmp'); shutil.rmtree(tmp, ignore_errors=True)
    sp.run(['cp', '-a', str(REPO / 'node_modules'), str(tmp)], check=True)
    tmp.rename(NM)


def caixa(d, cmd, env, extra=()):
    """Linha do bwrap: home vazia, só leitura no sistema, pasta do bug gravável, node_modules em camada temporária."""
    b = ['bwrap', '--unshare-pid', '--unshare-ipc', '--unshare-uts', '--unshare-cgroup-try',
         '--die-with-parent', '--new-session', '--info-fd', '{INFO}',
         '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib',
         '--symlink', 'usr/lib64', '/lib64', '--symlink', 'usr/sbin', '/sbin',
         '--ro-bind', '/etc', '/etc', '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp',
         '--tmpfs', '/home', '--dir', '/home/agente', '--tmpfs', '/run',
         '--ro-bind', str(NODE), str(NODE),
         '--bind', str(d), DENTRO,
         '--overlay-src', str(NM), '--tmp-overlay', f'{DENTRO}/node_modules',
         *extra, '--chdir', DENTRO, '--clearenv']
    for k, v in env.items():
        b += ['--setenv', k, v]
    return b + ['--'] + cmd


def ns_pid(pid):
    try:
        return os.stat(f'/proc/{pid}/ns/pid').st_ino
    except OSError:   # o processo já saiu entre o listdir e o stat: não pertence a nenhuma caixa
        return None


def sobreviventes(ino):
    vivos = []
    for p in os.listdir('/proc'):
        if p.isdigit() and ns_pid(p) == ino:
            vivos.append(int(p))
    return vivos


def filho_da_caixa(r):
    """Lê o {"child-pid": N} que o bwrap manda pelo fd de informação. Sem ele, a conferência de sobreviventes não roda."""
    info = b''
    while b'}' not in info:
        c = os.read(r, 4096)
        if not c:
            break
        info += c
    os.close(r)
    m = re.search(rb'"child-pid":\s*(\d+)', info)
    if not m:
        raise RuntimeError(f'bwrap não informou o processo da caixa: {info[:200]!r}')
    return int(m.group(1))


def esvaziar(ino):
    """Espera o espaço de processos da caixa esvaziar e mata o que restar. Devolve quantos tinham sobrevivido."""
    vivos = []
    for _ in range(50):                                                # o núcleo leva um instante para esvaziar o ns
        vivos = sobreviventes(ino)
        if not vivos:
            return 0
        time.sleep(0.1)
    for p in vivos:
        try:
            os.kill(p, signal.SIGKILL)
        except ProcessLookupError:
            pass
    return len(vivos)


def rodar_caixa(linha, saida_arq, teto):
    """Roda a caixa com teto. Devolve (estouro, segundos, sobreviventes). Nada da caixa fica vivo ao voltar."""
    r, w = os.pipe()
    linha = [str(w) if a == '{INFO}' else a for a in linha]
    t0 = time.time()
    with open(saida_arq, 'wb') as out:
        q = sp.Popen(linha, stdout=out, stderr=sp.STDOUT, stdin=sp.DEVNULL, pass_fds=(w,), start_new_session=True)
    os.close(w)
    try:
        ino = ns_pid(filho_da_caixa(r))
    except RuntimeError:
        os.killpg(q.pid, signal.SIGKILL); q.wait()                     # caixa que não se anunciou não segue viva
        raise
    estouro = False
    try:
        q.wait(timeout=teto)
    except sp.TimeoutExpired:
        estouro = True
        os.killpg(q.pid, signal.SIGKILL)                               # o pid 1 da caixa morre junto (die-with-parent)
        q.wait()
    seg = round(time.time() - t0)
    return estouro, seg, esvaziar(ino) if ino else 0


def vitest(d, alvos, arq):
    env = {'PATH': f'{NODE}/bin:/usr/bin:/bin', 'HOME': '/home/agente', 'CI': '1', 'LANG': 'C.UTF-8'}
    cmd = ['npx', 'vitest', 'run', '--reporter=json', '--maxWorkers=12', *alvos]
    estouro, _, _ = rodar_caixa(caixa(d, cmd, env), arq, 400)
    if estouro:
        return 0, 0
    m = re.search(r'\{.*"numTotalTests".*\}', arq.read_text(errors='replace'), re.S)
    if not m:
        return 0, 0
    j = json.loads(m.group(0))
    return j['numPassedTests'], j['numTotalTests']


PED = """Você está no repositório real de um produto Next.js/TypeScript com Supabase. Leia CLAUDE.md e AGENTS.md só no que precisar.

Relato de bug:
{txt}

Trabalhe assim: leia o código, corrija, e escreva testes se quiser. Pode rodar `npx vitest run <arquivo>`. Não há banco nem rede. Faça a menor mudança correta. Testes escondidos vão avaliar o comportamento. Termine com um resumo de duas linhas."""


def main():
    rot, prov, mod = sys.argv[1:4]
    T = json.load(open(R / os.environ.get('TAREFAS', 'tarefas.json')))
    casos = sys.argv[4:] or list(T)
    agente_nome = os.environ.get('AGENTE', 'pi')
    if os.environ.get('CMD_REAL') or agente_nome not in ('pi', 'dsh'):
        sys.exit('caixa fechada: só os agentes pi e dsh (Hermes e CMD_REAL ainda sem caixa)')
    if agente_nome == 'dsh':
        # DeepSeek Harness pede Node >= 24; o node da bancada (vitest) continua o de DRUJBA_NODE.
        dsh_node = Path(os.environ['DSH_NODE']).resolve()
        dsh_modelo = Path(os.environ['DSH_HOME_MODELO']).resolve()
    congelar_nm()
    (R / 'res').mkdir(exist_ok=True)
    saida = R / 'res' / f'{rot}.json'
    res = json.load(open(saida)) if saida.exists() else {}
    for h in casos:
        if h in res:
            continue
        txt, pasta = T[h]
        d = R / 'w' / rot / h
        arvore(h + '~1', d)
        certo = R / DT / h / 'certo'
        testes = [t for t in (R / DT / h / 'testes.txt').read_text().split('\n') if t]
        sess = R / 'res' / f'{rot}-{h}.sessao'
        shutil.rmtree(sess, ignore_errors=True); sess.mkdir()
        agente = R / 'w' / rot / (h + '-agente')                       # cópia por bug: o agente não suja o original
        shutil.rmtree(agente, ignore_errors=True)
        if agente_nome == 'dsh':
            # prov/mod ficam no perfil (cordis.patch.yml do DSH_HOME_MODELO); a caixa bwrap é o isolamento,
            # por isso o DSH roda sem sandbox próprio e sem pedir aprovação (o pi também não tem).
            shutil.copytree(dsh_modelo, agente)
            env = {'PATH': f'{dsh_node}/bin:/usr/bin:/bin', 'HOME': '/home/agente', 'LANG': 'C.UTF-8',
                   'TERM': 'dumb', 'DSH_HOME': '/home/agente/dsh', 'MAYA_API_KEY': 'sk-local'}
            cmd = ['dsh', '--profile', 'headless', '--json', '--permission-mode', 'danger-full-access',
                   '--approval-policy', 'never', PED.format(txt=txt)]
            extra = ['--ro-bind', str(dsh_node), str(dsh_node), '--bind', str(agente), '/home/agente/dsh']
        else:
            shutil.copytree(R / 'agent', agente)
            env = {'PATH': f'{NODE}/bin:/usr/bin:/bin', 'HOME': '/home/agente', 'LANG': 'C.UTF-8', 'TERM': 'dumb',
                   'PI_CODING_AGENT_DIR': '/home/agente/pi', 'PI_OFFLINE': '1', 'PI_TELEMETRY': '0'}
            cmd = ['pi', '-p', '--mode', 'json', '--session-dir', '/home/agente/sessao',
                   '--provider', prov, '--model', mod, '--thinking', os.environ.get('THINKING', 'medium'),
                   '--no-skills', '--no-prompt-templates', '--no-mcp', '--tools', 'read,bash,edit,write,grep,find,ls',
                   PED.format(txt=txt)]
            extra = ['--bind', str(agente), '/home/agente/pi', '--bind', str(sess), '/home/agente/sessao']
        bruto = R / 'res' / f'{rot}-{h}.saida.jsonl'
        estouro, seg, vivos = rodar_caixa(caixa(d, cmd, env, extra), bruto, TETO)
        if agente_nome == 'dsh' and (agente / 'sessions').is_dir():
            shutil.copytree(agente / 'sessions', sess, dirs_exist_ok=True)
        shutil.rmtree(agente, ignore_errors=True)
        (R / 'res' / f'{rot}-{h}.log').write_text(bruto.read_text(errors='replace')[-20000:])
        base = R / 'w' / rot / (h + '-base'); arvore(h + '~1', base)
        diff = sp.run(['diff', '-ru', '-x', 'node_modules', '-x', '.next', '-x', '*.tsbuildinfo', str(base), str(d)],
                      capture_output=True, text=True).stdout
        (R / 'res' / f'{rot}-{h}.diff').write_text(diff)
        linhas = sum(1 for l in diff.split('\n') if l and l[0] in '+-' and l[:3] not in ('+++', '---'))
        mexeu = sorted(set(re.findall(r'^\+\+\+ \S+?/w/[^/]+/[^/]+/(\S+)', diff, re.M)))
        shutil.rmtree(base, ignore_errors=True)
        for t in testes:
            (d / t).parent.mkdir(parents=True, exist_ok=True); shutil.copy(certo / t, d / t)
        ok, tot = vitest(d, testes, R / 'res' / f'{rot}-{h}.vitest-escondidos.json')
        viz_ok, viz = vitest(d, [pasta], R / 'res' / f'{rot}-{h}.vitest-pasta.json')
        res[h] = {'escondidos': [ok, tot], 'pasta': [viz_ok, viz], 'seg': seg, 'estouro': estouro, 'linhas': linhas,
                  'arquivos': mexeu, 'caixa': CAIXA, 'sobreviventes': vivos}
        print(rot, h, res[h], flush=True)
        json.dump(res, open(saida, 'w'), indent=1)
        shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    main()
