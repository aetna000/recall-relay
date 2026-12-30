"""Draw the charts from scores.json. Needs matplotlib: python results/leaderboard/chart.py"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea, VPacker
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
    "light": dict(bg="#ffffff", ink="#191919", soft="#666666", grid="#e8e8e8", track="#f3f3f3", original="#257de0", ai="#f47230", lo="#e6f1fe", hi="#1b64be", win="#00785a"),
    "dark": dict(bg="#191919", ink="#efefef", soft="#9c9c9c", grid="#333333", track="#242424", original="#338ced", ai="#e76624", lo="#20303f", hi="#338ced", win="#35cfa0"),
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

def underline(fig, texts, color):
    """Mark the best results with a line as well as a colour, so the graph works without colour."""
    fig.canvas.draw()
    for x in texts:
        (x0, y0), (x1, _) = fig.transFigure.inverted().transform(x.get_window_extent())
        fig.add_artist(Line2D([x0, x1], [y0, y0], color=color, lw=1.6, zorder=6))

def clock(v):
    return f"{v:.2g} s" if v < 10 else f"{v:.0f} s" if v < 60 else f"{v / 60:.1f} min" if v < 600 else f"{v / 60:.0f} min"

def money(s):
    return f"about ${s['usd']:.1f}0" if s.get("estimated") else f"${s['usd']:.2f}"

def main(mode, t):
    """One graph: height is accuracy, left to right is time to save, bubble area is AI cost. Labels add time to search."""
    fig = plt.figure(figsize=(16, 9), facecolor=t["bg"])
    title(fig, t, TITLE, "Accuracy, speed and cost on the same 50 LongMemEval questions, with the same Gemini Helium reader")
    for x, k, l in ((.045, "original", "Keeps the original messages, no AI when saving"), (.335, "ai", "AI writes the memories when saving")):
        fig.text(x, .82, "●", color=t[k], size=15, va="center"); fig.text(x + .017, .82, l, color=t["ink"], size=13, va="center")
    wins = [fig.text(.555, .82, "Underlined", color=t["win"], size=13, weight="bold", va="center")]
    fig.text(.622, .82, "Best in the test", color=t["ink"], size=13, va="center")
    ax = fig.add_axes([.095, .165, .87, .59]); clean(ax, t)
    xs, pct = [s["save_seconds"] for s in S], [s["pct"] for s in S]
    x0, x1 = min(.1, min(xs) * .4), max(5400, max(xs) * 4)
    y0, y1 = min(66, max(-6, min(pct) - 8)), 96 if max(pct) < 90 else 106
    ax.set_xscale("log"); ax.set(xlim=(x0, x1), ylim=(y0, y1)); ax.grid(color=t["grid"], lw=1); ax.set_axisbelow(True); ax.minorticks_off()
    ticks = [v for v in ((.01, "0.01 s"), (.1, "0.1 s"), (1, "1 second"), (10, "10 seconds"), (60, "1 minute"), (600, "10 minutes"), (3600, "1 hour"), (36000, "10 hours")) if x0 <= v[0] <= x1]
    ax.set_xticks([v for v, _ in ticks], [l for _, l in ticks], size=13)
    ys = [v for v in range(0, 101, 5 if y1 - y0 < 45 else 20) if y0 <= v <= y1]; ax.set_yticks(ys, [f"{v}%" for v in ys], size=13)
    ax.set_xlabel("Time to save one history of about 48 conversations (log scale)", size=14, color=t["ink"], labelpad=12)
    fig.text(.045, .772, "Correct answers", size=14, color=t["ink"], va="center")
    top = max(s["usd"] for s in S)
    radius = lambda usd: max(6, 46 * (usd / top) ** .5)
    pts = [ax.transData.transform((x, p)) * 72 / fig.dpi for x, p in zip(xs, pct)]
    L, B, R, T = (v * 72 / fig.dpi for v in ax.bbox.extents)
    taken = [(x - radius(s["usd"]), y - radius(s["usd"]), x + radius(s["usd"]), y + radius(s["usd"])) for s, (x, y) in zip(S, pts)]
    for s, x, (px, py) in sorted(zip(S, xs, pts), key=lambda v: -v[0]["usd"]):
        r = radius(s["usd"])
        ax.scatter(x, s["pct"], s=(2 * r) ** 2, color=t[s["memory"]], alpha=.88, edgecolor=t["bg"], lw=2, zorder=3)
        star = "*" if s.get("other_computer") else ""
        ink, soft = (17, "bold", t["ink"]), (13, "normal", t["soft"])
        best = lambda field, pick, plain: (plain[0], "bold", t["win"]) if s[field] == pick(o[field] for o in S) else plain
        lines = [[(f"{s['name']}  ", ink), (f"{s['correct']}/{N}", best("correct", max, ink))],
                 [("save ", soft), (clock(s["save_seconds"]) + star, best("save_seconds", min, soft))],
                 [("search ", soft), (clock(s["search_seconds"]) + star, best("search_seconds", min, soft))],
                 [(money(s), best("usd", min, soft))]]
        w = max(sum(len(x) for x, _ in lines[0]) * 9.6, 80) / 2
        # Put the label where it covers no other label or bubble: beside, above, below, then further away.
        spots = [(r + 12 + w, 0), (-r - 12 - w, 0), (0, r + 42), (0, -r - 42), (w, r + 42), (-w, r + 42), (w, -r - 42), (-w, -r - 42), (0, r + 66), (0, -r - 66), (0, -r - 106), (0, r + 106), (w + r, -r - 66), (-w - r, -r - 66), (w + r, r + 66), (-w - r, r + 66)]
        boxes = [(px + dx - w, py + dy - 36, px + dx + w, py + dy + 36) for dx, dy in spots]
        clear = [L <= b[0] and b[2] <= R and B <= b[1] and b[3] <= T and all(b[2] <= o[0] or o[2] <= b[0] or b[3] <= o[1] or o[3] <= b[1] for o in taken) for b in boxes]
        i = clear.index(True) if True in clear else 0
        dx, dy = spots[i]; taken.append(boxes[i])
        rows = [HPacker(children=[TextArea(x, textprops=dict(size=z, weight=b, color=c)) for x, (z, b, c) in line], pad=0, sep=0, align="baseline") for line in lines]
        wins += [a._text for row in rows for a in row.get_children() if a._text.get_color() == t["win"]]
        ax.add_artist(AnnotationBbox(VPacker(children=rows, pad=0, sep=4, align="center"), (x, s["pct"]), xybox=(dx, dy), boxcoords="offset points", frameon=False, pad=0, zorder=5))
    # Key for bubble size, on its own strip so it never meets the data.
    key = fig.add_axes([.735, .775, .23, .12]); key.set(xlim=(0, 16 * 72 * .23), ylim=(0, 9 * 72 * .12)); key.axis("off")
    key.text(0, 39, "Bubble size = AI cost\nfor all 50 questions", size=12, color=t["soft"], va="center", linespacing=1.4)
    kx = 150
    for v in [v for v in (.3, 3, 30, 300) if v <= top][-2:]:
        r = radius(v)
        kx += r; key.scatter(kx, 46, s=(2 * r) ** 2, facecolor="none", edgecolor=t["soft"], lw=1.3); kx += r + 6
        key.text(kx, 46, f"${v:.2f}" if v < 1 else f"${v:.0f}", size=12, color=t["soft"], va="center"); kx += 38
    fig.text(.045, .045, "Higher and further left is better. Times are medians. Search is the time to find memories for one question. *Timed on another computer. “About” means estimated.", size=11, color=t["soft"])
    fig.text(.965, .045, "github.com/aetna000/recall-relay", size=11, color=t["soft"], ha="right")
    underline(fig, wins, t["win"])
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
