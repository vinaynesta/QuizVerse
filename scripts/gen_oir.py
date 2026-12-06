#!/usr/bin/env python3
"""Generate the SSB OIR (Officer Intelligence Rating) question banks: a verbal and a non-verbal booklet.

Usage: python3 -I scripts/gen_oir.py <output-dir>
Writes <output-dir>/oir_verbal_<level>.json and oir_nonverbal_<level>.json, PER_LEVEL questions each.

Every answer is computed or checked by brute force, as in gen_banks.py (whose reasoning generators the verbal booklet
reuses for series, coding, directions, ranking, syllogisms and alphabet questions). Each generator also checks that
only one option fits, and rejects the question otherwise.

Non-verbal questions are drawn on grids. A figure is a string "fig:<rows>x<cols>:<cells>", one character per cell,
row by row:  . empty  # filled square  o circle  x cross  ^ > v < triangle pointing that way  / \\ diagonal line
? unknown part. Options are such strings; a question's own figures sit in its text as [[fig:...]] tokens, and [[?]]
is the figure to find. The quiz pages draw them (static/js/figures.js); anything else shows the plain text. Keeping
figures inside the question text and options means the answer keys, practice pools, contests and question ids need
no new field.
"""
import datetime
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_banks as gb  # noqa: E402

LEVELS = ["easy", "medium", "hard"]
PER_LEVEL = 550  # 10 quizzes of 50 per level, plus spare for practice
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def placed(topic, question, correct, wrong, expl, r):
    """Options with the answer at a random place; None unless all four are distinct."""
    options = [str(w) for w in wrong[:3]]
    if len(options) < 3:
        return None
    idx = r.randrange(4)
    options.insert(idx, str(correct))
    if len(set(options)) != 4:
        return None
    return {"topic": topic, "question": question, "options": options, "answer": idx, "explanation": expl}


# ===================================================================== verbal
def shift(ch, k):
    return LETTERS[(LETTERS.index(ch) + k) % 26]


def v_letter_analogy(r, level):
    n = 3 if level == "easy" else 4
    k = r.randint(1, 5)
    rule = "shift" if level == "easy" else r.choice(["shift", "reverse"] if level == "medium" else ["reverse", "alt"])

    def apply(w, kk):
        if rule == "shift":
            return "".join(shift(c, kk) for c in w)
        if rule == "reverse":
            return "".join(shift(c, kk) for c in reversed(w))
        return "".join(shift(c, kk if i % 2 == 0 else -kk) for i, c in enumerate(w))

    a, c = ("".join(r.sample(LETTERS, n)) for _ in range(2))
    ans = apply(c, k)
    wrong = [apply(c, k + 1), apply(c, k - 1), ans[::-1], "".join(shift(ch, k) for ch in c[::-1])
             if rule != "reverse" else "".join(shift(ch, k) for ch in c)]
    wrong = [w for w in dict.fromkeys(wrong) if w != ans]
    how = {"shift": f"each letter moves {k} places forward",
           "reverse": f"the letters are written in reverse order and each moves {k} places forward",
           "alt": f"the 1st, 3rd ... letters move {k} places forward and the 2nd, 4th ... move {k} places back"}[rule]
    return placed("letter-analogy", f"{a} : {apply(a, k)} :: {c} : ?", ans, wrong,
                  f"In {a} → {apply(a, k)}, {how}. Doing the same to {c} gives {ans}.", r)


NUM_RULES = [
    ("n²", lambda n: n * n), ("n³", lambda n: n ** 3), ("n² + 1", lambda n: n * n + 1),
    ("n² − 1", lambda n: n * n - 1), ("n × (n + 1)", lambda n: n * (n + 1)), ("(n + 1)²", lambda n: (n + 1) ** 2),
    ("n³ + 1", lambda n: n ** 3 + 1), ("n² + n + 1", lambda n: n * n + n + 1), ("2n + 3", lambda n: 2 * n + 3),
    ("3n − 1", lambda n: 3 * n - 1),
]


