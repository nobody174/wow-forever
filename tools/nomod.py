"""No modifier keys in macros (owner, 2026-12-10): one macro per spell instead of Shift/Ctrl/Alt choices.

variants(code) -> {state: code}, state in ("", "shift", "ctrl", "alt"), one per key state the macro reacts to.
Each variant has no modifier conditions left: options that need another key are dropped and the key test is removed
from the options that stay. In a held-key variant only the clauses that the key chose are kept, so "Shift for Chain
Lightning" becomes a plain Chain Lightning macro. A variant that casts nothing (a Shift cancel, say) is dropped.
"""
import re

STATES = ("", "shift", "ctrl", "alt")
COND = re.compile(r"\[([^\]]*)\]")
ACT = re.compile(r"^/(cast|castsequence|use|petattack|petfollow|petpassive|petdefensive|petstay|equip\w*)\b")


def _test(term, state):
    """True/False for a modifier term in this key state, None for any other condition."""
    m = re.match(r"^(no)?mod(?::([a-z/]+))?$", term.strip())
    if not m:
        return None
    keys = m.group(2).split("/") if m.group(2) else ["shift", "ctrl", "alt"]
    held = state in keys
    return not held if m.group(1) else held


def _option(text, state):
    """One [..] option -> (option without modifier terms or None if it can't be true, a modifier term was true)."""
    keep, chosen = [], False
    for term in text.split(","):
        r = _test(term, state)
        if r is False:
            return None, False
        if r is True and not term.strip().startswith("no"):
            chosen = True
        if r is None and term.strip():
            keep.append(term.strip())
    return "[" + ",".join(keep) + "]", chosen


def _clause(clause, state):
    """'[a][b] Spell' -> (clause for this state or None, chosen by a held key)."""
    clause = clause.strip()
    opts = COND.findall(clause)
    rest = COND.sub("", clause).strip()
    if not opts:
        return rest, False
    live, chosen = [], False
    for o in opts:
        text, c = _option(o, state)
        if text is not None:
            live.append(text)
            chosen = chosen or c
    if not live:
        return None, False
    if "[]" in live:  # an empty option is always true: the ones after it never matter
        live = live[:live.index("[]") + 1]
    if live[-1] == "[]":
        live = live[:-1]
        if not live:
            return rest, chosen
        return "".join(live) + "[] " + rest, chosen
    return "".join(live) + (" " + rest if rest else ""), chosen


def _line(line, state):
    m = re.match(r"^(#showtooltip|/\w+)(\s*)(.*)$", line)
    if not m or "[" not in m.group(3) or not COND.search(m.group(3)) or m.group(1) == "/castsequence":
        return line
    head, args = m.group(1), m.group(3)
    parts = [c for c in (_clause(c, state) for c in args.split(";")) if c[0] is not None]
    if state and any(c for _, c in parts):
        parts = [p for p in parts if p[1]]
    parts = [p for p, _ in parts]
    for i, p in enumerate(parts):  # once a clause is unconditional, later clauses never run
        if not p.startswith("[") or "[] " in p:
            parts = parts[:i + 1]
            break
    if not parts:
        return "#showtooltip" if head == "#showtooltip" else None
    if all(p in ("", "[]") for p in parts):
        return head
    return head + " " + "; ".join(parts)


def has_mod(code):
    return any(_test(t, "") is not None for opt in COND.findall(code) for t in opt.split(","))


def _states(code):
    named = set(re.findall(r"mod:([a-z/]+)", code))
    keys = {k for n in named for k in n.split("/")}
    if re.search(r"(?<![a-z:])mod(?=[,\]])", code):
        keys.add("shift")
    return [""] + [s for s in STATES[1:] if s in keys]


