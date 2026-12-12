"""Draw eight figures from metrics.json with Python and librsvg."""

import json
import subprocess
import sys
import math
from html import escape
from pathlib import Path
from statistics import median

D = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
out.mkdir(exist_ok=True)
ink, muted, rule = "#112d46", "#415c73", "#cddbe4"
teal, sea = "#007366", "#d8f4ec"
red, rose = "#b14222", "#ffebe2"
blue, sky = "#2259a0", "#e2edff"
gray = "#eef3f6"


def box(x, y, w, h, fill, r=0):
    items.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
    )


def line(x, y, x2, y2, c=rule, w=1, dash=""):
    items.append(
        f'<path d="M{x} {y}L{x2} {y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>'
    )


def t(x, y, s, size=18, c=ink, b=False, align="start", mono=False, spacing=0):
    font = "Menlo, monospace" if mono else "Helvetica Neue, Arial, sans-serif"
    items.append(
        f'<text x="{x}" y="{y}" fill="{c}" font-family="{font}" font-size="{size}" font-weight="{700 if b else 400}" letter-spacing="{spacing}" text-anchor="{align}">{escape(str(s))}</text>'
    )


def begin(n, tag, title, h):
    global items
    items = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}">'
    ]
    box(0, 0, 1000, h, "#fbfcfe")
    box(0, 0, 7, h, teal)
    t(36, 35, f"FIG. 0{n}   /   " + tag, 15, teal, True, spacing=1.6)
    t(963, 35, "ENTITY MATCHING MODEL", 14, muted, True, "end", spacing=1.5)
    t(36, 78, title, 31, ink, True)


def save(name):
    svg = "".join(items) + "</svg>"
    subprocess.run(
        ["rsvg-convert", "-z", "2", "-o", str(out / (name + ".png"))],
        input=svg.encode(),
        check=True,
    )
    if "--preview" in sys.argv:
        subprocess.run(
            ["rsvg-convert", "-z", "0.78", "-o", str(out / (name + "-small.png"))],
            input=svg.encode(),
            check=True,
        )


def dot(x, y, r, c):
    items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')


def ratios(pairs):
    assert len(pairs) == 10
    return [a / b for a, b in pairs]


for n in ["53", "54"]:
    polars = n == "53"
    clock = "Wall" if polars else "CPU"
    data = D[n]
    begin(
        1,
        "POLARS   /   CANDIDATE GENERATION"
        if polars
        else "PANDAS   /   SUPERVISED MATCHING",
        "Both batches save about 1.3 seconds."
        if polars
        else "The full model uses about a third of the CPU time.",
        380,
    )
    t(
        36,
        115,
        clock
        + " time per transform   /   median of 10 runs per version   /   fit excluded",
        18,
        muted,
    )
    for i, rec in enumerate(data["pipeline"]):
        y = 168 + i * 99
        a, b = map(median, zip(*rec["ms"]))
        t(36, y + 7, rec["label"], 22, ink, True)
        t(36, y + 35, f"{rec['queries']:,} queries", 17, muted)
        for j, (v, c, label) in enumerate([(a, blue, "Base"), (b, teal, "Patch")]):
            h = y + j * 32
            t(270, h + 5, label, 17, c, True, "end")
            w = v * 420 / (1800 if polars else 820)
            box(286, h - 13, w, 22, c, 3)
            t(300 + w, h + 5, f"{v:,.0f} ms", 18, c, True, mono=True)
        t(957, y + 13, f"{median(ratios(rec['ms'])):.2f}×", 30, teal, True, "end")
        t(957, y + 39, "paired speedup", 16, muted, False, "end")
    line(36, 329, 959, 329)
    total = sum(r["rows"] for r in data["pipeline"])
    t(
        36,
        360,
        f"{total:,} rows matched exactly. Speedups use paired ratios and can differ from ratios of the displayed medians.",
        17,
        muted,
    )
    save("pipeline" + n)

    cases = data["scaling"]
    ticks = [4, 8, 16, 32, 64, 128, 256] if polars else [0.5, 1, 2, 4, 8, 16, 32]

    def pos(v):
        return 210 + math.log2(v / ticks[0]) * 78

    bottom = 188 + 44 * len(cases)
    begin(
        3,
        "POLARS   /   INDEXER ONLY" if polars else "PANDAS   /   SEVEN FEATURES",
        "The indexer gains more as the two inputs grow."
        if polars
        else "Larger batches benefit more from grouped operations.",
        bottom + 59,
    )
    t(
        36,
        114,
        ("Wall-clock" if polars else "CPU")
        + " speedup   /   "
        + (
            "interleaved unique names, window of three"
            if polars
            else "ten candidates per query, one score column"
        )
        + "   /   log scale",
        18,
        muted,
    )
    t(36, 154, "Rows per side" if polars else "Queries", 17, muted, True)
    t(849, 154, "Original", 17, muted, True, "end")
    t(961,154,"Repeat",17,muted,True,"end")
    for tick in ticks:
        x = pos(tick)
        line(x, 166, x, bottom - 12, ink if tick == 1 else rule, 1.3)
        t(x, 154, f"{tick}×", 16, muted, True, "middle")
    for i, rec in enumerate(cases):
        y = 189 + i * 44
        t(36, y + 6, f"{rec['n']:,}", 19, ink, True, mono=True)
        rr = ratios(rec["ms"])
        line(pos(min(rr)), y, pos(max(rr)), y, teal, 2)
        for j, v in enumerate(sorted(rr)):
            dot(pos(v), y + ((j % 3) - 1) * 5, 3.3, blue if v >= 1 else red)
        x = pos(median(rr))
        dot(x, y, 8, "white")
        dot(x, y, 6, teal)
        t(849,y+6,f"{median(rr):.2f}×",18,teal,True,"end",True)
        t(961,y+6,f"{median(ratios(rec['repeat_ms'])):.2f}×",18,ink,True,"end",True)
    line(36, bottom, 957, bottom)
    t(
        36,
        bottom + 34,
        "Dots show the original pairs and their median. Each column gives the median of ten pairs in a separate run.",
        17,
        muted,
    )
    save("scaling" + n)