def v_number_analogy(r, level):
    rules = NUM_RULES[:6] if level == "easy" else NUM_RULES if level == "medium" else NUM_RULES[1:]
    name, f = r.choice(rules)
    a, c = r.sample(range(2, 10 if level == "easy" else 16), 2)
    # The first pair must point to one rule only.
    if sum(1 for _, g in NUM_RULES if g(a) == f(a)) != 1:
        return None
    ans = f(c)
    wrong = [g(c) for _, g in NUM_RULES if g(c) != ans]
    r.shuffle(wrong)
    return placed("number-analogy", f"{a} : {f(a)} :: {c} : ?", ans, wrong,
                  f"The rule is {name}: for n = {a} it gives {f(a)}, and for n = {c} it gives {ans}.", r)


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


PROPS = [("a perfect square", lambda n: int(n ** 0.5) ** 2 == n), ("a perfect cube", lambda n: round(n ** (1 / 3)) ** 3 == n),
         ("a prime number", is_prime)] + [(f"a multiple of {k}", (lambda k: lambda n: n % k == 0)(k)) for k in range(3, 14)]


def v_odd_number(r, level):
    props = PROPS[:3] + PROPS[3:7] if level == "easy" else PROPS
    name, p = r.choice(props)
    lo, hi = (2, 100) if level == "easy" else (10, 400) if level == "medium" else (50, 1000)
    good = [n for n in range(lo, hi) if p(n)]
    bad = [n for n in range(lo, hi) if not p(n)]
    if len(good) < 3:
        return None
    nums = r.sample(good, 3)
    odd = r.choice(bad)
    if level != "easy":  # a near miss is harder to spot
        near = [n for n in bad if min(abs(n - g) for g in nums) <= 3]
        odd = r.choice(near) if near else odd
    four = nums + [odd]
    for other, q in PROPS:  # no other property may single out a different number
        hits = [n for n in four if q(n)]
        if len(hits) == 3 and odd in hits:
            return None
    return placed("odd-one-out", "Find the odd one out.", odd, nums,
                  f"{', '.join(map(str, sorted(nums)))} are each {name}; {odd} is not.", r)


def v_odd_letters(r, level):
    size = 3 if level != "hard" else 4
    step = r.randint(1, 4)

    def group(start, d):
        return "".join(LETTERS[start + i * d] for i in range(size))

    starts = r.sample(range(0, 26 - (size - 1) * 6), 4)
    d_odd = r.choice([d for d in range(1, 6) if d != step])
    groups = [group(s, step) for s in starts[:3]]
    odd = group(starts[3], d_odd)
    if level == "hard":  # odd group keeps the step but breaks it once
        s = starts[3]
        odd = "".join(LETTERS[s + i * step + (1 if i == size - 1 else 0)] for i in range(size))
    if odd in groups:
        return None
    return placed("odd-one-out", "Find the odd one out.", odd, groups,
                  f"In {', '.join(groups)} each letter is {step} place{'s' if step > 1 else ''} after the one before; "
                  f"{odd} does not follow that pattern.", r)


def v_letter_series(r, level):
    if level == "easy":
        d = r.randint(1, 5)
        s = r.randint(0, 25 - 5 * d)
        terms = [LETTERS[s + i * d] for i in range(6)]
        if r.random() < 0.5:  # backwards from the far end
            terms = [LETTERS[25 - LETTERS.index(t)] for t in terms]
            d = -d
        how = f"each letter is {abs(d)} place{'s' if abs(d) > 1 else ''} {'after' if d > 0 else 'before'} the previous one"
    elif level == "medium":
        d1, d2 = r.sample(range(1, 6), 2)
        s, terms, pos = r.randint(0, 5), [], None
        pos = s
        for i in range(6):
            terms.append(LETTERS[pos % 26])
            pos += d1 if i % 2 == 0 else d2
        how = f"the gaps alternate +{d1}, +{d2}"
    else:
        d1, d2 = r.randint(1, 3), r.randint(1, 3)
        a, b = r.randint(0, 6), r.randint(19, 25)
        terms = [LETTERS[(a + i * d1) % 26] + LETTERS[(b - i * d2) % 26] for i in range(6)]
        how = f"the first letter moves +{d1} and the second moves −{d2} each time"
    shown, ans = terms[:5], terms[5]
    if len(ans) == 1:
        wrong = [shift(ans, k) for k in (-1, 1, 2)]
    else:
        wrong = [shift(ans[0], 1) + ans[1], ans[0] + shift(ans[1], 1), shift(ans[0], -1) + shift(ans[1], -1)]
    return placed("letter-series", f"What comes next? {', '.join(shown)}, ?", ans, wrong, f"Here {how}, so {ans}.", r)


