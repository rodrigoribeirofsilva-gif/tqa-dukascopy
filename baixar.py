"""Descarrega BID e ASK M1 diários da Dukascopy para os dias de dias.txt (AAAA-MM-DD separados por espaço ou linha).
Corre no GitHub Actions da conta pessoal. Cada fatia trata os dias com índice i % n == fatia
e pára sozinha ao fim de ORCAMENTO_MIN minutos, para o artefacto subir antes do timeout (02/12/2026)."""
import os, sys, time, urllib.request, urllib.error
from datetime import date
s, fatia, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
orcamento = float(os.environ.get("ORCAMENTO_MIN", "270")) * 60
inicio = time.time()
URL = "https://datafeed.dukascopy.com/datafeed"
dias = [date.fromisoformat(x) for x in open("dias.txt").read().split()]
ok = nada = falha = 0
log = open(f"out/{s}_{fatia}.log", "w")
for i, d in enumerate(dias):
    if i % n != fatia:
        continue
    if time.time() - inicio > orcamento:
        print("ORCAMENTO esgotado antes de", d, file=log, flush=True); break
    for lado in ("BID", "ASK"):
        rel = f"{s}/{d.year}/{d.month-1:02}/{d.day:02}/{lado}_candles_min_1.bi5"
        for t in range(6):
            try:
                req = urllib.request.Request(f"{URL}/{rel}", headers={"User-Agent": "Mozilla/5.0"})
                blob = urllib.request.urlopen(req, timeout=30).read()
                if blob:
                    os.makedirs(os.path.dirname(f"out/{rel}"), exist_ok=True)
                    open(f"out/{rel}", "wb").write(blob); ok += 1
                else:
                    nada += 1
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    nada += 1; break
                print(d, lado, e.code, file=log, flush=True); time.sleep(20 * (t + 1))
            except Exception as e:
                print(d, lado, repr(e)[:80], file=log, flush=True); time.sleep(10 * (t + 1))
        else:
            falha += 1; print("FALHA", rel, file=log, flush=True)
        time.sleep(1.0)
    print(d, "ok", ok, "falha", falha, file=log, flush=True)
print(f"FIM {s} fatia {fatia}: ok={ok} vazio={nada} falha={falha}", file=log, flush=True)
print(f"FIM {s} fatia {fatia}: ok={ok} vazio={nada} falha={falha}")
