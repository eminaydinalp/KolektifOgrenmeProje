#!/usr/bin/env python3
"""Rapor ve sunumdaki sayıları, tabloları ve şekilleri doğrudan sonuç dosyalarından üretir.
  report/numbers.tex     metindeki sayılar (\\newcommand)
  report/tables/*.tex    tablolar
  report/figures/*.pdf   şekiller
Girdi: results/*/answers.jsonl, results/*/train_log.jsonl, data/final/*.jsonl
Kullanım (matplotlib gerekir): python scripts/make_report_assets.py
"""
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "report"
FIG, TAB = OUT / "figures", OUT / "tables"
TOPICS = [("turkce", "Türkçe"), ("sosyal", "Sosyal"), ("matematik", "Matematik"), ("fen", "Fen")]
MODELS = [("base", "Temel model", "#9c9c9c"), ("tam", "Tam model", "#257de0"), ("uzman", "Uzmanlar", "#f47230"),
          ("opd", "OPD (4 uzman)", "#00b894"), ("tek", "OPD (tek öğretmen)", "#f2a600")]
NAME = {k: n for k, n, _ in MODELS}
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "pdf.fonttype": 42})


def load(run):
    return {r["id"]: r for r in map(json.loads, open(RES / run / "answers.jsonl", encoding="utf-8"))}


def log(run):
    return [json.loads(l) for l in open(RES / run / "train_log.jsonl", encoding="utf-8")]


def k(r):
    return sum(s == r["gold"] for s in r["samples"])


def tr(x, d=1):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def tex(x, d=1, sign=False):
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    s = s.replace(".", "{,}")
    return f"${s}$"


def mean_ci(v):
    m = sum(v) / len(v)
    se = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
    return m, 1.96 * se, (math.erfc(abs(m / se) / math.sqrt(2)) if se else 1.0)


def acc(D, ids):
    return mean_ci([25 * k(D[i]) for i in ids])


def diff(A, B, ids):
    d = [25 * (k(A[i]) - k(B[i])) for i in ids]
    return (*mean_ci(d), sum(x > 0 for x in d), sum(x < 0 for x in d))


def ptex(p):
    return "$<0{,}001$" if p < 0.001 else tex(p, 3)


def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---- Veri ----
uz = {}
for t, _ in TOPICS:
    uz.update(load(f"sft_zor_{t}_think_n4"))
M = {"base": load("base_think_n4"), "tam": load("sft_zor_think_n4"), "uzman": uz,
     "opd": load("opd_think_n4"), "tek": load("opd_tek_think_n4")}
IDS = sorted(M["base"])
BY = {t: [i for i in IDS if M["base"][i]["test"] == t] for t, _ in TOPICS}
for D in M.values():
    assert set(D) == set(IDS) and all(len(r["samples"]) == 4 for r in D.values())
V = {"base": load("val_base_n4"), "tam": load("val_sft_zor_n4"), "opd": load("val_opd_n4"), "tek": load("val_opd_tek_n4")}
VI = sorted(V["base"])
num = {}
CAP = {"base": "Base", "tam": "Tam", "uzman": "Uzman", "opd": "Opd", "tek": "Tek"}

# ---- Tablo: veri ----
rows = {s: [json.loads(l) for l in open(ROOT / f"data/final/{s}.jsonl", encoding="utf-8")] for s in ("train", "test")}
sft = json.loads((ROOT / "data/sft_zor/stats.json").read_text(encoding="utf-8"))
val = set(json.loads((ROOT / "data/sft/val_ids.json").read_text(encoding="utf-8")))
cn = {s: Counter(r["test"] for r in rows[s]) for s in rows}
cv = Counter(r["test"] for r in rows["train"] if r["id"] in val)
ilk_n = {t: json.loads((RES / f"sft_{t}/config.json").read_text(encoding="utf-8"))["train"] for t, _ in TOPICS}
lines = [r"\begin{tabular}{lrrrrr}", r"\toprule", r" & \multicolumn{3}{c}{Soru} & \multicolumn{2}{c}{SFT örneği} \\",
         r"\cmidrule(lr){2-4}\cmidrule(lr){5-6}", r"Konu & Eğitim & Doğrulama & Test & İlk veri & Yeni veri \\", r"\midrule"]