def v_letter_position(r, level):
    a = r.randint(3, 20) if level == "easy" else r.randint(3, 24)
    k = r.randint(2, 6) if level != "hard" else r.randint(5, 12)
    side = r.choice(["left", "right"])
    move = "right" if level == "easy" else r.choice(["right", "left"])
    start = a - 1 if side == "left" else 26 - a
    pos = start + (k if move == "right" else -k)
    if not 0 <= pos < 26:
        return None
    ans = LETTERS[pos]
    return placed("letter-position", f"Which letter is {k}{suffix(k)} to the {move} of the {a}{suffix(a)} letter from "
                  f"the {side} in the English alphabet?", ans, [LETTERS[(pos + d) % 26] for d in (1, -1, 2)],
                  f"The {a}{suffix(a)} letter from the {side} is {LETTERS[start]}; {k} places to the {move} is {ans}.", r)


def suffix(n):
    return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def v_clock(r, level):
    h = r.randint(1, 12)
    m = r.randrange(0, 60, 5 if level == "easy" else 1 if level == "hard" else 5)
    raw = abs(30 * h % 360 - Fraction(11, 2) * m)
    ang = min(raw, 360 - raw)
    f = lambda x: f"{deg(x)}°"
    wrong = sorted({f(a) for a in (ang + 5, abs(ang - 5), ang + 10, abs(30 * h - 6 * m) % 360, 360 - ang)} - {f(ang)})
    r.shuffle(wrong)
    return placed("clock", f"What is the smaller angle between the hour and minute hands of a clock at {h}:{m:02d}?",
                  f(ang), wrong, gb.steps(f"Hour hand: 30 × {h % 12} + 0.5 × {m} = {deg(30 * (h % 12) + Fraction(m, 2))}°.",
                                          f"Minute hand: 6 × {m} = {6 * m}°.",
                                          f"Difference {deg(raw)}°; the smaller angle is {deg(ang)}°."), r)


def deg(x):
    return str(int(x)) if Fraction(x).denominator == 1 else f"{float(x):g}"


def v_calendar(r, level):
    year = r.randint(2001, 2030)
    d1 = datetime.date(year, 1, 1) + datetime.timedelta(days=r.randint(0, 364))
    span = 25 if level == "easy" else 300 if level == "medium" else 1500
    d2 = d1 + datetime.timedelta(days=r.randint(5, span))
    fmt_d = lambda d: f"{d.day} {d.strftime('%B')} {d.year}"
    ans = WEEKDAYS[d2.weekday()]
    gap = (d2 - d1).days
    wrong = [WEEKDAYS[(d2.weekday() + k) % 7] for k in (1, -1, 2)]
    return placed("calendar", f"If {fmt_d(d1)} was a {WEEKDAYS[d1.weekday()]}, what day of the week was {fmt_d(d2)}?",
                  ans, wrong, f"{fmt_d(d2)} is {gap} days later; {gap} = 7 × {gap // 7} + {gap % 7}, so it falls "
                              f"{gap % 7} day{'s' if gap % 7 != 1 else ''} after {WEEKDAYS[d1.weekday()]}: {ans}.", r)


