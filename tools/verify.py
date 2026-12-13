"""Recalcula los bloques a partir de los tiempos de cuadro anonimizados."""
import csv
import math
import statistics as stats
import sys
from pathlib import Path

base = Path(__file__).resolve().parents[1] / "benchmarks"


def read(name):
    with (base / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def check(ok):
    if not ok:
        raise ValueError("Datos inconsistentes")


blocks = read("blocks.csv")
check([int(b["cache"]) for b in blocks] == [0, 1, 0, 1, 0])
frames = [[] for b in blocks]
for row in read("frames.csv"):
    i = int(row["block"]) - 1
    check(0 <= i < len(blocks) and row["cache"] == blocks[i]["cache"])
    ms = float(row["ms"])
    check(math.isfinite(ms) and ms > 0 and int(row["frame"]) == len(frames[i]) + 1)
    frames[i].append(ms)

data = [[], []]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="326" viewBox="0 0 760 326">',
       '<title>FPS por bloque en la prisión con límite de 60 FPS</title>',
       '<rect width="760" height="326" rx="12" fill="#111c29"/>',
       '<g fill="#f1f5f9" font-family="sans-serif" font-size="17">',
       '<text x="28" y="36" font-size="21" font-weight="bold">Prisión · cámara fija</text>',
       '<text x="28" y="62">FPS por bloque · límite de 60</text>',
       '<text x="610" y="62">p99 en ms</text>']
for i, (b, times) in enumerate(zip(blocks, frames)):
    check(int(b["block"]) == i + 1 and len(times) > 100)
    fps = 1000 / stats.mean(times)
    p99 = stats.quantiles(times, n=100, method="inclusive")[98]
    check(abs(float(b["fps"]) - fps) <= .005 and abs(float(b["p99_ms"]) - p99) <= .005)
    k = int(b["cache"])
    data[k].append((fps, p99, float(b["rhi_cpu_ms"])))
    print(i + 1, len(times), f"{fps:.2f} FPS   p99 {p99:.2f} ms")
    y = 84 + 48*i
    color, label = ("#4ad9bb", "Con caché") if k else ("#ffb968", "Sin caché")
    svg.extend([f'<text x="28" y="{y+21}">{i+1} · {label}</text>',
                f'<rect x="170" y="{y}" width="{fps*6:.2f}" height="29" rx="4" fill="{color}"/>',
                f'<text x="{180+fps*6:.2f}" y="{y+21}">{fps:.2f}</text>',
                f'<text x="632" y="{y+21}">{p99:.2f}</text>'])
chart = "\n".join(svg + ["</g></svg>", ""])
if "--chart" in sys.argv:
    (base / "fps.svg").write_text(chart, encoding="utf8")
check(chart == (base / "fps.svg").read_text(encoding="utf8"))
off, on = [list(map(stats.mean, zip(*group))) for group in data]
print("FPS, p99, RHI", off, on)
print(f"Cambio de FPS {on[0]/off[0]-1:+.1%}")
