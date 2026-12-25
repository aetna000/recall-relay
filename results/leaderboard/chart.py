"""Draw the charts from scores.json. Needs matplotlib: python results/leaderboard/chart.py"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "scores.json")))
S, N = D["systems"], D["questions"]
WORDS = {5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}
TITLE = f"{WORDS.get(len(S), len(S))} AI memory systems, one test"
for s in S:
    s["pct"] = 100 * s["correct"] / N
    s["usd"] = s["save_usd"] + s["read_usd"]
    assert sum(s["by_type"]) == s["correct"], s["name"]
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "svg.fonttype": "path"})
THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", soft="#666666", grid="#e8e8e8", track="#f3f3f3", original="#257de0", ai="#f47230", lo="#e6f1fe", hi="#1b64be"),
    "dark": dict(bg="#191919", ink="#efefef", soft="#9c9c9c", grid="#333333", track="#242424", original="#338ced", ai="#e76624", lo="#20303f", hi="#338ced"),
}

def title(fig, t, head, sub):
    fig.text(.045, .925, head, size=27, weight="bold", color=t["ink"], va="center")
    fig.text(.045, .868, sub, size=14, color=t["soft"], va="center")

def clean(ax, t):
    ax.set_facecolor(t["bg"])
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, colors=t["soft"], labelsize=12)

def save(fig, name, t):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(HERE, f"{name}.{ext}"), dpi=150, facecolor=t["bg"])
    plt.close(fig)

def clock(v):
    return f"{v:.2g} s" if v < 10 else f"{v:.0f} s" if v < 60 else f"{v / 60:.1f} min" if v < 600 else f"{v / 60:.0f} min"

def main(mode, t):
    fig = plt.figure(figsize=(16, 9), facecolor=t["bg"])
    title(fig, t, TITLE, "50 LongMemEval questions · same Gemini Helium reader · same 16,000-byte evidence limit · answers marked blind")
    for x, k, l in ((.045, "original", "Keeps the original messages, no AI when saving"), (.335, "ai", "AI writes the memories when saving")):
        fig.text(x, .815, "●", color=t[k], size=15, va="center"); fig.text(x + .017, .815, l, color=t["ink"], size=13, va="center")
    ax = fig.add_axes([.125, .13, .285, .58]); clean(ax, t)
    fig.text(.045, .75, "Correct answers", size=16, weight="bold", color=t["ink"])
    for i, s in enumerate(S):
        ax.add_patch(Rectangle((0, i - .24), 100, .48, color=t["track"], lw=0))
        ax.add_patch(Rectangle((0, i - .24), s["pct"] - 2, .48, color=t[s["memory"]], lw=0))
        ax.add_patch(FancyBboxPatch((s["pct"] - 4, i - .24), 4, .48, boxstyle="round,pad=0,rounding_size=.9", mutation_aspect=.07, color=t[s["memory"]], lw=0))
        ax.text(104, i, f"{s['pct']:.0f}%", size=19, weight="bold", color=t["ink"], va="center")
        ax.text(125, i, f"{s['correct']}/{N}", size=12, color=t["soft"], va="center")
    ax.set(xlim=(0, 142), ylim=(len(S) - .5, -.5), xticks=[])
    ax.set_yticks(range(len(S)), [s["name"] for s in S], size=14, color=t["ink"])
    ax = fig.add_axes([.435, .13, .19, .58]); clean(ax, t)
    fig.text(.435, .75, "Time to save", size=16, weight="bold", color=t["ink"])
    lo = min(.1, min(s["save_seconds"] for s in S) / 2); hi = max(3600, max(s["save_seconds"] for s in S) * 3)
    ax.set_xscale("log"); ax.set(xlim=(lo, hi), ylim=(len(S) - .5, -.5), yticks=[]); ax.minorticks_off()
    marks = [(1, "1 s"), (60, "1 min"), (3600, "1 hour")]
    ax.set_xticks([v for v, _ in marks], [l for _, l in marks]); ax.grid(axis="x", color=t["grid"], lw=1); ax.set_axisbelow(True)
    for i, s in enumerate(S):
        ax.plot([lo, s["save_seconds"]], [i, i], color=t[s["memory"]], lw=2, solid_capstyle="butt")
        ax.scatter(s["save_seconds"], i, s=190, color=t[s["memory"]], edgecolor=t["bg"], lw=2, zorder=3)
        ax.annotate(clock(s["save_seconds"]) + ("*" if s.get("other_computer") else ""), (s["save_seconds"], i), (0, 19), textcoords="offset points", ha="center", va="center", size=14, weight="bold", color=t["ink"])
    ax = fig.add_axes([.70, .17, .265, .54]); clean(ax, t)
    fig.text(.665, .75, "Accuracy against AI cost", size=16, weight="bold", color=t["ink"])
    usd, pct = [s["usd"] for s in S], [s["pct"] for s in S]
    ticks = [.01, .03, .1, .3, 1, 3, 10, 30, 100, 300, 1000]
    x0, x1 = min(.15, max(.005, min(usd)) * .6), max(35, max(usd) * 2)
    y0, y1 = min(66, max(-4, min(pct) - 6)), min(104, max(94, max(pct) + 8))
    ax.set_xscale("log"); ax.set(xlim=(x0, x1), ylim=(y0, y1)); ax.grid(color=t["grid"], lw=1); ax.set_axisbelow(True)
    ticks = [v for v in ticks if x0 <= v <= x1]
    ax.set_xticks(ticks, [f"${v:g}" if v >= 1 else f"${v:.2f}" for v in ticks]); ax.minorticks_off()
    step = 5 if y1 - y0 < 45 else 20
    ys = [v for v in range(0, 101, step) if y0 <= v <= y1]; ax.set_yticks(ys, [f"{v}%" for v in ys])
    ax.set_xlabel("AI cost, all 50 questions (log scale)", size=12, color=t["soft"], labelpad=10)
    pts = [ax.transData.transform((max(u, x0), p)) * 72 / fig.dpi for u, p in zip(usd, pct)]
    L, B, R, T = (v * 72 / fig.dpi for v in ax.bbox.extents); R += 14
    taken = [(x - 11, y - 11, x + 11, y + 11) for x, y in pts]
    for s, (px, py) in zip(S, pts):
        cost = f"about ${s['usd']:.1f}0" if s.get("estimated") else f"${s['usd']:.2f}"
        w = max(len(s["name"]) * 8.6, len(cost) * 6.4) / 2
        # Put the label where it covers no other label or dot: above, below, beside, then further away.
        spots = [(0, 29), (0, -29), (w + 16, 0), (-w - 16, 0), (w, 34), (-w, 34), (w, -34), (-w, -34), (0, 63), (0, -63), (0, -97)]
        boxes = [(px + dx - w, py + dy - 16, px + dx + w, py + dy + 16) for dx, dy in spots]
        clear = [L <= b[0] and b[2] <= R and B <= b[1] and b[3] <= T and all(b[2] <= o[0] or o[2] <= b[0] or b[3] <= o[1] or o[3] <= b[1] for o in taken) for b in boxes]
        i = clear.index(True) if True in clear else 0
        dx, dy = spots[i]; taken.append(boxes[i])
        ax.scatter(max(s["usd"], x0), s["pct"], s=330, color=t[s["memory"]], edgecolor=t["bg"], lw=2, zorder=3)
        at = dict(xy=(max(s["usd"], x0), s["pct"]), textcoords="offset points", ha="center", va="center", annotation_clip=False)
        ax.annotate(s["name"], xytext=(dx, dy + 7), size=14, weight="bold", color=t["ink"], **at)
        ax.annotate(cost, xytext=(dx, dy - 8), size=11.5, color=t["soft"], **at)
    fig.text(.045, .045, "Time to save one history of about 48 conversations, median, log scale. *Another computer, and LEDGE does more work when searching. Costs that say “about” are estimates.", size=11, color=t["soft"])
    fig.text(.955, .045, "github.com/aetna000/recall-relay", size=11, color=t["soft"], ha="right")
    save(fig, f"scores-{mode}", t)

def types(mode, t):
    fig = plt.figure(figsize=(16, 8), facecolor=t["bg"])
    title(fig, t, "What each system gets right", "Correct answers by type of question")
    ax = fig.add_axes([.125, .09, .84, .65]); clean(ax, t)
    cm = LinearSegmentedColormap.from_list("b", [t["lo"], t["hi"]]); T = list(D["types"].items())
    order = [4, 5, 3, 2, 1, 0]
    for i, s in enumerate(S):
        for x, j in enumerate(order):
            v, n = s["by_type"][j], T[j][1]; f = v / n; c = cm(f)
            ax.add_patch(FancyBboxPatch((x + .025, i + .05), .95, .9, boxstyle="round,pad=0,rounding_size=.05", color=c, lw=0))
            lum = .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
            ink = "#191919" if lum > .45 else "#ffffff"
            ax.text(x + .5, i + .5, f"{v}/{n}", ha="center", va="center", size=18, weight="bold", color=ink)
    ax.set(xlim=(0, 6), ylim=(len(S), 0)); ax.xaxis.tick_top()
    ax.set_xticks([x + .5 for x in range(6)], [T[j][0] for j in order], size=13.5, color=t["ink"])
    ax.set_yticks([i + .5 for i in range(len(S))], [s["name"] for s in S], size=14.5, color=t["ink"])
    save(fig, f"types-{mode}", t)

for m, t in THEMES.items():
    main(m, t); types(m, t)