WORDS = ("army navy force order honour duty valour medal badge rifle cadet camp march parade salute signal radar "
         "convoy patrol sentry bunker trench helmet uniform officer captain colonel general major battle combat "
         "defence shield sword arrow target mission rescue relief flood storm desert jungle mountain valley river "
         "bridge tunnel engine pilot rocket planet galaxy comet orbit lunar solar energy power motor metal steel "
         "silver golden marble pebble stone castle palace temple garden forest meadow harbour island ocean coast "
         "anchor sailor captive capital capsule caption cardinal career careful cargo carpet carry cartoon "
         "student study stamp stand standard star start state station statue steady steam stern stick still "
         "plane plank plant plaster plate platform play pleasant pledge plenty plough pluck plunge").split()


def v_dictionary(r, level):
    if level == "easy":
        pool = WORDS[:110]
        words = r.sample(pool, 5)
    else:
        prefix = r.choice(["ca", "st", "pl"] if level == "medium" else ["cap", "car", "sta", "ste", "pla", "ple"])
        pool = [w for w in WORDS if w.startswith(prefix)]
        if len(pool) < 5:
            return None
        words = r.sample(pool, 5)
    order = sorted(words)
    k = r.randint(1, 5)
    ans = order[k - 1]
    wrong = [w for w in words if w != ans]
    r.shuffle(wrong)
    return placed("dictionary-order", f"Arrange these words in dictionary order: {', '.join(words)}. "
                  f"Which word comes {['first', 'second', 'third', 'fourth', 'fifth'][k - 1]}?", ans, wrong,
                  f"Dictionary order: {', '.join(order)}.", r)


OPS = {"+": lambda a, b: a + b, "−": lambda a, b: a - b, "×": lambda a, b: a * b, "÷": lambda a, b: a / b}


def bodmas(nums, ops):
    vals, sym = [Fraction(nums[0])], []
    for o, n in zip(ops, nums[1:]):
        if o in "×÷":
            if o == "÷" and n == 0:
                return None
            vals[-1] = OPS[o](vals[-1], Fraction(n))
        else:
            vals.append(Fraction(n))
            sym.append(o)
    out = vals[0]
    for o, v in zip(sym, vals[1:]):
        out = OPS[o](out, v)
    return out


def v_math_ops(r, level):
    signs = list(OPS)
    perm = signs[:]
    while any(a == b for a, b in zip(perm, signs)):  # every sign changes meaning
        r.shuffle(perm)
    meaning = dict(zip(signs, perm))
    n_ops = 2 if level == "easy" else 3 if level == "medium" else 4
    nums = [r.randint(2, 20) for _ in range(n_ops + 1)]
    shown = [r.choice(signs) for _ in range(n_ops)]
    real = [meaning[s] for s in shown]
    val = bodmas(nums, real)
    if val is None or val.denominator != 1 or val < 0 or val > 999:
        return None
    expr = " ".join(str(x) for pair in zip(nums, shown + [""]) for x in pair if x != "")
    real_expr = " ".join(str(x) for pair in zip(nums, real + [""]) for x in pair if x != "")
    key = ", ".join(f"'{s}' means '{meaning[s]}'" for s in signs)
    wrong = gb.numeric_options(val, r)
    if wrong is None:
        return None
    return placed("math-operations", f"If {key}, what is the value of {expr}?", gb.fmt(val), [gb.fmt(w) for w in wrong],
                  f"Replacing the signs: {real_expr} = {gb.fmt(val)} (division and multiplication first).", r)


def reused(topic, gen):
    """A gen_banks reasoning generator, as an OIR generator."""
    def g(r, level, slot=[0]):
        slot[0] += 1
        q = gen(r, slot[0])
        if q:
            q = {k: q[k] for k in ("topic", "question", "options", "answer", "explanation") if k in q}
            q["topic"] = topic
        return q
    return g


def reasoning_gen(level, topic):
    for t, _, gen in gb.REASONING[level]:
        if t == topic:
            return gen
    for t, _, gen in gb.REASONING["easy"]:  # ranking and alphabet exist only at easy
        if t == topic:
            return gen
    raise KeyError(topic)


