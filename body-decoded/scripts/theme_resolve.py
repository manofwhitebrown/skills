#!/usr/bin/env python3
"""Single source of truth for which theme a post uses.

Both the builder and the strategy layer import this, so the theme recorded in the post log is the theme that was
actually drawn, never the placeholder "auto".

  python scripts/theme_resolve.py content.json     # prints the resolved theme name
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import atlas as ATL  # noqa: E402

THEME_NAMES = ("volt", "ember", "ice", "mint", "sunset", "gold", "paper")


def auto_theme(data):
    """Pick a fitting theme from the body area / kind when brand theme is 'auto' (uses the registry's body areas)."""
    terms = data.get("region") or data.get("regions") or []
    terms = [terms] if isinstance(terms, str) else list(terms)
    area_theme = {"upper arm": "volt", "forearm": "volt", "elbow": "volt", "shoulder": "volt", "chest": "volt", "neck": "volt",
                  "abdomen": "ember", "ribcage": "ember", "back": "mint", "hip": "ice", "thigh": "ice", "lower leg": "ice", "calf": "ice", "ankle": "gold"}
    votes = {}
    try:
        reg = ATL.registry()
        for t in terms:
            res = ATL.resolve(t)
            keys = res.get("parts") or []
            if res["kind"] == "joint":
                votes["gold"] = votes.get("gold", 0) + 1
            for k in keys:
                th = area_theme.get(reg["parts"][k]["area"])
                if th:
                    votes[th] = votes.get(th, 0) + 1
    except Exception:  # noqa
        pass
    if any(ATL.norm(t) in ("achilles", "achilles_tendon") for t in terms):
        votes = {"gold": 99}
    kind = str(data.get("kind", "")).lower()
    pick = max(votes, key=votes.get) if votes else None
    if pick:
        pass
    elif kind in ("tendon", "ligament", "joint", "bone"):
        pick = "gold"
    elif kind == "concept":
        pick = "sunset"
    elif kind == "exercise":
        pick = "paper"
    if not pick:
        order = ["volt", "ice", "mint", "ember", "sunset", "gold"]
        pick = order[sum(ord(ch) for ch in str(data.get("topic", ""))) % len(order)]
    return pick



def requested_theme(data, brand_path=None):
    """The theme the user asked for: post-level brand.theme wins over assets/brand.json; default 'auto'."""
    user = {}
    p = brand_path or os.path.join(SKILL, "assets", "brand.json")
    if os.path.exists(p):
        user.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if v not in (None, "")})
    user.update({k: v for k, v in (data.get("brand") or {}).items() if v not in (None, "")})
    return user.get("theme", "auto")


def resolve_theme(data, brand_path=None):
    """Returns (resolved_name, problem). `problem` is a string when the requested name is not a real theme
    (the builder then falls back to volt, and says so), else None. The resolved name is never 'auto'."""
    name = requested_theme(data, brand_path)
    if name == "auto":
        name = auto_theme(data)
    if name not in THEME_NAMES:
        return "volt", f"unknown theme {name!r}; using volt. Valid themes: {', '.join(THEME_NAMES)}"
    return name, None


if __name__ == "__main__":
    name, problem = resolve_theme(json.load(open(sys.argv[1], encoding="utf-8")))
    print(name)
    if problem:
        print("WARN:", problem, file=sys.stderr)
        sys.exit(1)