for t, n in TOPICS:
    lines.append(f"{n} & {cn['train'][t] - cv[t]} & {cv[t]} & {cn['test'][t]} & {ilk_n[t]} & {sft['konu'][t]} \\\\")
lines += [r"\midrule", f"Toplam & {len(rows['train']) - len(val)} & {len(val)} & {len(rows['test'])} & {sum(ilk_n.values())} & {sft['sft_train']} \\\\",
          r"\bottomrule", r"\end{tabular}"]
(TAB / "data.tex").write_text("\n".join(lines), encoding="utf-8")

# ---- Ana sonuçların sayıları ----
for m, n, _ in MODELS:
    D = M[m]
    a, ci, _p = acc(D, IDS)
    maj = 100 * sum(D[i]["correct"] for i in IDS) / len(IDS)
    off = [D[i] for i in IDS if not D[i]["optional"]]
    net = sum(r["correct"] for r in off) - sum(r["pred"] is not None and not r["correct"] for r in off) / 4
    none = sum(s is None for i in IDS for s in D[i]["samples"])
    wrong = 100 * sum(s is not None and s != D[i]["gold"] for i in IDS for s in D[i]["samples"]) / 2000
    c = CAP[m]
    num |= {f"acc{c}": tex(a), f"ci{c}": tex(ci), f"maj{c}": tex(maj), f"net{c}": tex(net, 2), f"none{c}": str(none),
            f"wrong{c}": tex(wrong), f"zero{c}": str(sum(k(r) == 0 for r in D.values())), f"four{c}": str(sum(k(r) == 4 for r in D.values()))}
# ---- Tablo: konular ----
GRUP = [(t, n, BY[t]) for t, n in TOPICS] + [("hepsi", "Tümü", IDS)]
lines = [r"\begin{tabular}{lccccc}", r"\toprule", "Model & " + " & ".join(n for _, n, _ in GRUP) + r" \\",
         " & " + " & ".join(f"({len(ids)})" for _, _, ids in GRUP) + r" \\", r"\midrule"]
