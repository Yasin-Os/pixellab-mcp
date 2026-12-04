#!/usr/bin/env python3
"""Parse a uiautomator dump XML into a compact list of actionable nodes.
Usage: parse-ui.py <xmlfile> [--all]
Prints: class, clickable, resource-id, text, bounds center.
--all: include non-clickable structural nodes too (default: only nodes with
an id or text, plus clickable leaf nodes)."""
import re, sys

path = sys.argv[1]
show_all = '--all' in sys.argv
xml = open(path).read()
for m in re.finditer(r'<node[^>]*>', xml):
    s = m.group(0)
    rid = re.search(r'resource-id="([^"]*)"', s)
    txt = re.search(r'(?<!-)text="([^"]*)"', s)
    b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
    cls = re.search(r'class="([^"]*)"', s)
    click = 'clickable="true"' in s
    sel = 'selected="true"' in s
    ena = 'enabled="false"' in s
    rid = rid.group(1) if rid else ''
    txt = txt.group(1) if txt else ''
    if not show_all and not rid and not txt and not click:
        continue
    if b:
        x1, y1, x2, y2 = map(int, b.groups())
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        bounds = f'[{x1},{y1}][{x2},{y2}]'
    else:
        cx, cy, bounds = -1, -1, ''
    cname = cls.group(1).split('.')[-1] if cls else '?'
    short_id = rid.split('/')[-1] if '/' in rid else rid
    flags = ('*' if sel else '') + ('!disabled' if ena else '')
    print(f'{cname:16} clk={int(click)} {short_id:38} {txt!r:24} {bounds:22} ctr=({cx},{cy}) {flags}')
