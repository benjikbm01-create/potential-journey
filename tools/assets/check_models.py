#!/usr/bin/env python3
"""Fails if any Underdeep model or blockstate points at a texture/model that does not exist (UD-009).

A bare texture name such as "guardian_altar" resolves to minecraft:guardian_altar and renders as the magenta
missing texture; this catches it before the game does. Run automatically at the end of stage2_assets.py.
"""
import glob
import json
import os
import re
import sys

R = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources", "assets")


def split(ref):
    return ref.split(":", 1) if ":" in ref else ("minecraft", ref)


def main():
    bad = []
    for f in glob.glob(os.path.join(R, "underdeep", "models", "**", "*.json"), recursive=True):
        m = json.load(open(f))
        name = os.path.relpath(f, R)
        ns, p = split(m.get("parent", "minecraft:x"))
        if ns == "underdeep" and not os.path.exists(os.path.join(R, ns, "models", p + ".json")):
            bad.append(f"{name}: parent {m['parent']}")
        refs = list(m.get("textures", {}).values())
        refs += [fc.get("texture", "#") for e in m.get("elements", []) for fc in e.get("faces", {}).values()]
        for t in refs:
            if t.startswith("#") or t.startswith("minecraft:"):
                continue
            if ":" not in t:
                bad.append(f"{name}: bare texture '{t}' (resolves to minecraft:{t})")
                continue
            ns, p = split(t)
            if not os.path.exists(os.path.join(R, ns, "textures", p + ".png")):
                bad.append(f"{name}: missing texture {t}")
    for f in glob.glob(os.path.join(R, "underdeep", "blockstates", "*.json")):
        for ref in re.findall(r'"model":\s*"([^"]+)"', open(f).read()):
            ns, p = split(ref)
            if ns == "underdeep" and not os.path.exists(os.path.join(R, ns, "models", p + ".json")):
                bad.append(f"{os.path.relpath(f, R)}: missing model {ref}")
    for b in bad:
        print("MODEL CHECK:", b)
    print(f"model check: {len(bad)} broken references")
    return len(bad)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
