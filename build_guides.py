"""Build the local bilingual SysAdmin Toolkit manual without changing other apps."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'data/sysadmin-toolkit-guides.json').read_text())
OUT = ROOT / 'guides/sysadmin-toolkit'
EDITION, UPDATED = DATA['edition'], DATA['updated']
UPDATED_VI = '/'.join(reversed(UPDATED.split('-')))
OUT.mkdir(parents=True, exist_ok=True)


def e(value):
    return html.escape(str(value), quote=True)


def t(vi, en):
    return f'<span data-lang="vi" lang="vi">{e(vi)}</span><span data-lang="en" lang="en">{e(en)}</span>'


def pair(value):
    return t(value['vi'], value['en'])


def link(item):
    return f'<a href="{e(item["id"])}.html">{pair(item["title"])}</a>'


def shell(title, content, active=''):
    nav = ''.join(f'<li>{link(item)}</li>' for item in DATA['pages'] if item['category'] == 'shared')
    return f'''<!doctype html>
<html lang="vi" data-current-lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="title-vi" content="{e(title['vi'])} | SysAdmin Toolkit"><meta name="title-en" content="{e(title['en'])} | SysAdmin Toolkit">
<meta name="description" content="Bilingual user manual for SysAdmin Toolkit: local tools, reviewed network actions, remote clients, NFC, QR/barcode scanning and LED panels.">
<title>{e(title['vi'])} | SysAdmin Toolkit</title><link rel="stylesheet" href="../../assets/style.css"><link rel="stylesheet" href="../../assets/sysadmin-toolkit/guide.css">
<script defer src="../../assets/sysadmin-toolkit/guide.js"></script></head><body class="manual">
<a class="skip" href="#content">{t('Đến nội dung','Skip to content')}</a>
<header class="manual-top"><div class="manual-wrap top-row"><a class="manual-brand" href="index.html">SysAdmin Toolkit <span>{t('Hướng dẫn sử dụng','User guide')}</span></a>
<nav class="manual-language" aria-label="Language"><button type="button" data-set-lang="vi" aria-pressed="true">VI</button><button type="button" data-set-lang="en" aria-pressed="false">EN</button></nav></div></header>
<div class="manual-wrap manual-layout"><aside class="manual-sidebar"><nav aria-label="Guide"><a class="contents-link" href="index.html">{t('Mục lục hướng dẫn','Guide contents')}</a><ul>{nav}</ul><a href="../../apps/sysadmin-toolkit.html">{t('Chính sách quyền riêng tư','Privacy policy')}</a><a href="../../index.html">Privacy Center</a></nav></aside>
<main id="content" class="manual-content"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="index.html">{t('Hướng dẫn','User guide')}</a><span aria-hidden="true"> / </span>{pair(title)}</nav>{content}</main></div>
<footer class="manual-footer manual-wrap"><p>SysAdmin Toolkit · {t(f'Hướng dẫn bản {EDITION} · Cập nhật {UPDATED_VI}',f'Guide edition {EDITION} · Updated {UPDATED}')}</p><p><a href="../../apps/sysadmin-toolkit.html">{t('Quyền riêng tư','Privacy')}</a> · <a href="index.html">{t('Mục lục','Contents')}</a></p></footer></body></html>'''


def section(anchor, vi, en, body):
    return f'<section id="{anchor}" class="guide-section"><h2>{t(vi,en)}</h2>{body}</section>'


for item in DATA['pages']:
    content = f'<header class="guide-heading"><p class="guide-kicker">{pair(DATA["categories"][item["category"]])}</p><h1>{pair(item["title"])}</h1><p class="guide-lead">{pair(item["purpose"])}</p></header>'
    content += '<nav class="section-links" aria-label="On this page">' + ''.join(f'<a href="#{a}">{t(v,n)}</a>' for a,v,n in [('before','Chuẩn bị','Before you start'),('steps','Thao tác','Steps'),('results','Đọc kết quả','Read results'),('troubleshooting','Xử lý lỗi','Troubleshooting'),('cleanup','Kết thúc','Finish')]) + '</nav>'
    content += section('before','Chuẩn bị','Before you start','<ul>'+''.join(f'<li>{pair(x)}</li>' for x in item['before'])+'</ul>')
    content += section('steps','Các bước thực hiện','Step by step','<ol class="steps">'+''.join(f'<li id="step-{i}">{pair(x)}</li>' for i,x in enumerate(item['steps'],1))+'</ol>')
    if item.get('screenshots'):
        figures = ''
        for shot in item['screenshots']:
            figures += f'<figure data-lang="{shot["locale"]}"><a class="image-link" href="../../{e(shot["path"])}" target="_blank" rel="noopener"><img src="../../{e(shot["path"])}" width="{shot.get('width', 1080)}" height="{shot.get('height', 2340)}" loading="lazy" alt="{e(shot["alt"])}"></a><figcaption>{e(shot["caption"])}</figcaption></figure>'
        content += section('screenshots','Ảnh từ điện thoại thật','Phone screenshots', '<p>'+t('Chạm ảnh để xem kích thước đầy đủ. Ảnh chụp từ ứng dụng trên điện thoại; nhãn và bố cục có thể thay đổi theo phiên bản.','Open an image to view it at full size. Captured from the app on a phone; labels and layout may change between versions.')+'</p><div class="screenshots">'+figures+'</div>')
    content += section('results','Đọc và hiểu kết quả','Read and interpret results',''.join(f'<p>{pair(x)}</p>' for x in item['results']))
    content += section('troubleshooting','Khi có lỗi','Troubleshooting','<ul>'+''.join(f'<li>{pair(x)}</li>' for x in item['troubleshooting'])+'</ul>')
    content += section('cleanup','Dừng, dọn dẹp và bảo vệ dữ liệu','Stop, clean up and protect data',''.join(f'<p>{pair(x)}</p>' for x in item['cleanup']))
    related = [x for x in DATA['pages'] if x['id'] in item.get('related',[])]
    content += section('related','Hướng dẫn liên quan','Related guides','<ul>'+''.join(f'<li>{link(x)}</li>' for x in related)+'</ul>')
    (OUT / (item['id']+'.html')).write_text(shell(item['title'],content,item['id']))

intro = '<header class="guide-heading guide-home"><p class="guide-kicker">ANDROID · EN / VI</p><h1>'+t('Làm chủ công cụ. Hiểu đúng kết quả.','Use the tools. Understand the results.')+'</h1><p class="guide-lead">'+t('Hướng dẫn SysAdmin Toolkit: từ tính toán offline đến kết nối máy chủ, chẩn đoán mạng, thẻ NFC, quét mã QR/mã vạch và bảng LED. Chọn công việc bạn muốn thực hiện để xem từng bước.','The SysAdmin Toolkit manual: from offline calculations to server sessions, network diagnostics, NFC cards, QR/barcode scanning and LED panels. Choose a task for step-by-step instructions.')+'</p><a class="primary-link" href="overview.html">'+t('Bắt đầu sử dụng','Get started')+'</a> <a class="secondary-link" href="../../apps/sysadmin-toolkit.html">'+t('Chính sách quyền riêng tư','Privacy policy')+'</a></header>'
titles = {item['id']: item for item in DATA['pages']}
intro += section('whats-new','Có gì mới','What’s new','<ul>'+''.join(f'<li><strong>{e(n["version"])}</strong> · {link(titles[n["page"]])}: {pair(n)}</li>' for n in DATA['whats_new'])+'</ul>')
intro += section('quick-start','Bắt đầu trong vài phút','Quick start','<ol class="steps">'+''.join('<li>'+t(v,n)+'</li>' for v,n in [
('Mở ứng dụng. Vào Cài đặt để chọn Tiếng Việt, English hoặc ngôn ngữ hệ thống.','Open the app. In Settings, choose Vietnamese, English or the system language.'),
('Chọn Công cụ, tìm tên công cụ rồi nhập dữ liệu. Công cụ offline không cần kết nối mạng.','Open Tools, search for a tool and enter your data. Offline tools need no network connection.'),
('Với công cụ mạng, chỉ dùng máy chủ được phép kiểm tra. Xem đích, cổng, phương thức và giới hạn trước khi bấm Bắt đầu.','For network tools, use only authorized targets. Review destination, port, method and limits before Start.'),
('Đọc giới hạn kết quả trong từng hướng dẫn. Dừng hoặc Ngắt kết nối khi xong; chỉ sao chép hoặc xuất dữ liệu sau khi kiểm tra.','Read each guide’s result limitations. Stop or Disconnect when finished; review data before copying or exporting.')])+'</ol>')
intro += '<div class="manual-note">'+t('Hướng dẫn bao quát bản đầy đủ. Khả năng hoạt động còn phụ thuộc phiên bản ứng dụng, Android, máy chủ và phần cứng. Hầu hết trang công cụ có ảnh chụp màn hình từ điện thoại ở mục “Ảnh từ điện thoại thật”, ngay sau các bước thực hiện.','This manual covers the full build. Availability depends on app version, Android, servers and hardware. Most tool pages show phone screenshots in “Phone screenshots”, right after the steps.')+'</div>'
intro += '<div class="guide-search"><label for="guide-search">'+t('Tìm công cụ hoặc công việc','Find a tool or task')+'</label><input id="guide-search" type="search" autocomplete="off" placeholder="SSH, DNS, NFC, QR, LED, hash…"><p id="search-status" role="status"></p></div>'
for category,titles in DATA['categories'].items():
    cards=''
    for item in DATA['pages']:
        if item['category']!=category: continue
        search=' '.join([item['title']['vi'],item['title']['en'],item['id'],item['purpose']['vi'],item['purpose']['en']])
        cards+=f'<article class="guide-card" data-search="{e(search)}"><h3>{link(item)}</h3><p>{pair(item["purpose"])}</p></article>'
    intro+=f'<section class="tool-group" id="{category}"><h2>{pair(titles)}</h2><div class="guide-grid">{cards}</div></section>'
intro+=section('safety','Sử dụng an toàn','Use safely','<p>'+t('Không chia sẻ PIN, mật khẩu, khóa thẻ hoặc token. Tệp xuất có thể chứa dữ liệu riêng tư. Chức năng điều khiển từ xa, HTTP ghi dữ liệu và NFC ghi thẻ có thể thay đổi hệ thống đích; chỉ thao tác khi được phép.','Never share PINs, passwords, card keys or tokens. Exported files can contain private data. Remote control, mutating HTTP methods and NFC writes can change a target; use them only with authorization.')+'</p><p>'+t('Mở hướng dẫn này bằng trình duyệt là một truy cập website riêng. Công cụ offline vẫn hoạt động khi không mở website.','Opening this guide in a browser is a separate website visit. Offline tools continue to work without opening the website.')+'</p>')
(OUT/'index.html').write_text(shell({'vi':'Hướng dẫn sử dụng','en':'User guide'},intro))
print(f'Generated guide index and {len(DATA["pages"])} bilingual guide pages.')