best = {t: max(acc(M[m], ids)[0] for m in M) for t, _, ids in GRUP}
for m, n, _ in MODELS:
    cells = []
    for t, tn, ids in GRUP:
        a = acc(M[m], ids)[0]
        cells.append(f"\\textbf{{{tr(a)}}}" if a == best[t] else tr(a))
        num[f"top{CAP[m]}{t.capitalize()}"] = tex(a)
    lines.append(f"{n} & " + " & ".join(cells) + r" \\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "topics.tex").write_text("\n".join(lines), encoding="utf-8")

# ---- Eşli farklar ----
PAIRS = [("tam", "base", "Tam model − Temel"), ("uzman", "base", "Uzmanlar − Temel"), ("uzman", "tam", "Uzmanlar − Tam model"),
         ("opd", "tam", "OPD (4 uzman) − Tam model"), ("tek", "tam", "OPD (tek öğr.) − Tam model"),
         ("opd", "tek", "OPD (4 uzman) − OPD (tek öğr.)")]
res = {(a, b): diff(M[a], M[b], IDS) for a, b in [(x, y) for x, y, _ in PAIRS] + [("opd", "base"), ("tek", "base"), ("opd", "uzman"), ("tek", "uzman")]}
for (a, b), (m, ci, p, w, l) in res.items():
    c = CAP[a] + "Vs" + CAP[b]
    num |= {f"d{c}": tex(m, 2, True), f"u{c}": tex(abs(m), 2), f"dci{c}": tex(ci, 2), f"p{c}": ptex(p), f"w{c}": str(w), f"l{c}": str(l)}
for t, _ in TOPICS:
    for a, b in (("opd", "tek"), ("uzman", "tam"), ("tam", "base")):
        m, ci, p, *_x = diff(M[a], M[b], BY[t])
        c = CAP[a] + "Vs" + CAP[b] + t.capitalize()
        num |= {f"d{c}": tex(m, 1, True), f"dci{c}": tex(ci), f"p{c}": ptex(p)}
for m in V:
    num[f"val{CAP[m]}"] = tex(acc(V[m], VI)[0])
m, ci, p, *_x = diff(V["opd"], V["tam"], VI)
num |= {"dValOpdVsTam": tex(m, 1, True), "dciValOpdVsTam": tex(ci), "pValOpdVsTam": ptex(p)}

for name, size, fs in (("diffs", (3.45, 2.05), 7), ("diffs_slide", (6.2, 3.0), 10)):
    fig, ax = plt.subplots(figsize=size)
    ax.axvline(0, color=INK2, lw=0.9)
    for y, (a, b, lab) in enumerate(PAIRS):
        m, ci, p, *_x = res[a, b]
        sig = abs(m) > ci
        col = "#257de0" if sig else "#9c9c9c"
        ax.plot([m - ci, m + ci], [y, y], color=col, lw=2, solid_capstyle="round")
        ax.plot(m, y, "o", color=col, ms=fs * 0.8, mec="white", mew=0.8)
        ax.text(6.2, y, f"{m:+.2f}".replace(".", ",").replace("-", "−"), va="center", ha="left", fontsize=fs, color=INK)
    ax.set_yticks(range(len(PAIRS)), [x[2] for x in PAIRS], fontsize=fs, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(-2.6, 6)
    ax.tick_params(axis="x", labelsize=fs)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Doğruluk farkı (puan) ve %95 güven aralığı", fontsize=fs)
    save(fig, name)

# ---- Tablo: eşli farklar (rapor) ----
lines = [r"\begin{tabular}{lccc}", r"\toprule", r"Karşılaştırma & Fark (puan) & $p$ & Daha iyi / daha kötü \\", r"\midrule"]
for i, (a, b) in enumerate((("tam", "base"), ("uzman", "base"), ("opd", "base"), ("tek", "base"),
                            ("uzman", "tam"), ("opd", "tam"), ("tek", "tam"), ("opd", "tek"))):
    m, ci, p, w, l = res[a, b]
    if i in (4, 7):
        lines.append(r"\midrule")
    lines.append(f"{NAME[a]} $-$ {NAME[b]} & {tex(m, 2, True)} $\\pm$ {tex(ci, 2)} & {ptex(p)} & {w} / {l} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "farklar.tex").write_text("\n".join(lines), encoding="utf-8")

# ---- Şekil: ana doğruluk (sunum) ----
fig, ax = plt.subplots(figsize=(6.0, 2.9))
for y, (m, n, c) in enumerate(MODELS):
    a, ci, _p = acc(M[m], IDS)
    ax.barh(y, a, color=c, height=0.62)
    ax.text(a + 0.6, y, tr(a), va="center", fontsize=12, fontweight="bold", color=INK)
ax.set_yticks(range(5), [n for _, n, _ in MODELS], fontsize=11, color=INK)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel("Test doğruluğu (%), 500 soru × 4 cevap", fontsize=10)
ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", length=0)
save(fig, "main_slide")

# ---- Şekil: konular (sunum) ----
for name, ms, size in (("topics_slide", MODELS, (7.4, 2.9)),):
    fig, ax = plt.subplots(figsize=size)
    w = 0.8 / len(ms)
    for j, (m, n, c) in enumerate(ms):
        for x, (t, _) in enumerate(TOPICS):
            a, xx = acc(M[m], BY[t])[0], x + (j - (len(ms) - 1) / 2) * w
            ax.bar(xx, a, width=w - 0.02, color=c, label=n if x == 0 else None)
            ax.text(xx, a + 1, f"{a:.0f}", ha="center", fontsize=7.5 if len(ms) > 3 else 10, color=INK)
    ax.set_xticks(range(4), [f"{n} ({len(BY[t])})" for t, n in TOPICS], fontsize=10, color=INK)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Doğruluk (%)", fontsize=10)
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.18), fontsize=8.5, handlelength=1, columnspacing=1.2)
    save(fig, name)

# ---- Sunum: denemelerin sırası (ilk SFT verisi, teşhis, doğrulama ölçümü) ----
def hbar(name, items, xlabel, size, fs=(12, 11, 10)):
    fig, ax = plt.subplots(figsize=size)
    for y, (_, a, c) in enumerate(items):
        ax.barh(y, a, color=c, height=0.6)
        ax.text(a + 0.8, y, tr(a), va="center", fontsize=fs[0], fontweight="bold", color=INK)
    ax.set_yticks(range(len(items)), [n for n, _, _ in items], fontsize=fs[1], color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel(xlabel, fontsize=fs[2])
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    save(fig, name)


ILK = {"base": load("base_think"), "tam": load("sft_full_think"), "uzman": {}}
for t, _ in TOPICS:  # her soru kendi konusunun ilk uzmanından
    ILK["uzman"].update({i: r for i, r in load(f"sft_{t}_think").items() if r["test"] == t})
ilk = {}
for m, D in ILK.items():
    assert set(D) == set(IDS) and all(len(r["samples"]) == 1 for r in D.values())
    ilk[m] = 100 * sum(r["samples"][0] == r["gold"] for r in D.values()) / len(IDS)
    num[f"ilk{CAP[m]}"] = tex(ilk[m])
hbar("ilk_slide", [("Temel model", ilk["base"], "#9c9c9c"), ("İlk tam model", ilk["tam"], "#257de0"), ("İlk uzmanlar", ilk["uzman"], "#f47230")],
     "Test doğruluğu (%), 500 soru × 1 cevap", (6.0, 2.1))

hbar("yeni_slide", [(NAME[m], acc(M[m], IDS)[0], c) for m, _, c in MODELS[:3]],
     "Test doğruluğu (%), 500 soru × 4 cevap", (6.0, 2.4))
for name, n, h in (("opd_slide", 4, 2.9), ("hepsi_slide", 5, 3.4)):  # aynı grafiğe OPD, sonra kontrol deneyi eklenir
    hbar(name, [(NAME[m], acc(M[m], IDS)[0], c) for m, _, c in MODELS[:n]], "Test doğruluğu (%), 500 soru × 4 cevap", (6.0, h))
hbar("hepsi", [(NAME[m], acc(M[m], IDS)[0], c) for m, _, c in MODELS], "Test doğruluğu (%), 500 soru × 4 cevap", (3.45, 1.65), (7.5, 7.5, 7))

# Yıllara göre soru sayısı (Ödev 3 sunumundaki şeklin karşılığı)
yil = Counter((s == "test", r["year"] + (0.5 if "ornek" in r["source_pdf"] else 0), r["exam"]) for s in rows for r in rows[s])
for name, size, fs in (("yil_slide", (8.6, 2.1), (6.5, 7.5, 9)), ("yil", (7.1, 1.25), (5.5, 6, 7))):
    fig, ax = plt.subplots(figsize=size)
    for x, (test, y, e) in enumerate(sorted(yil)):
        v = yil[test, y, e]
        ax.bar(x, v, color="#f47230" if test else "#257de0", width=0.7, label={0: "Eğitim", len(yil) - 1: "Test"}.get(x))
        ax.text(x, v + 3, str(v), ha="center", fontsize=fs[1], color=INK)
    ax.set_xticks(range(len(yil)), ["TYT\nörnek" if y % 1 else f"{e}\n{y}" for _, y, e in sorted(yil)], fontsize=fs[0])
    ax.set_ylabel("Soru sayısı", fontsize=fs[2])
    ax.set_ylim(0, 195)
    ax.set_xlim(-0.6, len(yil) - 0.4)
    ax.tick_params(axis="y", labelsize=fs[1] + 1)
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.22), fontsize=fs[2])
    save(fig, name)