def verbal_plan(level):
    rg = lambda t: reused(t, reasoning_gen(level, t))
    return [
        ("letter-analogy", 45, v_letter_analogy), ("number-analogy", 45, v_number_analogy),
        ("odd-number", 45, v_odd_number), ("odd-letters", 40, v_odd_letters),
        ("letter-series", 45, v_letter_series), ("number-series", 45, rg("number-series")),
        ("coding-decoding", 45, rg("coding-decoding")), ("direction-sense", 35, rg("direction-sense")),
        ("ranking", 30, rg("ranking")), ("syllogism", 20, rg("syllogism")), ("alphabet", 30, rg("alphabet")),
        ("letter-position", 20, v_letter_position), ("clock", 30, v_clock), ("calendar", 20, v_calendar),
        ("dictionary-order", 25, v_dictionary), ("math-operations", 30, v_math_ops),
    ]


# ================================================================= non-verbal
ROT = {"^": ">", ">": "v", "v": "<", "<": "^", "/": "\\", "\\": "/"}
MIR = {">": "<", "<": ">", "/": "\\", "\\": "/"}
FLP = {"^": "v", "v": "^", "/": "\\", "\\": "/"}


def rot(g):  # 90° clockwise
    n = len(g)
    return tuple(tuple(ROT.get(g[n - 1 - c][i], g[n - 1 - c][i]) for c in range(n)) for i in range(len(g[0])))


def mir(g):  # mirror on the right: left and right swap
    return tuple(tuple(MIR.get(x, x) for x in row[::-1]) for row in g)


def flp(g):  # water image: top and bottom swap
    return tuple(tuple(FLP.get(x, x) for x in row) for row in g[::-1])


def rot_k(g, k):
    for _ in range(k % 4):
        g = rot(g)
    return g


def dihedral(g):
    """The 8 images of a square figure: rotations 0-3, then the mirror image of each."""
    rs = [rot_k(g, k) for k in range(4)]
    return rs + [mir(x) for x in rs]


def enc(g):
    return f"fig:{len(g)}x{len(g[0])}:" + "".join("".join(row) for row in g)


def tok(g):
    return f"[[{enc(g)}]]"


SYMBOLS = {"easy": "#", "medium": "#ox", "hard": "#o^>/"}


