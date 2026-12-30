#!/usr/bin/env python3
"""Remove one side (back or front) of the template, with every link to it.

Usage: python3 .ia/scripts/prune-side.py back|front
"""
import os
import re
import shutil
import sys

STACKS = {'back': ['java-spring.md', 'java-errors.md'], 'front': ['react-next.md']}

if len(sys.argv) != 2 or sys.argv[1] not in STACKS:
    sys.exit(__doc__)
side = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(root)

gone = [f'.ia/{kind}/{side}' for kind in ('workflows', 'agents', 'skills', 'references')]
gone += [f'.ia/stacks/{name}' for name in STACKS[side]]
for path in gone:
    if os.path.isdir(path):
        shutil.rmtree(path)
    elif os.path.exists(path):
        os.remove(path)

skills = '.claude/skills'
if os.path.isdir(skills):
    for name in os.listdir(skills):
        link = os.path.join(skills, name)
        if os.path.islink(link) and not os.path.exists(link):
            os.remove(link)


def is_dead(target):
    return any(target == g or target.startswith(g + '/') for g in gone)


LINK = re.compile(r'\[([^\]]*)\]\(([^)\s#]+)(#[^)]*)?\)')


def prune(path):
    text = open(path, encoding='utf-8').read()
    text = re.sub(rf'<!-- {side} -->\n.*?<!-- /{side} -->\n', '', text, flags=re.S)
    text = re.sub(r'<!-- /?(back|front) -->\n', lambda m: m.group(0) if m.group(1) != side else '', text)
    base = os.path.dirname(path)
    lines = []
    for line in text.split('\n'):
        links = [m for m in LINK.finditer(line) if not m.group(2).startswith(('http', 'mailto', '<'))]
        dead = [m for m in links if is_dead(os.path.normpath(os.path.join(base, m.group(2))))]
        if line.startswith(f'| {side} |'):
            continue
        if not dead:
            lines.append(line)
            continue
        if line.startswith('|') and len(dead) == len(links):
            continue
        for m in dead:
            if line.startswith('|') or len(dead) < len(links):
                line = re.sub(r'(,\s*)?' + re.escape(m.group(0)) + r'(\s*,)?',
                              lambda x: ', ' if x.group(1) and x.group(2) else '', line, count=1)
            else:
                line = line.replace(m.group(0), m.group(1), 1)
        line = re.sub(r'(\S)  +(?=\[)', r'\1 ', line)
        lines.append(line)
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))


for base, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'plans')]
    for name in files:
        path = os.path.normpath(os.path.join(base, name))
        if name.endswith(('.md', '.mdc')) and not os.path.islink(path):
            if path.startswith(('.ia', '.cursor', '.claude')) or path in ('AGENTS.md', 'README.md'):
                prune(path)

print(f'Removed the {side}-end side. Run .ia/scripts/check-links.sh and review AGENTS.md.')
