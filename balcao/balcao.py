#!/usr/bin/env python3
"""ж drujba — Balcão (arena do microempresário, vendas e suporte de associações). 10 tarefas, nota 0–100 por programa.
Uso: balcao.py rotulo url_base modelo [pensar]   ex.: balcao.py signal2 http://127.0.0.1:PORTA signal2-flash-gyro-s medium
Grava resultados/balcao-<rotulo>.json. Também: balcao.py --corrigir arquivo.json (recorrige respostas já salvas)."""
import json, re, sys, time, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
T = json.loads((AQUI / "tarefas.json").read_text())


def numero(txt):
    m = re.findall(r"RESPOSTA:\s*([^\n]+)", txt.replace("**", ""))
    alvo = m[-1] if m else txt.strip().split("\n")[-1]
    n = re.findall(r"-?\d[\d.,]*", alvo)
    if not n:
        return None
    s = n[0].rstrip(".,")
    if "," in s:                       # formato brasileiro: 1.234,56
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") > 1 or re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")         # 4.511 = milhar
    try:
        return float(s)
    except ValueError:
        return None


def corrigir(t, txt):
    c = t["checa"]; txt = (txt or "").strip()
    if not txt:
        return 0.0, ["vazia"]
    if "numero" in c:
        v = numero(txt)
        ok = v is not None and abs(v - c["numero"]) <= c["tol"] + 1e-9
        return (10.0 if ok else 0.0), ([] if ok else [f"número {v} ≠ {c['numero']}"])
    baixo = txt.lower(); checks = []; falhas = []
    for item in c.get("contem", []):
        ok = any(a.lower() in baixo for a in item.split("|")); checks.append(ok)
        if not ok: falhas.append("falta: " + item)
    if "nao_contem" in c:
        ruins = [w for w in c["nao_contem"] if w.lower() in baixo]; checks.append(not ruins)
        if ruins: falhas.append("proibido: " + ", ".join(ruins))
    corpo = re.sub(r"(?m)^\s*RESPOSTA:.*$", "", txt).strip()
    if "max_palavras" in c:
        n = len(re.findall(r"\S+", corpo)); checks.append(n <= c["max_palavras"])
        if n > c["max_palavras"]: falhas.append(f"{n} palavras > {c['max_palavras']}")
    if "max_caracteres" in c:
        n = len(corpo); checks.append(n <= c["max_caracteres"])
        if n > c["max_caracteres"]: falhas.append(f"{n} caracteres > {c['max_caracteres']}")
    if c.get("termina_com_pergunta"):
        ok = corpo.rstrip().rstrip("*_ ").endswith("?"); checks.append(ok)
        if not ok: falhas.append("não termina com pergunta")
    return round(10.0 * sum(checks) / len(checks), 2), falhas


def rodar(rot, base, modelo, pensar="medium"):
    out = AQUI / "resultados" / f"balcao-{rot}.json"; out.parent.mkdir(exist_ok=True)
    res = json.loads(out.read_text()) if out.exists() else {"modelo": modelo, "tarefas": {}}
    for t in T["tarefas"]:
        if t["id"] in res["tarefas"]:
            continue
        corpo = {"model": modelo, "max_tokens": 8192, "reasoning_effort": pensar,
                 "messages": [{"role": "system", "content": T["sistema"]}, {"role": "user", "content": t["p"]}]}
        t0 = time.time()
        try:
            req = urllib.request.Request(base.rstrip("/") + "/v1/chat/completions", data=json.dumps(corpo).encode(),
                                         headers={"Content-Type": "application/json"})
            j = json.loads(urllib.request.urlopen(req, timeout=1800).read())
            txt = j["choices"][0]["message"].get("content") or ""
        except Exception as e:
            txt = ""; print("erro", t["id"], e, flush=True)
        nota, falhas = corrigir(t, txt)
        res["tarefas"][t["id"]] = {"nota": nota, "falhas": falhas, "seg": round(time.time() - t0, 1), "resposta": txt}
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print(f"{rot} {t['id']:18s} {nota:5.1f} {falhas}", flush=True)
    res["total"] = round(sum(v["nota"] for v in res["tarefas"].values()), 1)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"{rot} TOTAL {res['total']}/100", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--corrigir":
        f = Path(sys.argv[2]); r = json.loads(f.read_text()); ids = {t["id"]: t for t in T["tarefas"]}
        for k, v in r["tarefas"].items():
            v["nota"], v["falhas"] = corrigir(ids[k], v["resposta"])
        r["total"] = round(sum(v["nota"] for v in r["tarefas"].values()), 1); f.write_text(json.dumps(r, ensure_ascii=False, indent=1)); print(r["total"])
    else:
        rodar(*sys.argv[1:5])