V1 = load("val_sft_full_n4")
num["valIlk"] = tex(acc(V1, VI)[0])
for c, D in (("Base", V["base"]), ("Ilk", V1), ("Tam", V["tam"])):
    num[f"valNone{c}"] = str(sum(s is None for r in D.values() for s in r["samples"]))
hbar("val_slide", [("Temel model", acc(V["base"], VI)[0], "#9c9c9c"), ("İlk veri", acc(V1, VI)[0], "#8fbdf0"), ("Yeni veri", acc(V["tam"], VI)[0], "#257de0")],
     "Doğrulama doğruluğu (%), 118 soru × 4 cevap", (5.4, 2.1))
m, ci, p, *_x = diff(V["tam"], V1, VI)
num |= {"dValYeniVsIlk": tex(m, 1, True), "dciValYeniVsIlk": tex(ci)}
for c, A in (("Ilk", V1), ("Tam", V["tam"])):
    m, ci, p, *_x = diff(A, V["base"], VI)
    num |= {f"dVal{c}VsBase": tex(m, 1, True), f"dciVal{c}VsBase": tex(ci), f"pVal{c}VsBase": ptex(p)}

# ---- Tablo: ilk ve yeni verinin karşılaştırılması (rapor) ----
lines = [r"\begin{tabular}{lccc}", r"\toprule", r" & Test & \multicolumn{2}{c}{Doğrulama} \\", r"\cmidrule(lr){2-2}\cmidrule(lr){3-4}",
         r" & 500 soru $\times$ 1 & 118 soru $\times$ 4 & Cevapsız \\", r"\midrule"]