begin(2, "POLARS   /   WINDOW OF THREE", "Query-only names still occupy a rank.", 395)
for i, s in enumerate(
    ["Union rank", "Sorted key", "Reference rows", "Query b", "Query c"]
):
    y = 130 + i * 46
    t(36, y + 5, s, 18, ink, True)
    for j in range(4):
        x = 223 + j * 104
        val = [
            [0, 1, 2, 3],
            ["a", "b", "c", "d"],
            [1, 0, 0, 2],
            ["a", "b", "c", ""],
            ["", "b", "c", "d"],
        ][i][j]
        bg, c = (gray, muted)
        if i == 1 and j in [1, 2]:
            bg, c = sky, blue
        if i == 2 and val:
            bg, c = sea, teal
        if i >= 3 and val:
            bg, c = (teal, "white") if (i, j) in [(3, 0), (4, 3)] else (sky, blue)
        box(x, y - 22, 97, 37, bg, 4)
        t(x + 48, y + 4, val, 20, c, True, "middle", True)
    t(
        665,
        y + 5,
        [
            "Sorted union",
            "b and c are query keys",
            "Offsets   [0, 1, 1, 1, 3]",
            "gt_uid 1     ·     distance −1",
            "gt_uid 0, 2     ·     distance +1",
        ][i],
        17,
        teal if i >= 3 else muted,
        i >= 3,
    )
line(36, 348, 958, 348)
t(
    36,
    377,
    "Reference order [d, a, d] gives two rows for d. The stable sort keeps row 0 before row 2.",
    18,
    muted,
)
save("window53")

begin(
    2,
    "PANDAS   /   SCORE PRECISION",
    "Two scores can tie for ranking and still have a gap.",
    339,
)
for x, name in [
    (36, "Candidate"),
    (255, "Raw score"),
    (501, "Rounded to 5 places"),
    (819, "Rank"),
]:
    t(x, 128, name, 18, muted, True)
for i, s in enumerate(["0.499996", "0.500004"]):
    y = 168 + 51 * i
    t(36, y + 6, ["First row", "Second row"][i], 20, ink, True)
    for x, w, v, c, bg in [
        (238, 173, s, blue, sky),
        (496, 190, "0.50000", teal, sea),
        (804, 73, i + 1, ink, gray),
    ]:
        box(x, y - 22, w, 41, bg, 4)
        t(x + w / 2, y + 6, v, 21, c, True, "middle", True)
    for x in [454, 745]:
        t(x, y + 5, "→", 24, muted, False, "middle")
line(36, 256, 958, 256)
t(36, 293, "Raw top-two gap ≈ 0.000008", 21, blue, True)
t(495, 293, "Rounded difference = 0", 21, teal, True)
t(
    36,
    323,
    "The rank calculation preserves input order on ties. The top-two distance uses the original scores.",
    17,
    muted,
)
save("precision54")

begin(
    4,
    "POLARS   /   OUTPUT SIZE",
    "With 200 rows per side, output depends on duplicates.",
    357,
)
for i, rec in enumerate(D["53"]["density"]):
    x = 39 + i * 480
    box(x, 117, 166, 166, gray)
    for q in range(200):
        if i == 0:
            box(x + q * 0.83, 117 + q * 0.83, 0.83 * (2 if q < 199 else 1), 0.83, teal)
    if i:
        box(x, 117, 166, 166, blue)
    t(x + 189, 145, ["Unique keys", "One key per side"][i], 19, ink, True)
    t(x + 189, 193, f"{rec['rows']:,}", 33, [teal, blue][i], True)
    t(x + 189, 219, "pairs returned", 17, muted)
    t(
        x + 189,
        260,
        f"{median(b for a, b in rec['ms']):.3f} ms",
        19,
        ink,
        True,
        mono=True,
    )
line(36, 303, 961, 303)
t(
    36,
    334,
    "Shaded cells are qualifying pairs in sorted order. Times show median wall time for the revised indexer.",
    17,
    muted,
)
save("density53")

begin(
    4,
    "PANDAS   /   FITTED FEATURE EXTRACTOR",
    "Batch size changes the benefit of grouping.",
    407,
)
for x, s in [
    (36, "Input"),
    (253, "Queries"),
    (426, "Base CPU"),
    (608, "Patch CPU"),
    (834, "Speedup"),
]:
    t(x, 128, s, 17, muted, True)
for i, r in enumerate(D["54"]["features"]):
    y = 166 + i * 53
    if i % 2 == 0:
        line(36, y - 21, 957, y - 21)
    a, b = map(median, zip(*r["ms"]))
    t(36, y + 8, r["label"], 19, ink, True)
    t(319, y + 8, r["queries"], 19, ink, False, "end", True)
    for x, v, c in [(535, a, blue), (716, b, teal)]:
        t(x, y + 8, f"{v:.1f} ms", 19, c, True, "end", True)
    speed = median(ratios(r["ms"]))
    box(761, y - 13, 175 * speed / 6.1, 28, sea, 3)
    t(940, y + 8, f"{speed:.2f}×", 19, teal, True, "end", True)
line(36, 363, 958, 363)
t(
    36,
    390,
    "Precomputed candidates, three score columns. Each time is a median. Speedups use ten paired CPU ratios.",
    17,
    muted,
)
save("batch54")
