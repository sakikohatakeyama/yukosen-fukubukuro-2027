# 楽天用 index.html から 自社用 jisha.html を作る（福袋スペシャル入り）
# 使い方: python3 tools/make_jisha.py   （index.html を直したら毎回実行）
import re, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root, 'index.html'), encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n >= count, f'not found ({n}): {old[:60]}'
    s = s.replace(old, new) if count == 0 or n == count else s.replace(old, new, count)

# --- 自社のURL（決まったらここを書き換える） ---
JISHA_TOP = '#'
URL = {'gold': '#', 'silver': '#', 'bronze': '#', 'special': '#'}

# 楽天のショップメニュー（会社概要など）は自社版では外す
s = re.sub(r'<!--RAKUTEN-NAV-->.*?<!--/RAKUTEN-NAV-->\n', '', s, flags=re.S)

# 「お支払い方法について」は自社版だけに入れる（自社サイトの支払い方法）
rep('  <div class="nbox"><h3>年末年始休業について</h3>', '  <div class="nbox"><h3>お支払い方法について</h3><div class="bd">クレジットカード決済、Amazon Pay、代金引換、コンビニ後払い（SCORE）からお選びいただけます。</div></div>\n  <div class="nbox"><h3>年末年始休業について</h3>')

# 楽天リンク → 自社リンク
s = s.replace('https://www.rakuten.co.jp/danjiki-dojo/', JISHA_TOP)
s = s.replace('https://item.rakuten.co.jp/danjiki-dojo/2021f_3/', URL['gold'])
s = s.replace('https://item.rakuten.co.jp/danjiki-dojo/2021f_2/', URL['silver'])
s = s.replace('https://item.rakuten.co.jp/danjiki-dojo/2021f_1/', URL['bronze'])
assert 'rakuten' not in s

rep('<title>優光泉 福袋2027</title>', '<title>優光泉 福袋2027（自社）</title>')
# 3つ → 4つ
s = s.replace('3つの福袋 中身くらべ', '4つの福袋 中身くらべ').replace('中身が見える3つの福袋', '中身が見える4つの福袋').replace('福袋は3種類', '福袋は4種類')
# メニューにスペシャル
s = s.replace('<li><a href="#bronze">福袋ブロンズ</a></li>', '<li><a href="#bronze">福袋ブロンズ</a></li><li><a href="#special">福袋スペシャル</a></li>')
# バッジ
rep('<b class="num">39<i>%</i></b>', '<b class="num">48<i>%</i></b>')
# FV価格に4つ目
rep('<a href="#bronze"><span>ブロンズ</span><b class="num">10<span class="cm">,</span>800<small>円</small></b></a>',
    '<a href="#bronze"><span>ブロンズ</span><b class="num">10<span class="cm">,</span>800<small>円</small></b></a>\n        <a href="#special"><span>スペシャル</span><b class="num">5<span class="cm">,</span>000<small>円</small></b></a>')

# ラインナップタイル（上：ページ内 / 下：商品ページ）
TH = '<div class="ph ph-sp"><span>福袋<br>スペシャル</span><small>画像準備中</small></div>'
tile = lambda href: f'<a class="ltile" href="{href}">{TH}<p class="lt-nm">福袋スペシャル</p><p class="lt-pr"><span class="num">5<span class="cm">,</span>000</span>円<small>(税込)</small></p><p class="lt-n">5点入り</p></a>'
s = re.sub(r'(<a class="ltile" href="#bronze">.*?</a>)', lambda m: m.group(1) + '\n    ' + tile('#special'), s, count=1)
s = re.sub(r'(<a class="ltile" href="' + re.escape(URL['bronze']) + r'"><div class="ph"><img src="img/thumb_bronze.jpg[^"]*".*?</a>)', lambda m: m.group(1) + '\n    ' + tile(URL['special']), s, count=1)
assert s.count('福袋スペシャル</p>') == 2

