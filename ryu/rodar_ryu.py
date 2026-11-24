#!/usr/bin/env python3
"""ж drujba — prova Ryū (arena Criação). Uso: rodar_ryu.py rotulo provedor modelo
O agente (pi) recebe uma cópia da cena original e o enunciado; tem TETO segundos (padrão 2700 = 45 min).
Depois o verificar.mjs dá a nota (0–100). Grava res/<rotulo>/ (verificacao.json, imagens, log, candidato.html)."""
import json, os, shutil, subprocess as sp, sys, time
from pathlib import Path

R = Path(__file__).resolve().parent
rot, prov, mod = sys.argv[1:4]
TETO = int(os.environ.get("TETO", "2700"))
AGENT = R.parent / "p4" / "agent"
W = R / "w" / rot; shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True)
shutil.copy(R / "original" / "index.html", W / "index.html")
PED = (R / "enunciado.md").read_text()
OUT = R / "res" / rot; shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)

env = dict(os.environ, PI_CODING_AGENT_DIR=str(AGENT), PI_OFFLINE="1", PI_TELEMETRY="0")
cmd = ["pi", "-p", "--no-session", "--provider", prov, "--model", mod, "--thinking", os.environ.get("THINKING", "medium"),
       "--no-skills", "--no-prompt-templates", "--no-mcp", "--tools", "read,bash,edit,write,grep,find,ls", PED]
t0 = time.time(); estouro = False
try:
    r = sp.run(cmd, cwd=W, env=env, capture_output=True, text=True, timeout=TETO, start_new_session=True, stdin=sp.DEVNULL)
    log = r.stdout + r.stderr
except sp.TimeoutExpired as e:
    estouro = True; log = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
seg = round(time.time() - t0)
(OUT / "agente.log").write_text(log[-30000:])
shutil.copy(W / "index.html", OUT / "candidato.html")
v = sp.run(["node", str(R / "verificar.mjs"), str(R / "original" / "index.html"), str(W / "index.html"), str(OUT)],
           cwd=R, capture_output=True, text=True, timeout=900)
try:
    ver = json.loads((OUT / "verificacao.json").read_text())
except Exception:
    ver = {"nota": 0, "obs": ["verificador falhou: " + (v.stderr or "")[-400:]]}
res = {"rotulo": rot, "modelo": mod, "seg": seg, "estouro": estouro, "nota": ver.get("nota", 0),
       "itens": ver.get("itens"), "voxels": ver.get("voxels"), "obs": ver.get("obs")}
(OUT / "resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(json.dumps(res, ensure_ascii=False), flush=True)