for n, a, D in (("Temel model", ilk["base"], V["base"]), ("Tam model, ilk veri", ilk["tam"], V1),
                ("Uzmanlar, ilk veri", ilk["uzman"], None), ("Tam model, yeni veri", None, V["tam"])):
    v = (tex(acc(D, VI)[0]), str(sum(s is None for r in D.values() for s in r["samples"]))) if D else ("--", "--")
    lines.append(f"{n} & {tex(a) if a else '--'} & {v[0]} & {v[1]} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "deneme.tex").write_text("\n".join(lines), encoding="utf-8")

# İlk verinin dağılımı ve 1700 soru, Ödev 3'teki 4B üretiminden sayıldı (o dosya bu depoda yok)
sft1 = json.loads((ROOT / "data/sft/stats.json").read_text(encoding="utf-8"))
kat = sft["kategori"]
YENI = (kat["4B 4/4"], kat["4B yok"], sum(kat[f"4B {j}/4"] for j in range(4)))
ESKI = (1067, 515, 913)
assert sum(ESKI) == sft1["sft_train"] and sum(YENI) == sft["sft_train"]
num |= {"nEski": str(sum(ESKI)), "nYeni": str(sum(YENI)), "nZorEski": str(ESKI[2]), "nZorYeni": str(YENI[2]),
        "nKolay": str(kat["4B 4/4"]), "nBilinen": "1700", "pKolay": tex(100 * kat["4B 4/4"] / 1700, 0)}
fig, ax = plt.subplots(figsize=(7.4, 1.9))
for y, parts in enumerate((ESKI, YENI)):
    x = 0
    for v, c, ink, n in zip(parts, ("#cfcfcf", "#a3a3a3", "#257de0"), (INK, INK, "white"),
                            ("4B zaten biliyor (4/4)", "ÖSS (4B ile denenmedi)", "4B en az bir kez yanılıyor")):
        ax.barh(y, v, left=x, color=c, height=0.6, edgecolor="white", linewidth=1.5, label=n if y == 0 else None)
        ax.text(x + v / 2, y, str(v), ha="center", va="center", fontsize=11, fontweight="bold", color=ink)
        x += v
    ax.text(x + 40, y, str(x), va="center", fontsize=12, fontweight="bold", color=INK)
ax.set_yticks((0, 1), ("İlk veri", "Yeni veri"), fontsize=11, color=INK)
ax.invert_yaxis()
ax.set_xlim(0, 3800)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.grid(visible=False)
ax.tick_params(axis="y", length=0)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.28), fontsize=9.5, handlelength=1, columnspacing=1.4)
save(fig, "veri_slide")

# ---- Şekil: OPD eğrisi ----
kl = {r: [x["val_kl"] for x in log(f)if "val_kl" in x] for r, f in (("opd", "opd"), ("tek", "opd_tek"))}
for name, size, fs in (("kl", (3.45, 1.5), 7), ("kl_slide", (5.2, 2.9), 10)):
    fig, ax = plt.subplots(figsize=size)
    for (r, v), c, mk in zip(kl.items(), ("#00b894", "#f2a600"), ("o", "s")):
        ax.plot(range(9), v, color=c, lw=2, marker=mk, ms=fs * 0.6, mec="white", mew=0.6, label=NAME[r])
    ax.set_ylim(0, 0.05)
    ax.set_xticks(range(9))
    ax.yaxis.set_major_formatter(lambda x, _: f"{x:.2f}".replace(".", ","))
    ax.tick_params(labelsize=fs)
    ax.set_xlabel("Tamamlanan tur", fontsize=fs)
    ax.set_ylabel("Doğrulama KL", fontsize=fs)
    ax.legend(fontsize=fs)
    save(fig, name)
