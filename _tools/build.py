# _tools/build.py
# サイトのページを作り直す。使い方（サイトのフォルダで）: python _tools/build.py
#   ・記事のページ（tips / score / topics / shiritori / play / faq）を、_tools/pages.py の本文から作る
#   ・全部のページに、同じメニュー（上）とフッター（下）を入れる
#   ・sitemap.xml を作り直す
# お題ずかんの絵（zukan/*.webp）と zukan.json は、ゲームの tools/export_samples.html から作る。
import io, os, re, json, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://orjapps.github.io/'
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSdoDX-C9-cuBf2ws50zi2YX8eZsr9hhxAOd-TfZ71J2UISrbg/viewform'
rd = lambda p: io.open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s): io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n').write(s)

NAV = [('./', 'トップ'), ('guide.html', '遊び方'), ('play.html', '場面別のはじめ方'), ('tips.html', 'コツ'), ('score.html', '採点'),
       ('topics.html', 'お題ずかん'), ('shiritori.html', '絵しりとり'), ('faq.html', 'よくある質問')]
def nav(cur):
    items = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == cur else '', t) for h, t in NAV)
    return '<!--nav--><nav class="nav" aria-label="サイトのメニュー">%s</nav><!--/nav-->' % items
FOOT = '''<footer>
    <a href="./">トップ</a>　|　<a href="guide.html">遊び方</a>　|　<a href="play.html">場面別のはじめ方</a>　|　<a href="tips.html">コツ</a>　|　<a href="score.html">採点</a>　|　<a href="topics.html">お題ずかん</a>　|　<a href="shiritori.html">絵しりとり</a>　|　<a href="faq.html">よくある質問</a><br>
    <a href="changelog.html">更新履歴</a>　|　<a href="about.html">運営者情報</a>　|　<a href="%s" target="_blank" rel="noopener noreferrer">お問い合わせ</a>　|　<a href="privacy.html">プライバシーポリシー</a>　|　<a href="https://x.com/BG_boldgenesis" target="_blank" rel="noopener noreferrer">X（BG）</a><br>
    &copy; 2026 BG All Rights Reserved.
  </footer>''' % FORM
EXTRA = '''    /* extra：メニュー、記事、お題ずかん（_tools/build.py が入れる） */
    .nav { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; padding: 10px 8px; background: #0b1238; border-bottom: 4px solid var(--ink); }
    .nav a { background: #fff; color: var(--ink); font-weight: 700; font-size: 14px; text-decoration: none; padding: 2px 12px; border: 3px solid var(--ink); border-radius: 999px; }
    .nav a[aria-current] { background: var(--gold); }
    .crumb, .updated { font-size: 13px; color: #cfd6f6; margin: 0; }
    .updated { text-align: center; }
    .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; margin: 12px 0; }
    .cards .box { margin: 0; text-decoration: none; display: block; }
    .cards .box h3 { color: #0068b7; text-decoration: underline; }
    .zukan { display: grid; grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); gap: 8px; list-style: none; padding: 0; margin: 10px 0 18px; }
    .zukan li { background: #fff; color: var(--ink); border: 3px solid var(--ink); border-radius: 12px; text-align: center; font-size: 13px; font-weight: 700; line-height: 1.4; padding: 4px 4px 6px; }
    .zukan img { display: block; width: 100%; height: auto; border-radius: 8px; }
    .words { display: flex; flex-wrap: wrap; gap: 6px; list-style: none; padding: 0; margin: 8px 0; }
    .words li { background: #fff; color: var(--ink); font-size: 14px; font-weight: 700; padding: 0 10px; border: 3px solid var(--ink); border-radius: 999px; }
    .tblwrap { overflow-x: auto; margin: 12px 0; }
    .tbl { width: 100%; border-collapse: collapse; background: #fff; color: var(--ink); font-size: 15px; }
    .tbl th, .tbl td { border: 3px solid var(--ink); padding: 4px 8px; text-align: center; }
    .tbl th { background: var(--gold); }
    .tbl td:first-child, .tbl th:first-child { text-align: left; }
    h3.sub { font-size: 18px; margin: 20px 0 4px; }
    footer a { white-space: nowrap; } /* リンクの文字が、語の途中で折り返さないように */
'''

def frame(page_html, cur):
    """メニュー・フッター・追加のスタイルを入れる（何回やっても同じ結果になる）"""
    s = page_html
    if '/* extra：' in s: s = re.sub(r'    /\* extra：[\s\S]*?(?=  </style>)', EXTRA, s, count=1)
    else: s = s.replace('  </style>', EXTRA + '  </style>', 1)
    s = re.sub(r'\s*<!--nav-->[\s\S]*?<!--/nav-->', '', s)
    s = s.replace('<body>', '<body>\n  ' + nav(cur), 1)
    s = re.sub(r'<footer>[\s\S]*?</footer>', lambda m: FOOT, s, count=1)
    return s

def new_page(file, title, desc, body, extra_head=''):
    s = rd('privacy.html')
    full = title + '｜お絵かき合体'
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % full, s, count=1)
    s = re.sub(r'<meta name="description" content=".*?">', lambda m: '<meta name="description" content="%s">' % desc, s, count=1)
    s = re.sub(r'<link rel="canonical" href=".*?">', lambda m: '<link rel="canonical" href="%s%s">' % (SITE, file), s, count=1)
    s = re.sub(r'<meta property="og:title" content=".*?">', lambda m: '<meta property="og:title" content="%s">' % full, s, count=1)
    s = re.sub(r'<meta property="og:description" content=".*?">', lambda m: '<meta property="og:description" content="%s">' % desc, s, count=1)
    if extra_head: s = s.replace('</head>', extra_head + '\n</head>', 1)
    s = re.sub(r'<main>[\s\S]*?</main>', lambda m: '<main>\n' + body + '\n  </main>', s, count=1)
    wr(file, frame(s, file))

if __name__ == '__main__':
    import pages
    made = pages.build(new_page, json.load(io.open(os.path.join(ROOT, '_tools', 'zukan.json'), encoding='utf-8')))
    for f in ['index.html', 'guide.html', 'about.html', 'changelog.html', 'privacy.html']:
        wr(f, frame(rd(f), './' if f == 'index.html' else f))
    today = datetime.date.today().isoformat()
    GAME_DATE = '2026-12-16'  # ゲーム本体（oekaki-gattai/）を最後に変えた日。ゲームを変えたら、ここも直す
    urls = ['', 'guide.html', 'play.html', 'tips.html', 'score.html', 'topics.html', 'shiritori.html', 'faq.html', 'oekaki-gattai/', 'changelog.html', 'about.html', 'privacy.html',
            # 同じサイトにある別のゲーム（nagisa-no-bouken）のページ（消さないように、ここに入れておく）
            'nagisa-no-bouken/', 'nagisa-no-bouken/guide.html', 'nagisa-no-bouken/changelog.html', 'nagisa-no-bouken/about.html', 'nagisa-no-bouken/privacy.html']
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
       + ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, u, GAME_DATE if u == 'oekaki-gattai/' else today) for u in urls) + '</urlset>\n')
    print('made', made, 'sitemap', len(urls))
