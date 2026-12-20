#!/usr/bin/env python3
"""Generate Quarto Markdown fragments from a *sanitized, public* researchmap JSON file.

No external packages required; do not commit raw researchmap export files.
Run automatically via project.pre-render in _quarto.yml.
"""
import json
import re
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "researchmap_public.json"
EN = ROOT / "_works_en.md"
JA = ROOT / "_works_ja.md"

def localized(obj, locale):
    if isinstance(obj, str):
        return obj
    if not isinstance(obj, dict):
        return ""
    return str(obj.get(locale) or obj.get("ja") or obj.get("en") or "")

def escape(s):
    # Escape Markdown control sequences, but leave Japanese typography untouched.
    return re.sub(r'([\\`*_\[\]<>])', r'\\\1', str(s))

def pretty_date(date, locale, status=None):
    year = str(date)[:4] if date else "n.d."
    if status == "forthcoming":
        return f"{year}年・近刊" if locale=="ja" else f"{year}, forthcoming"
    return year

def author_line(entry, locale):
    names = entry.get('contributors') or {}
    n = names.get(locale) or names.get('ja') or names.get('en') or []
    if locale == 'en':
        n = ['Taichi Saigo' if s.replace(' ', '') == '西郷太一' else s for s in n]
    if locale == 'ja':
        return '・'.join(escape(s) for s in n)
    return ', '.join(escape(s) for s in n)

def venue_line(entry, locale):
    venue = localized(entry.get('venue'),locale)
    if not venue: return ''
    if venue.startswith('日本語文法 /'):
        venue='日本語文法'
    vol = entry.get('volume','')
    issue = entry.get('number','')
    pages = '-'.join([str(entry.get(k,'')) for k in ('starting_page','ending_page') if entry.get(k)])
    result = f'*{escape(venue)}*'
    if vol: result += f' {escape(vol)}'
    if issue: result += f'({escape(issue)})'
    if pages: result += f': {escape(pages)}'
    return result

def item_line(entry, locale):
    kind=entry['kind']
    parts=[]
    authors=author_line(entry,locale)
    date_str=f"({pretty_date(entry.get('date'),locale,entry.get('status'))})"
    parts.append(f"{authors} {date_str}" if authors else date_str)
    title = escape(localized(entry.get('title'),locale))
    if kind=='book':
        parts.append(f'『{title}』' if locale=='ja' else f'*{title}*')
        publisher=localized(entry.get('publisher'),locale)
        if publisher:parts.append(escape(publisher))
        if entry.get('role')=='editor': parts.append('(編：西郷太一)' if locale=='ja' else '(ed. Taichi Saigo)')
    else:
        parts.append(f'「{title}」' if locale=='ja' else f'“{title}”')
        venue=venue_line(entry,locale) if kind=='paper' else escape(localized(entry.get('venue'),locale))
        if venue: parts.append(venue)
        if kind=='presentation':
            if locale=='ja':
                typ={'poster_presentation':'ポスター発表','oral_presentation':'口頭発表'}.get(entry.get('presentation_type'))
            else:
                typ={'poster_presentation':'Poster','oral_presentation':'Oral presentation'}.get(entry.get('presentation_type'))
            if typ: parts.append(typ)
            date = entry.get('date') or ''
            if len(date)==10: parts.append(date)
    url=entry.get('url')
    if not url and entry.get('doi'):
        url='https://doi.org/'+entry['doi'].replace('https://doi.org/','')
    result='- ' + '. '.join(p for p in parts if p).rstrip('.') + '.'
    if url and url.startswith('https://'):
        result += f' [{"詳細" if locale=="ja" else "Details"}]({url})'
    return result

def build(items, locale):
    papers=sorted([x for x in items if x['kind']=='paper'],key=lambda x:x.get('date',''),reverse=True)
    books=sorted([x for x in items if x['kind']=='book'],key=lambda x:x.get('date',''),reverse=True)
    talks=sorted([x for x in items if x['kind']=='presentation'],key=lambda x:x.get('date',''),reverse=True)
    if locale=='ja':
        heads=['## 論文・著書','### 論文','### 著書等','## 学会発表']
    else:
        heads=['## Publications','### Articles','### Books','## Presentations']
    lines=[heads[0],'',heads[1],'']
    lines.extend([item_line(x,locale)+'\n' for x in papers] or ['（なし）\n' if locale=='ja' else 'None.\n'])
    lines.extend(['',heads[2],''])
    lines.extend([item_line(x,locale)+'\n' for x in books] or ['（なし）\n' if locale=='ja' else 'None.\n'])
    lines.extend(['',heads[3],''])
    lines.extend([item_line(x,locale)+'\n' for x in talks] or ['（なし）\n' if locale=='ja' else 'None.\n'])
    return '\n'.join(lines).rstrip()+'\n'

def main():
    if not DATA.is_file(): raise FileNotFoundError(f'No sanitized data found: {DATA}')
    data=json.loads(DATA.read_text(encoding='utf-8'))
    items=data['items']
    for x in items:
        if x.get('kind') not in {'paper','book','presentation'}:
            raise ValueError('Invalid kind in public data')
    JA.write_text(build(items,'ja'),encoding='utf-8')
    EN.write_text(build(items,'en'),encoding='utf-8')
    print(f'Generated {JA.name} and {EN.name} from {len(items)} public items')

if __name__=='__main__': main()