def variants(code):
    if not has_mod(code):
        return {"": code}
    out = {}
    for state in _states(code):
        lines = [l for l in (_line(x, state) for x in code.split("\n")) if l is not None]
        v = "\n".join(lines)
        if not any(ACT.match(l) for l in lines):
            continue
        if v not in out.values():
            out[state] = v
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Whole macros: (name, code) -> [(name, code, state)], with names for the new ones.
# ---------------------------------------------------------------------------------------------------------------------
# The owner keeps these on modifiers: stance and form swapping (Warrior, Druid).
KEEP = {("Warrior", "Stance toggle (Battle <> Defensive, mods for others)"), ("Druid", "Cat Form (Shift = Bear Form)")}
MODWORDS = re.compile(r"Shift|Ctrl|Alt\b|modifier|selector|picker|one key|one button|aim options|target choices|toggle|"
                      r"stop key|cancel key| / |, | and | or |friends|chooser|switcher|on / off|sets focus|by situation|key\b|summoner|creator|teleports|spreader|poisons|instant cast", re.I)
SKIP_NAME = re.compile(r"(Stance|Form)$|^Auto Shot$")


def _casts(code):
    """[(line, [spell per clause])] for the lines that cast or use something."""
    out = []
    for line in code.split("\n"):
        m = re.match(r"^/(cast|use)\s+(.*)$", line)
        if m:
            names = [COND.sub("", c).strip().lstrip("!") for c in m.group(2).split(";")]
            out.append((line, [n for n in names if n and not n.isdigit()]))
    return out


def _auto_name(code, base):
    casts = [(l, [n for n in names if not SKIP_NAME.search(n)]) for l, names in _casts(code)]
    casts = [c for c in casts if c[1]]
    if not casts:
        pets = re.findall(r"^/pet(\w+)", code, re.M)
        return "Pet " + " and ".join(pets) if pets else None
    changed = [c for c in casts if c[0] not in base.split("\n")] or casts
    if len(casts) > 1:
        first, last = casts[0][1][0], changed[-1][1][0]
        name = first if first == last else "%s, then %s" % (first, last)
    else:
        name = " or ".join(dict.fromkeys(casts[0][1]))
    if re.search(r"^/use 17\b", code, re.M):
        name += " (off hand)"
    return name


def _stopped(code):
    """Drops what follows an unconditional /stopmacro (it can never run)."""
    lines = code.split("\n")
    for i, l in enumerate(lines):
        if l.strip() == "/stopmacro":
            return "\n".join(lines[:i])
    return code


def split(cls, name, code):
    """[(name, code, state)] for one macro; the first is the no-key version when there is one."""
    if (cls, name) in KEEP or not has_mod(code):
        return [(name, code, "")]
    vs = {s: _stopped(v) for s, v in variants(code).items()}
    vs = {s: v for s, v in vs.items() if any(ACT.match(l) for l in v.split("\n"))}
    base = vs.get("")
    out = []
    for state, v in vs.items():
        if state and base is not None:
            from macro_merge import spells
            if spells(v) == spells(base):
                # Same spell, other target (Shift for mouseover): one macro that tries the mouseover first.
                casts = _casts(v)
                one = [c for c in casts if "@mouseover" in c[0]]
                if len(one) == 1 and ";" not in one[0][0] and "[]" not in one[0][0]:
                    v2 = v.replace(one[0][0], re.sub(r"\]\s+(?=[^\[]+$)", "][] ", one[0][0], count=1))
                    out = [(x[0], v2 if x[2] == "" else x[1], x[2]) for x in out]
                continue
            if set(base.split("\n")) <= set(v.split("\n")):
                continue  # the base plus an extra: nothing a separate key adds
        tip = re.match(r"^#showtooltip ([^\[;\n]+)$", v, re.M)
        if tip and tip.group(1).strip() not in v.split("\n", 1)[-1]:
            v = "#showtooltip" + v[tip.end():]  # the fixed icon was another key's spell
        nm = name if (not state and not MODWORDS.search(name)) else _auto_name(v, base or "")
        if nm:
            out.append((nm, v, state))
    return out