top1 = [x["val_top1"] for x in log("opd") if "val_top1" in x]
num |= {"klOpdStart": tex(kl["opd"][0], 4), "klOpdEnd": tex(kl["opd"][-1], 4), "klTekStart": tex(kl["tek"][0], 4),
        "klTekEnd": tex(kl["tek"][-1], 4), "topStart": tex(100 * top1[0]), "topEnd": tex(100 * top1[-1])}

# ---- Maliyet ve diğer sayılar ----
sftmin = {r: [x for x in log(f"sft_zor{r}") if "min" in x][-1]["min"] for r in ("", "_turkce", "_sosyal", "_matematik", "_fen")}
um = sum(v for r, v in sftmin.items() if r)
OPDMIN = {"opd": 280, "opd_tek": 255}  # logs/zincir_opd.log ve logs/zincir_opd_tek.log başlangıç/bitiş saatleri
num |= {"hTam": tex(sftmin[""] / 60), "hUzman": tex(um / 60), "hOpd": tex(OPDMIN["opd"] / 60), "hTek": tex(OPDMIN["opd_tek"] / 60),
        "hOpdSum": tex((um + OPDMIN["opd"]) / 60), "hTekSum": tex((sftmin[""] + OPDMIN["opd_tek"]) / 60)}


# Sunum: eğitim süreleri (OPD çubuklarında önce öğretmenin SFT süresi)
def sure(m):
    return f"{round(m) // 60} sa {round(m) % 60} dk"


SURE = [("tam", sftmin[""], 0), ("uzman", um, 0), ("opd", um, OPDMIN["opd"]), ("tek", sftmin[""], OPDMIN["opd_tek"])]
num |= {"sTam": f"\\text{{{sure(sftmin[''])}}}", "sUzman": f"\\text{{{sure(um)}}}"}
for c, m, o in (("Opd", um, OPDMIN["opd"]), ("Tek", sftmin[""], OPDMIN["opd_tek"])):
    num |= {f"s{c}": f"\\text{{{sure(o)}}}", f"s{c}Sum": f"\\text{{{sure(round(m) + o)}}}"}
for name, size, fi, fo in (("sure_slide", (8.0, 2.9), 10.5, 12), ("sure", (3.45, 1.45), 6, 7)):
    fig, ax = plt.subplots(figsize=size)
    for y, (m, sft_dk, opd_dk) in enumerate(SURE):
        ax.barh(y, sft_dk, color="#257de0", height=0.6, edgecolor="white", label="SFT" if y == 0 else None)
        if opd_dk:
            ax.text(sft_dk / 2, y, sure(sft_dk), ha="center", va="center", fontsize=fi, color="white")
            ax.barh(y, opd_dk, left=sft_dk, color="#00856c", height=0.6, edgecolor="white", label="OPD" if m == "opd" else None)
            ax.text(sft_dk + opd_dk / 2, y, sure(opd_dk), ha="center", va="center", fontsize=fi, color="white")
        ax.text(sft_dk + opd_dk + 8, y, sure(round(sft_dk) + opd_dk), va="center", fontsize=fo, fontweight="bold", color=INK)
    ax.set_yticks(range(4), ["4 uzman (toplam)" if m == "uzman" else NAME[m] for m, _, _ in SURE], fontsize=fo if name == "sure" else 11, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 610)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.grid(visible=False)
    ax.tick_params(axis="y", length=0)
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.45, 1.16 if name == "sure_slide" else 1.24), fontsize=fo if name == "sure" else 10.5, handlelength=1)
    save(fig, name)
S0 = [x["val_loss"] for x in log("sft_zor") if "val_loss" in x]
num |= {"lossStart": tex(S0[0], 3), "lossEnd": tex(S0[-1], 3)}
for m in M:
    num[f"med{CAP[m]}"] = str(round(st.median(t for r in M[m].values() for t in r["tokens"])))

(OUT / "numbers.tex").write_text("% scripts/make_report_assets.py üretir, elle değiştirme\n" + "\n".join(
    f"\\newcommand{{\\{a}}}{{\\ensuremath{{{b.strip('$')}}}}}" for a, b in num.items()) + "\n", encoding="utf-8")
for a, b in num.items():
    print(a, b.replace("{,}", ","))
