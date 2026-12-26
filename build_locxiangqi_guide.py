"""Generate the bilingual LocXiangqi user guide."""
import html
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
site = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
guide = json.loads((ROOT / 'data/locxiangqi-guide.json').read_text(encoding='utf-8'))
version, sections = guide['version'], guide['sections']

def e(value):
    return html.escape(str(value), quote=True)

def both(vi, en):
    return f'<span data-lang="vi" lang="vi">{e(vi)}</span><span data-lang="en" lang="en">{e(en)}</span>'

def title(item):
    return both(item['title_vi'], item['title_en'])

def images(item, lang):
    out = ''
    for name in item['images']:
        # A screen that has not changed keeps its picture from the newest older version.
        folders = sorted((ROOT / 'assets/locxiangqi/guides').iterdir(), key=lambda p: [int(n) for n in p.name.split('.')] if p.name[0].isdigit() else [0], reverse=True)
        path = next(p for p in (f'assets/locxiangqi/guides/{f.name}/{lang}/{name}.png' for f in folders) if (ROOT / p).is_file())
        width, height = struct.unpack('>II', (ROOT / path).read_bytes()[16:24])
        # Pictures of a computer screen take the full width; every picture opens in its real size.
        wide = ' style="flex:1 1 100%;width:100%;max-width:100%;grid-column:1/-1"' if width > height else ''
        big = ' style="width:100%;max-width:100%;height:auto"' if wide else ''
        caption = item.get(f'captions_{lang}', {}).get(name, '')
        out += (f'<figure{wide}><a href="../../{path}" target="_blank" rel="noopener"><img src="../../{path}" width="{width}" height="{height}"{big} loading="lazy" '
                f'alt="LocXiangqi: {e(caption or item["title_" + lang])}"></a>{f"<figcaption>{e(caption)}</figcaption>" if caption else ""}</figure>')
    return f'<div class="screenshots">{out}</div>' if out else ''

def links(item, lang):
    rows = ''.join(f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener noreferrer">{e(x["name"])}</a>: {e(x[lang])}</li>' for x in item.get('links', []))
    return f'<ul>{rows}</ul>' if rows else ''

def section(item):
    body = ''
    for lang in ('vi', 'en'):
        steps = ''.join(f'<li>{e(step)}</li>' for step in item[f'steps_{lang}'])
        note = f'<p class="manual-note">{e(item[f"note_{lang}"])}</p>' if f'note_{lang}' in item else ''
        body += f'<div data-lang="{lang}" lang="{lang}"><ol class="steps">{steps}</ol>{links(item, lang)}{note}{images(item, lang)}</div>'
    return f'<section id="{e(item["id"])}" class="guide-section"><h2>{title(item)}</h2>{body}</section>'

contents = ''.join(f'<li><a href="#{e(s["id"])}">{title(s)}</a></li>' for s in sections)
contact = e(site['contact_email'])
page = f'''<!doctype html>
<html lang="vi" data-current-lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="title-vi" content="Hướng dẫn sử dụng LocXiangqi"><meta name="title-en" content="LocXiangqi User Guide">
<meta name="description" content="Bilingual user guide for LocXiangqi, an offline Xiangqi app for Android.">
<title>Hướng dẫn sử dụng LocXiangqi</title><link rel="stylesheet" href="../../assets/style.css"><link rel="stylesheet" href="../../assets/sysadmin-toolkit/guide.css">
<script defer src="../../assets/sysadmin-toolkit/guide.js"></script></head><body class="manual">
<a class="skip" href="#content">{both('Đến nội dung', 'Skip to content')}</a>
<header class="manual-top"><div class="manual-wrap top-row"><a class="manual-brand" href="index.html">LocXiangqi <span>{both('Hướng dẫn sử dụng', 'User guide')}</span></a>
<nav class="manual-language" aria-label="Language"><button type="button" data-set-lang="vi" aria-pressed="true">VI</button><button type="button" data-set-lang="en" aria-pressed="false">EN</button></nav></div></header>
<div class="manual-wrap manual-layout"><aside class="manual-sidebar"><nav aria-label="Guide"><ul>{contents}</ul><a href="../../apps/locxiangqi.html">{both('Chính sách quyền riêng tư', 'Privacy policy')}</a><a href="../../index.html">Privacy Center</a></nav></aside>
<main id="content" class="manual-content"><header class="guide-heading"><p class="guide-kicker">{both('Phiên bản', 'Version')} {e(version)} · Android</p><h1>{both('Hướng dẫn sử dụng LocXiangqi', 'LocXiangqi User Guide')}</h1><p class="guide-lead">{both('Học cờ tướng, đấu cờ, phá trận và luận trận, không cần tài khoản hay kết nối Internet.', 'Learn Xiangqi, play, solve puzzles and review your games, with no account or Internet connection.')}</p></header>
{''.join(section(s) for s in sections)}</main></div>
<footer class="manual-wrap manual-footer"><div>© {e(site['publisher'])}</div><div>{both('Liên hệ', 'Contact')}: <a href="mailto:{contact}">{contact}</a></div></footer></body></html>
'''
out = ROOT / 'guides/locxiangqi/index.html'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding='utf-8')
print(f'Generated the LocXiangqi guide with {len(sections)} sections.')