# 中身くらべ表：列追加
rep('<th class="h-b">ブロンズ</th></tr>', '<th class="h-b">ブロンズ</th><th class="h-sp">スペシャル</th></tr>')
SP = {'優光泉 600ml<small>ボトル</small>': '<td class="o"><b class="num">1</b>本</td>',
      'ポケット優光泉<small>15包入り</small>': '<td class="o"><b class="num">1</b>箱</td>',
      '酵素ゼリー<small>6包入り</small>': '<td class="o"><b class="num">1</b>袋</td>'}
def addcol(m):
    row = m.group(0)
    if 'class="sum"' in row:
        return row.replace('</tr>', '<td><span class="was">9,696円</span><b class="num">5<span class="cm">,</span>000</b>円</td></tr>')
    if '>おトク<' in row:
        return row.replace('</tr>', '<td><b class="num">48</b>%<small>OFF</small></td></tr>')
    if '>総商品数<' in row:
        return row.replace('</tr>', '<td><b class="num">5</b>点</td></tr>')
    for k, v in SP.items():
        if '<span class="cnm">' + k in row:
            return row.replace('</tr>', v + '</tr>')
    return row.replace('</tr>', '<td class="x">—</td></tr>')
cmp = re.search(r'<div class="cmp" id="cmp">.*?</tbody>', s, flags=re.S)
body = re.sub(r'        <tr[^\n]*</tr>', addcol, cmp.group(0))
extra = ('        <tr><th><div class="cth"><span class="cimg"></span><span class="cnm">クーポン<small>次回10%OFF</small></span></div></th><td class="x">—</td><td class="x">—</td><td class="x">—</td><td class="o"><b class="num">1</b>枚</td></tr>\n'
         '        <tr><th><div class="cth"><span class="cimg"></span><span class="cnm">ポイントシール</span></div></th><td class="x">—</td><td class="x">—</td><td class="x">—</td><td class="o"><b class="num">1</b>枚</td></tr>\n')
body = body.replace('        <tr class="sum">', extra + '        <tr class="sum">', 1)
s = s.replace(cmp.group(0), body)

# スペシャルのセクション
SEC = f'''<!-- SPECIAL -->
<section class="bag" id="special">
  <div class="bag-hd"><p>公式ショップ限定</p><h2>福袋スペシャル</h2></div>
  <div class="bag-card">
    <p class="bag-lead">優光泉をはじめて試したい方に<br>ぴったりのお手軽福袋！</p>
    <div class="bag-photo"><div class="ph-sp ph-sp-l"><span>福袋スペシャル</span><small>画像準備中</small></div></div>
  </div>
  <a class="cta" href="{URL['special']}">福袋スペシャルを購入する</a>
  <div class="contents">
    <p class="contents-hd">気になるセットの内容は？<span>全<b class="num">5</b>点</span></p>
    <ul class="items">
      <li class="it tall">
        <div class="it-ph"><img src="img/item/bottle_aji.jpg?v=hq" alt="優光泉 600mlボトル" loading="lazy"><span class="it-aji">味が選べる</span><span class="it-q">×<b class="num">1</b>本</span></div>
        <h4>優光泉 600ml<small>ボトル</small></h4>
        <p>まろやかな甘さが人気。フルーツや野菜本来の甘味を生かした素朴な味のロングセラーです。</p>
        <button type="button" class="it-more">アイテムの詳細</button>
      </li>
      <li class="it">
        <div class="it-ph"><img src="img/item/pocket.jpg?v=hq" alt="ポケット優光泉15包入り" loading="lazy"><span class="it-aji">味が選べる</span><span class="it-q">×<b class="num">1</b>箱</span></div>
        <h4>ポケット優光泉<small>15包入り</small></h4>
        <p>1回に飲む量がわかりやすい個包装タイプ。会社や旅行にも持ち歩きやすい！</p>
        <button type="button" class="it-more">アイテムの詳細</button>
      </li>
      <li class="it">
        <div class="it-ph"><img src="img/item/jelly6.jpg?v=hq2" alt="酵素ゼリー6包入り" loading="lazy"><span class="it-aji ora">置き換えに</span><span class="it-q">×<b class="num">1</b>袋</span></div>
        <h4>酵素ゼリー<small>6包入り</small></h4>
        <p>1包ずつ食べきりやすい個包装の酵素ゼリー。食事の置き換えやおやつにぴったりです。</p>
        <button type="button" class="it-more">アイテムの詳細</button>
      </li>
      <li class="it">
        <div class="it-ph"><span class="it-tbd">画像準備中</span><span class="it-q">×<b class="num">1</b>枚</span></div>
        <h4>クーポン<small>次回10%OFF</small></h4>
        <p>次回のお買い物で使える10%OFFクーポンです。</p>
        <button type="button" class="it-more">アイテムの詳細</button>
      </li>
      <li class="it">
        <div class="it-ph"><span class="it-tbd">画像準備中</span><span class="it-q">×<b class="num">1</b>枚</span></div>
        <h4>ポイントシール</h4>
        <p>※内容は準備中です。</p>
        <button type="button" class="it-more">アイテムの詳細</button>
      </li>
    </ul>
  </div>
  <a class="cta cta2" href="{URL['special']}">福袋スペシャルはこちら</a>
</section>

<!-- VOICE -->'''
rep('<!-- VOICE -->', SEC)

