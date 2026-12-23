"""Generate standalone, app-specific bilingual privacy policy pages."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))

def e(value):
    return html.escape(str(value), quote=True)

def localized(vi, en):
    return f'<span data-lang="vi">{e(vi)}</span><span data-lang="en">{e(en)}</span>'

def header(relative, title_vi, title_en):
    return f'''<!doctype html>
<html lang="vi" data-current-lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index, follow"><meta name="title-vi" content="{e(title_vi)}"><meta name="title-en" content="{e(title_en)}">
<meta name="description" content="Privacy policies for apps published by {e(config['publisher'])}.">
<title>{e(title_vi)}</title><link rel="stylesheet" href="{relative}assets/style.css"><script defer src="{relative}assets/site.js"></script></head>
<body><header class="top"><div class="wrap nav"><a class="brand" href="{relative}index.html"><span aria-hidden="true"></span>Privacy Center</a><nav class="switch" aria-label="Language"><button class="lang active" data-set-lang="vi" type="button">VI</button><button class="lang" data-set-lang="en" type="button">EN</button></nav></div></header>'''

def footer(relative):
    return f'''<footer class="footer"><div class="wrap"><div>© {e(config['publisher'])} · Privacy Center</div><div>{localized('Liên hệ về quyền riêng tư','Privacy inquiries')}: <a href="mailto:{e(config['contact_email'])}">{e(config['contact_email'])}</a> · <a href="{relative}index.html">{localized('Tất cả ứng dụng','All apps')}</a></div></div></footer></body></html>'''

def section(title_vi, title_en, body_vi, body_en):
    return f'<section class="panel"><h2>{localized(title_vi,title_en)}</h2><div data-lang="vi">{body_vi}</div><div data-lang="en">{body_en}</div></section>'

def paragraph(text):
    return f'<p>{e(text)}</p>'

def paragraphs(items):
    return ''.join(paragraph(item) for item in items)

def bullets(items):
    return '<ul>'+''.join(f'<li>{e(item)}</li>' for item in items)+'</ul>'

def website_disclosure(lang, app=None):
    sources = ''.join(
        f'<li><a href="{e(source["url"])}">{e(source["title_" + lang])}</a></li>'
        for source in config['website_sources']
    )
    text = (app or {}).get('website_' + lang, config['website_' + lang])
    return paragraphs(text) + '<ul>' + sources + '</ul>'

publisher = config['publisher']
contact = config['contact_email']
date = config['effective_date']
cards = []
for app in config['apps']:
    slug = app['slug']
    assert slug.replace('-', '').isalnum() and slug == slug.lower(), 'Invalid app slug'
    guide_path = app.get('guide_path')
    guide_link = (f'<a class="app-link" href="{e(guide_path)}">{localized("Hướng dẫn sử dụng", "User guide")}</a>' if guide_path else '')
    cards.append(f'''<article class="app-card"><div><span class="tag">Android</span></div><div><h3>{e(app['name'])}</h3><p>{localized(app['subtitle_vi'], app['subtitle_en'])}</p></div><a class="app-link" href="apps/{e(slug)}.html">{localized('Xem chính sách →','View privacy policy →')}</a>{guide_link}</article>''')
    app_date = app.get('effective_date', date)  # app-scoped date; other apps and the home page keep the global one
    body = header('../', f"Chính sách quyền riêng tư – {app['name']}", f"Privacy Policy – {app['name']}")
    body += f'''<main class="wrap policy"><div class="hero"><div class="eyebrow">{localized('Chính sách ứng dụng','App-specific privacy policy')}</div><h1>{localized('Chính sách quyền riêng tư','Privacy Policy')}</h1><p class="lead">{e(app['name'])}</p><p class="meta">{localized('Ngày hiệu lực','Effective date')}: {e(app_date)} · {localized('Nhà phát triển','Developer')}: {e(publisher)}</p></div>'''
    if guide_path:
        body += f'<p class="notice"><a href="../{e(guide_path)}">{localized("Mở Hướng dẫn sử dụng SysAdmin Toolkit", "Open the SysAdmin Toolkit User Guide")}</a></p>'
    body += section('1. Giới thiệu','1. Introduction',paragraph(app['summary_vi'])+paragraph(f"Chính sách này áp dụng riêng cho ứng dụng {app['name']} (mã gói: {app['package_id']}), do {publisher} phát hành."),paragraph(app['summary_en'])+paragraph(f"This policy applies specifically to {app['name']} (package: {app['package_id']}), published by {publisher}."))
    body += section('2. Dữ liệu được truy cập','2. Data accessed',bullets(app['data_access_vi']),bullets(app['data_access_en']))
    body += section('3. Mục đích sử dụng','3. Purposes of use',bullets(app['purposes_vi']),bullets(app['purposes_en']))
    body += section('4. Xử lý dữ liệu và truyền qua mạng','4. Processing and network transfers',paragraphs(app['processing_vi']),paragraphs(app['processing_en']))
    body += section('5. Chia sẻ dữ liệu và bên thứ ba','5. Data sharing and third parties',paragraphs(app['sharing_vi']),paragraphs(app['sharing_en']))
    body += section('6. Lưu giữ và xóa dữ liệu','6. Retention and deletion',paragraphs(app['storage_vi']),paragraphs(app['storage_en']))
    body += section('7. Quyền truy cập thiết bị','7. Device permissions',bullets(app['permissions_vi']),bullets(app['permissions_en']))
    body += section('8. Bảo mật','8. Security',paragraphs(app['security_vi']),paragraphs(app['security_en']))
    body += section('9. Trẻ em','9. Children',paragraphs(app['children_vi']),paragraphs(app['children_en']))
    body += section('10. Quyền và yêu cầu của người dùng','10. User rights and requests',paragraphs(app['rights_vi']),paragraphs(app['rights_en']))
    body += section('11. Website chính sách và GitHub Pages','11. Policy website and GitHub Pages',website_disclosure('vi', app),website_disclosure('en', app))
    body += section('12. Thay đổi chính sách','12. Policy updates',paragraph('Chính sách có thể được cập nhật để phản ánh các thay đổi trong ứng dụng hoặc cách xử lý dữ liệu. Phiên bản mới được công bố tại trang này và ngày hiệu lực sẽ được điều chỉnh khi có thay đổi.'),paragraph('We may update this policy to reflect changes to the app or its data practices. The updated version will be published on this page, with a revised effective date when changes are made.'))
    email_link = f'<p>Email: <a href="mailto:{e(contact)}">{e(contact)}</a></p>'
    body += section('13. Liên hệ','13. Contact',paragraph(f'Nhà phát triển: {publisher}') + email_link,paragraph(f'Developer: {publisher}') + email_link)
    body += '</main>'+footer('../')
    (ROOT / 'apps' / f'{slug}.html').write_text(body,encoding='utf-8')

home = header('', 'Chính sách quyền riêng tư | Privacy Center', 'Privacy Center | Privacy Policies')
home += f'''<main class="wrap"><div class="hero"><div class="eyebrow">{localized('Minh bạch & bảo vệ dữ liệu','Transparency & data protection')}</div><h1>{localized('Quyền riêng tư của bạn rất quan trọng.','Your privacy matters.')}</h1><p class="lead">{localized('Tại đây bạn có thể tìm hiểu cách từng ứng dụng của chúng tôi truy cập, sử dụng, lưu giữ và bảo vệ dữ liệu. Mỗi ứng dụng có chính sách riêng và được cập nhật khi cần thiết.','Learn how each of our apps accesses, uses, retains, and protects data. Each app has its own privacy policy, updated as needed.')}</p><p class="meta">{localized('Nhà phát triển','Developer')}: {e(publisher)} · {localized('Cập nhật','Updated')}: {e(max([date] + [a.get('effective_date', date) for a in config['apps']]))}</p></div><div class="section"><h2>{localized('Ứng dụng & chính sách','Apps & privacy policies')}</h2><div class="grid">{''.join(cards)}</div></div><div class="section"><section class="panel"><h2>{localized('Thông tin chung','General information')}</h2><p>{localized('Các chính sách bên trên áp dụng riêng cho từng ứng dụng. Vui lòng chọn ứng dụng bạn đang sử dụng để xem cách xử lý dữ liệu tương ứng.','The policies above apply to individual apps. Select your app to review its specific data practices.')}</p><p>{localized('Mọi câu hỏi về quyền riêng tư có thể gửi đến','For privacy questions, contact')} <a href="mailto:{e(contact)}">{e(contact)}</a>.</p></section>'''
home += section('Website chính sách và GitHub Pages','Policy website and GitHub Pages',website_disclosure('vi'),website_disclosure('en'))
home += '</div></main>'+footer('')
(ROOT / 'index.html').write_text(home,encoding='utf-8')
print(f"Generated home page and {len(cards)} app policy page(s).")