def rand_grid(r, n, level, fill=None, m=None):
    m = m or n
    syms = SYMBOLS[level]
    k = fill or r.randint(max(2, n * m // 4), max(3, n * m // 2))
    cells = ["."] * (n * m)
    for i in r.sample(range(n * m), k):
        cells[i] = r.choice(syms)
    return tuple(tuple(cells[i * m:(i + 1) * m]) for i in range(n))


def asym_grid(r, level, n=None):
    """A square figure whose 8 rotations and mirror images all differ, so each transform gives a different option."""
    n = n or (3 if level == "easy" else r.choice([3, 4]) if level == "medium" else 4)
    for _ in range(200):
        g = rand_grid(r, n, level)
        if len({enc(x) for x in dihedral(g)}) == 8:
            return g
    return None


def fig_q(topic, question, ans, wrong, expl, r):
    wrong = [w for w in dict.fromkeys(enc(x) for x in wrong) if w != enc(ans)]
    if len(wrong) < 3:
        return None
    r.shuffle(wrong)
    return placed(topic, question, enc(ans), wrong, expl, r)


TURNS = {1: "90° clockwise", 2: "180°", 3: "90° anticlockwise"}


def nv_rotation_series(r, level):
    g = asym_grid(r, level)
    if not g:
        return None
    k = r.choice([1, 3])
    frames = [rot_k(g, k * i) for i in range(4)]
    d = dihedral(g)
    wrong = [frames[2], mir(frames[3]), flp(frames[3]), frames[1]] + d
    return fig_q("figure-series", f"Which figure comes next? {' '.join(tok(f) for f in frames[:3])} [[?]]",
                 frames[3], wrong, f"Each figure is the previous one turned {TURNS[k]}.", r)


def border(n):
    return [(0, c) for c in range(n)] + [(rr, n - 1) for rr in range(1, n)] + \
           [(n - 1, c) for c in range(n - 2, -1, -1)] + [(rr, 0) for rr in range(n - 2, 0, -1)]


def nv_moving_series(r, level):
    n = 4 if level == "medium" else 3
    path = border(n)
    L = len(path)
    movers = [("o", r.randrange(L), 1 if level == "easy" else r.choice([1, 2]))]
    if level != "easy":
        movers.append(("#", r.randrange(L), -r.choice([1, 2])))
    arrow = level == "hard"  # a triangle in the middle cell (3x3) turns 90° clockwise each step

    def frame(i, steps, turn=1, offs=None):
        cells = [["."] * n for _ in range(n)]
        for j, ((sym, start, _), d) in enumerate(zip(movers, steps)):
            rr, cc = path[(start + i * d + (offs[j] if offs else 0)) % L]
            if cells[rr][cc] != ".":
                return None
            cells[rr][cc] = sym
        if arrow:
            cells[1][1] = "^>v<"[(i * turn) % 4]
        return tuple(tuple(row) for row in cells)

    steps = [d for _, _, d in movers]
    frames = [frame(i, steps) for i in range(5)]
    if any(f is None for f in frames):
        return None
    wrong = [frames[3], frames[0]]
    for j in range(len(movers)):
        for e in (-1, 1):
            alt = list(steps)
            alt[j] += e
            wrong.append(frame(4, alt))
    for j in range(len(movers)):  # a symbol one or two cells off its right place
        for off in (-2, -1, 1, 2):
            offs = [0] * len(movers)
            offs[j] = off
            wrong.append(frame(4, steps, offs=offs))
    if arrow:
        wrong.append(frame(4, steps, turn=3))
        wrong.append(frame(4, steps, turn=2))
    desc = "; ".join(f"the {'circle' if sym == 'o' else 'square'} moves {abs(d)} step{'s' if abs(d) > 1 else ''} "
                     f"{'clockwise' if d > 0 else 'anticlockwise'} round the edge" for sym, _, d in movers)
    if arrow:
        desc += "; the middle triangle turns 90° clockwise"
    return fig_q("figure-series", f"Which figure comes next? {' '.join(tok(f) for f in frames[:4])} [[?]]",
                 frames[4], [w for w in wrong if w], f"In each step {desc}.", r)


TRANSFORMS = [("turned 90° clockwise", lambda g: rot_k(g, 1)), ("turned 180°", lambda g: rot_k(g, 2)),
              ("turned 90° anticlockwise", lambda g: rot_k(g, 3)), ("mirrored (left and right swap)", mir),
              ("reflected in water (top and bottom swap)", flp)]


def nv_analogy(r, level):
    a = asym_grid(r, level)
    c = asym_grid(r, level, len(a)) if a else None
    if not a or not c:
        return None
    ts = TRANSFORMS[:4] if level == "easy" else TRANSFORMS
    if level == "hard":  # two steps: turn, then mirror
        k = r.choice([1, 3])
        name, t = f"turned {TURNS[k]} and then mirrored", (lambda k: lambda g: mir(rot_k(g, k)))(k)
    else:
        name, t = r.choice(ts)
    return fig_q("figure-analogy", f"{tok(a)} is to {tok(t(a))} as {tok(c)} is to which figure?",
                 t(c), dihedral(c), f"The second figure is the first one {name}; do the same to the third figure.", r)


def nv_mirror(r, level):
    g = asym_grid(r, level)
    if not g:
        return None
    d = dihedral(g)
    if r.random() < 0.5:
        return fig_q("mirror-image", f"Which is the mirror image of {tok(g)} when the mirror is held upright on its "
                     "right-hand side?", mir(g), [flp(g), rot_k(g, 2), g, rot_k(g, 1)] + d,
                     "A mirror on the side swaps left and right, keeping top and bottom; arrows and slanted lines flip "
                     "with it.", r)
    return fig_q("water-image", f"Which is the water image of {tok(g)} (the reflection in water below it)?",
                 flp(g), [mir(g), rot_k(g, 2), g, rot_k(g, 3)] + d,
                 "Water below the figure swaps top and bottom, keeping left and right.", r)


def nv_rotation(r, level):
    g = asym_grid(r, level)
    if not g:
        return None
    if level == "hard":
        k = r.choice([1, 3])
        return fig_q("rotation", f"{tok(g)} is turned {TURNS[k]} and then reflected in a mirror held on its right. "
                     "Which figure results?", mir(rot_k(g, k)), [rot_k(mir(g), k), rot_k(g, k), mir(g)] + dihedral(g),
                     f"Turn it {TURNS[k]} first, then swap left and right. Doing it in the other order gives a "
                     "different figure.", r)
    k = r.choice([1, 2, 3])
    return fig_q("rotation", f"Which figure shows {tok(g)} turned {TURNS[k]}?", rot_k(g, k), dihedral(g),
                 f"Turning by {TURNS[k]} moves every part, and every arrow, round by that amount.", r)


def nv_odd(r, level):
    g = asym_grid(r, level)
    if not g:
        return None
    ks = r.sample(range(4), 3)
    same = [rot_k(g, k) for k in ks]
    odd = mir(rot_k(g, r.randrange(4)))
    return fig_q("odd-figure", "Three of these figures are the same figure turned round; one is not. "
                 "Which is the odd one out?", odd, same,
                 "Three options are turns of one figure; the odd one is its mirror image, which no turn can give.", r)


def nv_completion(r, level):
    k = 2 if level == "easy" else 3
    for _ in range(200):
        q = rand_grid(r, k, "medium" if level == "easy" else level)  # small pieces need more symbols for variety
        if len({enc(x) for x in dihedral(q)}) >= (4 if k == 2 else 8):  # a 2x2 piece has at most 4 distinct turns
            break
    else:
        return None
    parts = {"top left": q, "top right": mir(q), "bottom left": flp(q), "bottom right": flp(mir(q))}
    hide = r.choice(list(parts))
    rows = []
    for top in (True, False):
        left = parts["top left" if top else "bottom left"]
        right = parts["top right" if top else "bottom right"]
        for i in range(k):
            lrow = ("?",) * k if hide == ("top left" if top else "bottom left") else left[i]
            rrow = ("?",) * k if hide == ("top right" if top else "bottom right") else right[i]
            rows.append(lrow + rrow)
    full = tuple(rows)
    ans = parts[hide]
    return fig_q("pattern-completion", f"The figure is symmetrical about its middle line both ways. Which piece fills "
                 f"the {hide} part marked ?  {tok(full)}", ans, dihedral(q),
                 f"The {hide} part is a reflection of the parts beside it, across the middle lines.", r)


def holes(r, rows, cols, count):
    cells = [["."] * cols for _ in range(rows)]
    for i in r.sample(range(rows * cols), count):
        cells[i // cols][i % cols] = "o"
    return tuple(tuple(row) for row in cells)


def nv_folding(r, level):
    empty2 = (".", ".")
    if level == "hard":  # right half over the left, then the bottom half up over the top: the top-left quarter
        quarter = holes(r, 3, 3, r.randint(2, 4))  # a 6x6 sheet, so the folded quarter is 3x3
        top = tuple(row + row[::-1] for row in quarter)
        full = top + flp(top)
        only_first = top + tuple(("." ,) * 6 for _ in range(3))
        left_only = tuple(row + (".",) * 3 for row in quarter + flp(quarter))
        copied = tuple(row + row for row in quarter + quarter)
        return fig_q("paper-folding", "A square sheet is folded in half (the right half over the left), then folded "
                     "again (the bottom half up over the top), and holes are punched through the folded sheet as "
                     f"shown {tok(quarter)}. Which shows the sheet unfolded?", full,
                     [only_first, left_only, copied, rot_k(full, 1)],
                     "Unfolding reflects the holes across each fold line in turn, so the sheet ends up symmetrical "
                     "about both middle lines.", r)
    folded = holes(r, 4, 2, r.randint(1, 3) if level == "easy" else r.randint(2, 4))
    full = tuple(row[::-1] + row for row in folded)  # the left half lies mirrored over the right
    return fig_q("paper-folding", "A square sheet is folded in half, the left half over the right half, and holes are "
                 f"punched through the folded sheet as shown {tok(folded)}. Which shows the sheet unfolded?", full,
                 [tuple(row + row for row in folded), tuple(empty2 + row for row in folded),
                  tuple(row[::-1] + empty2 for row in folded), flp(full)],
                 "Unfolding reflects every hole across the fold line, so the two halves are mirror images.", r)


def nv_dice(r, level):
    nums = list(range(1, 7))
    r.shuffle(nums)
    pairs = [(nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5])]
    n_views = 3 if level != "hard" else 2
    views = []
    for _ in range(n_views):
        view = tuple(sorted(r.choice(p) for p in pairs))
        if view in views:
            return None
        views.append(view)

    def pairings(items):
        if not items:
            yield []
            return
        a = items[0]
        for b in items[1:]:
            rest = [x for x in items[1:] if x != b]
            for p in pairings(rest):
                yield [(a, b)] + p

    fits = [p for p in pairings(list(range(1, 7))) if all(not (a in v and b in v) for v in views for a, b in p)]
    x = r.randint(1, 6)
    opp = {b if a == x else a for p in fits for a, b in p if x in (a, b)}
    if len(opp) != 1:
        return None
    ans = opp.pop()
    wrong = [v for v in range(1, 7) if v not in (x, ans)]
    r.shuffle(wrong)
    shown = "; ".join(", ".join(map(str, v)) for v in views)
    return placed("dice", f"{len(views)} positions of the same die show these numbers on the three faces you can see: "
                  f"{shown}. Which number is on the face opposite {x}?", ans, wrong,
                  dice_expl(x, ans, views), r)


def dice_expl(x, ans, views):
    seen_with = sorted({n for v in views if x in v for n in v} - {x})
    first = (f"{', '.join(map(str, seen_with))} {'is' if len(seen_with) == 1 else 'are'} seen next to {x}, so "
             f"{'it is' if len(seen_with) == 1 else 'they are'} not opposite it. ") if seen_with else ""
    return (f"Faces seen together are never opposite each other. {first}Trying every way to split the six numbers "
            f"into three opposite pairs that fits all the positions, {x} is always opposite {ans}.")


def nonverbal_plan(level):
    return [("figure-series", 60, nv_rotation_series), ("figure-series-moving", 60, nv_moving_series),
            ("figure-analogy", 60, nv_analogy), ("mirror-water", 105, nv_mirror), ("odd-figure", 60, nv_odd),
            ("rotation", 50, nv_rotation), ("pattern-completion", 55, nv_completion),
            ("paper-folding", 50, nv_folding), ("dice", 50, nv_dice)]


# =================================================================== driver
def build(plan, level, seed, seen):
    """`seen` is shared by the three levels of a booklet, so no question appears at two levels."""
    r = random.Random(seed)
    out = []
    for name, count, gen in plan:
        got, tries = 0, 0
        while got < count:
            tries += 1
            if tries > 20000:
                raise RuntimeError(f"{level}/{name}: only {got}/{count}")
            q = gen(r, level)
            if not q:
                continue
            key = (q["question"], tuple(sorted(q["options"])))
            if key in seen:
                continue
            seen.add(key)
            out.append(q)
            got += 1
    r.shuffle(out)
    return out


def validate(bank, label):
    assert len(bank) == PER_LEVEL, (label, len(bank))
    for q in bank:
        assert set(q) == {"topic", "question", "options", "answer", "explanation"}, (label, q)
        assert len(q["options"]) in (4, 5) and len(set(q["options"])) == len(q["options"]), (label, q)
        assert 0 <= q["answer"] < len(q["options"]), (label, q)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    seen = {"verbal": set(), "nonverbal": set()}
    for i, level in enumerate(LEVELS):
        for name, plan, seed in (("verbal", verbal_plan(level), 61000 + i), ("nonverbal", nonverbal_plan(level), 62000 + i)):
            bank = build(plan, level, seed, seen[name])
            validate(bank, f"{name}/{level}")
            (out / f"oir_{name}_{level}.json").write_text(json.dumps(bank, indent=1, ensure_ascii=False) + "\n")
            print(f"oir_{name}_{level}: {len(bank)} questions")