# CSS
CSS = '''
/* ---------- 自社用：スペシャル ---------- */
#special{background:linear-gradient(135deg,#fde4dc 0%,#f2ad9f 22%,#fde8e1 45%,#eb9b8b 70%,#fbd6cc 100%);--b1:#d23a2b;--b2:#a3170f;--bs:#6f0d07}
.spmenu li a[href="#special"],.side-menu li a[href="#special"]{--mc:#c42a1f;--mb:#fde4dc;color:var(--mc);padding-left:16px}
.spmenu li a[href="#special"]::before,.side-menu li a[href="#special"]::before{content:"";position:absolute;left:4px;top:50%;width:7px;height:7px;margin-top:-3.5px;border-radius:50%;background:var(--mc)}
.spmenu li a[href="#special"]::after,.side-menu li a[href="#special"]::after{border-color:var(--mc)}
.cmp .h-sp{background:linear-gradient(180deg,#e0493a,#a3170f)}
.cmp thead th{font-size:11px;letter-spacing:0}
.cmp thead th:first-child{width:36%}
.cmp .cnm{font-size:12px;white-space:normal}
.cmp .cimg{flex-basis:24px}.cmp .cimg img{max-width:24px;max-height:32px}
.cmp td.o{font-size:11px}.cmp td.o b{font-size:17px}
.cmp tr.sum td{font-size:10px}.cmp tr.sum td b{display:block;font-size:13px}
.cmp-wrap .cmp thead th{font-size:11px;letter-spacing:0;padding:4px 1px}
.cmp-wrap .cmp thead th:first-child{width:36%}
.cmp-wrap .cimg{flex-basis:24px;height:28px}.cmp-wrap .cimg img{max-width:24px;max-height:28px}
.cmp-wrap .cnm{font-size:11.5px}
.cmp-wrap .cmp td.o b{font-size:16px}
.cmp-wrap .cmp tr.sum td{font-size:9.5px}
.cmp-wrap .cmp tr.cnt td b{font-size:15px}
.fv-prices{grid-template-columns:repeat(4,1fr);gap:1.2cqw}
.fv-prices b{font-size:5cqw}
.fv-prices span{font-size:2.7cqw}
.ltiles{grid-template-columns:repeat(2,1fr);gap:10px}
.ph-sp{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;background:radial-gradient(circle at 50% 40%,#e4251a,#a3170f);color:#fff;text-align:center}
.ph-sp span{font-weight:900;font-size:17px;line-height:1.3;letter-spacing:.06em}
.ph-sp small{font-size:11px;opacity:.8}
.ph-sp-l{aspect-ratio:1/1}
.ph-sp-l span{font-size:30px}
</style>'''
idx = s.rfind('</style>', 0, s.find('</head>'))
s = s[:idx] + CSS + s[idx + len('</style>'):]

open(os.path.join(root, 'jisha.html'), 'w', encoding='utf-8').write(s)
print('jisha.html written')
