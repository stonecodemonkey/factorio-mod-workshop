"""Draws docs/workflow.svg, the railroad diagram of the kit's workflow. Standard library only.

    python tools/build_diagram.py

Each row is a list of steps. A step is (who, text): "you", "ai" or "tool", with "!" added where the
tool refuses to go on. A single letter is a switch. Loops run back from one switch to another.
"""
import html
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "workflow.svg"
FILL = {"you": ("#ffe3b0", "#b36b00"), "ai": ("#dbe8fb", "#3b6cb3"), "tool": ("#d6f0dc", "#2f7d46")}
W, LEFT, TRACK, H, FONT = 1000, 150, "#59636e", 34, 14.5
ROWS = [
    ("1", "Set up", [("ai", "Explains the plan"), ("you", "Say yes"), ("ai", "Makes the workspace"), ("tool", "Test it"), ("you", "Open the folder")], []),
    ("2", "Idea", ["A", ("ai", "Asks a question"), ("you", "Answer"), "B", ("ai", "Sums up"), "C", ("you!", "Say yes, pick a name")],
     [("A", "B", "until nothing is open"), ("A", "C", "not what I meant")]),
    ("3", "Plan", ["A", ("ai", "Writes the plan"), ("you!", "Say yes"), ("ai", "Tries its guesses in the game"), "B"], [("A", "B", "an answer changes the plan")]),
    ("4", "Build", ["A", ("ai", "Writes a test"), ("ai", "Writes the code"), ("tool", "Check and test"), "B", ("you", "Look in the game"), "C", "D"],
     [("A", "B", "it fails"), ("A", "C", "not right yet"), ("A", "D", "next piece")]),
    ("5", "Review", ["A", ("ai", "Reads it with fresh eyes"), "B", ("ai", "Sets version and license"), ("you", "Say yes")], [("A", "B", "fix and test again")]),
    ("6", "Release", ["A", ("tool", "Check and test"), ("tool!", "Build the zip"), ("tool!", "Install it"), ("you", "Play on a copy"), "B", ("you", "Upload it")],
     [("A", "B", "something felt wrong: fix it and review again")]),
    ("7", "Support", ["A", ("you", "Paste a report"), ("ai", "Shows the bug in a test"), ("ai", "Fixes it"), ("tool", "Check and test"), "B"], [("A", "B", "next report")]),
]


def text(x, y, s, size=FONT, fill="#1f2328", anchor="middle", weight="400"):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{html.escape(s)}</text>'


def width(s, size=FONT):
    return len(s) * size * 0.53


def step(x, y, who, label):
    fill, edge = FILL[who.strip("!")]
    w = width(label) + 26
    round_ = H / 2 if who.startswith("you") else 4
    line = 3.5 if who.endswith("!") else 1.3
    return w, f'<rect x="{x:.1f}" y="{y - H / 2}" width="{w:.1f}" height="{H}" rx="{round_}" fill="{fill}" stroke="{edge}" stroke-width="{line}"/>' + text(x + w / 2, y + 5, label)


def draw():
    out, y = [], 112
    out.append(text(24, 38, "From an idea to a released mod", 22, anchor="start", weight="600"))
    x = 24
    for who, label in (("you", "You"), ("ai", "Your assistant"), ("tool", "The tool, in the real game"), ("tool!", "Thick edge: the tool can refuse")):
        w, s = step(x, 72, who, label)
        out.append(s)
        x += w + 14
    y = 150
    for number, name, parts, loops in ROWS:
        steps = [p for p in parts if not isinstance(p, str)]
        room = W - 40 - LEFT - sum(width(p[1]) + 26 for p in steps)
        gap = min(34, room / (len(parts) + 1))
        x, at, boxes = LEFT, {}, []
        for p in parts:
            x += gap
            if isinstance(p, str):
                at[p] = x
            else:
                w, s = step(x, y, *p)
                boxes.append(s)
                x += w
        end = x + gap
        out.append(f'<circle cx="38" cy="{y}" r="14" fill="{TRACK}"/>' + text(38, y + 5, number, 14, "#ffffff", weight="600") + text(60, y + 6, name, 17, anchor="start", weight="600"))
        out.append(f'<path d="M{LEFT} {y}H{end:.1f}" class="t"/><path d="M{LEFT} {y - 8}v16M{end:.1f} {y - 8}v16" class="t"/>')
        for n, (a, b, label) in enumerate(loops):
            xa, xb, low, r = at[a], at[b], y + 38 + 25 * n, 10
            out.append(f'<path d="M{xb:.1f} {y}V{low - r}q0 {r} {-r} {r}H{xa + r:.1f}q{-r} 0 {-r} {-r}V{y}" class="t"/>')
            mid, w = (xa + xb) / 2, width(label, 13) + 16
            out.append(f'<rect x="{mid - w / 2:.1f}" y="{low - 9}" width="{w:.1f}" height="18" fill="#ffffff"/>' + text(mid, low + 4, label, 13, TRACK))
            out.append(f'<path d="M{mid - w / 2 - 12:.1f} {low}l9 -5v10z" fill="{TRACK}"/>')
        out += [f'<circle cx="{v:.1f}" cy="{y}" r="3.5" fill="{TRACK}"/>' for v in at.values()] + boxes
        y += 62 + 25 * len(loops)
    tall = y - 22
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {tall}" width="{W}" height="{tall}" role="img" font-family="Segoe UI, Helvetica, Arial, sans-serif">\n'
            '<title>The workflow, from setting up to supporting a released mod</title>\n'
            f'<style>.t{{fill:none;stroke:{TRACK};stroke-width:2}}</style>\n<rect width="{W}" height="{tall}" rx="10" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n")


if __name__ == "__main__":
    OUT.write_text(draw(), encoding="utf-8", newline="\n")
    print("Wrote", OUT.name)
