#!/usr/bin/env python3
"""Bring YAML files in line with Home Assistant's YAML style guide
(https://contributors.home-assistant.io/writing/reference/yaml/), or check them.

    python3 scripts/ha_yaml_style.py            # fix every packages/ and dashboards/ file in place
    python3 scripts/ha_yaml_style.py --check    # report what would change; exit 1 if anything would

Fixes: flow-style lists to block lists (rules 5 and 15), the default `mode: single` (rule 11), empty
`{}` values (rules 7 and 11), template conditions to the shorthand form (rule 20), single-quoted
scalars to double quotes (rule 8), and free text left unquoted (rule 8). Identifiers stay unquoted
(rule 13): entity IDs, icons, card types, actions and fixed option values.
"""
import glob
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
# Keys whose values are free text for people to read, so they get double quotes.
TEXT_KEYS = ("name", "alias", "description", "title", "heading", "primary", "secondary", "content",
             "message", "unit_of_measurement", "example", "summary")


def quote(v):
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def fix(text):
    out, lines, i = [], text.split("\n"), 0
    in_block, block_indent = False, 0
    while i < len(lines):
        line = lines[i]
        stripped = line.lstrip(" ")
        indent = len(line) - len(stripped)
        # Leave block scalars (templates, CSS, markdown) untouched.
        if in_block:
            if stripped == "" or indent > block_indent:
                out.append(line); i += 1; continue
            in_block = False
        if stripped.startswith("#"):
            out.append(line); i += 1; continue
        m = re.match(r"^(\s*)(- )?([A-Za-z_][\w-]*):\s*([|>][-+]?)\s*$", line)
        if m:
            in_block, block_indent = True, indent + (2 if m.group(2) else 0)
            out.append(line); i += 1; continue
        # Rule 11: drop the default mode.
        if re.match(r"^\s*mode: single\s*$", line):
            i += 1; continue
        # Rule 20: template condition to the shorthand form.
        m = re.match(r"^(\s*)- condition: template\s*$", line)
        parent = next((p for p in reversed(out) if p.strip() and len(p) - len(p.lstrip(" ")) < indent), "")
        if m and i + 1 < len(lines) and re.match(r"^\s*(- )?(conditions|if):\s*$", parent):
            n = re.match(r"^\s*value_template:\s*(\".*\")\s*$", lines[i + 1])
            if n:
                out.append(f"{m.group(1)}- {n.group(1)}"); i += 2; continue
        # Rules 5 and 15: flow list to a block list (a single item becomes a scalar).
        m = re.match(r"^(\s*)(- )?([A-Za-z_][\w-]*):\s*\[([^\]]*)\]\s*$", line)
        if m:
            items = [x.strip() for x in m.group(4).split(",") if x.strip()]
            pad = m.group(1) + ("  " if m.group(2) else "")
            head = f"{m.group(1)}{m.group(2) or ''}{m.group(3)}:"
            if len(items) == 1:
                out.append(f"{head} {items[0]}")
            else:
                out.append(head)
                out += [f"{pad}  - {x}" for x in items]
            i += 1; continue
        # Rules 7 and 11: empty mapping value.
        line = re.sub(r"^(\s*(?:- )?[A-Za-z_][\w-]*):\s*\{\}\s*$", r"\1:", line)
        # Rule 8: single-quoted scalar to double quotes.
        m = re.match(r"^(\s*(?:- )?[A-Za-z_][\w-]*:\s*)'([^']*)'\s*$", line)
        if m:
            line = m.group(1) + quote(m.group(2))
        # Rule 8: free text to double quotes.
        m = re.match(r"^(\s*(?:- )?(" + "|".join(TEXT_KEYS) + r"):\s*)([^\"'\s{&*|>\[][^#]*?)\s*$", line)
        if m and not re.match(r"^[a-z_]+\.[a-z0-9_]+$", m.group(3)):
            line = m.group(1) + quote(m.group(3))
        out.append(line); i += 1
    return "\n".join(out)


def quote_options(text):
    # input_select options are free text shown to people (rule 8).
    return re.sub(r"(\n(\s*)options:\n)((?:\2  - .*\n)+)", lambda m: m.group(1) + re.sub(
        r"^(\s*- )([^\"'\n].*)$", lambda x: x.group(1) + quote(x.group(2).strip()), m.group(3), flags=re.M), text)


def main():
    check = "--check" in sys.argv
    files = sorted(glob.glob(os.path.join(ROOT, "packages", "*.yaml")) + glob.glob(os.path.join(ROOT, "dashboards", "*.yaml")))
    files += [a for a in sys.argv[1:] if a.endswith(".yaml")]
    changed = 0
    for f in files:
        old = open(f).read()
        new = quote_options(fix(old))
        if new != old:
            changed += 1
            print(("would change " if check else "fixed ") + os.path.relpath(f, ROOT))
            if not check:
                open(f, "w").write(new)
    if check and changed:
        sys.exit(1)
    print(f"{len(files)} files, {changed} {'need changes' if check else 'changed'}")


if __name__ == "__main__":
    main()
