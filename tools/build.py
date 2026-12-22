#!/usr/bin/env python3
"""src/index.html から、章・記事ごとのページを作る。

使い方（リポジトリの一番上で）:  python3 tools/build.py
- 編集するのは src/index.html だけ。出力の index.html や ch1/index.html は直接いじらない。
- 新しいページを足すときは、src/index.html に <section class="view ..." id="v-XXX" hidden> を足し、
  下の PAGES に1行足す（JS の CH / MORE にも足す）。
"""
import html, json, re, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://ponkichi-nande.github.io/'
NAME = 'その行動、なんで？'

# id: (検索結果に出るタイトル, 説明文, サイト内検索での見出し)
PAGES = {
    'top': (None, None, None),
    'ch1': ('公園から帰らない・泣いて動かない子ども｜なんで帰れないの？',
            '公園から帰らない、泣いて動かない。子どもの行動が「続く」か「減る」かは、行動のすぐ後に何が起きたかで決まります。ぽんくんの物語で、行動の見方の第一歩を紹介します。',
            '第1章 なんで帰れないの？'),
    'ch2': ('子どもの困った行動は「きっかけ・行動・その後」で見る',
            '困った場面を「きっかけ・行動・その後」の3つに分けると、行動が続く理由が見えてきます。書き出すコツと、その後を変えると行動が変わる体験コーナーつき。',
            '第2章 その前と後に、何があった？'),
    'ch3': ('泣く・癇癪の理由は4つ（ほしい・注目・逃げたい・感覚）',
            '同じ「泣く」でも理由はさまざま。子どもの困った行動の裏にある4つの理由（ほしい・注目・逃げたい・感覚）の見分け方を、クイズで確かめながら学べます。',
            '第3章 泣く・癇癪には、どんな理由がある？'),
    'ch4': ('癇癪・イヤイヤへの関わり方｜理由に合わせて変える',
            '叱るより、同じ願いをかなえる「いい方法」を教える。癇癪やイヤイヤへの関わり方を、4つの理由ごとに紹介します。きっかけを変える工夫も。',
            '第4章 じゃあ、どう関わればいい？'),
    'ch5': ('子どもの行動で悩んだら：本・記事・相談先',
            'もっと知りたくなったときの本や記事、子育てや発達の相談先、ペアレント・プログラムなどを紹介します。',
            '第5章 もっと知りたくなったら？'),
    'yougo': ('用語集：応用行動分析（ABA）のことば',
              '強化・強化子・消去・代わりの行動など、応用行動分析（ABA）の用語を、子どもの例といっしょにやさしく説明します。',
              None),
    'more-kiroku': ('子どもの行動を記録してみよう（ABC記録）',
                    '困った行動を「きっかけ・行動・その後」で記録すると、理由が見えてきます。続けやすい記録のしかたを紹介します。',
                    'もっと知りたい人へ：記録してみよう'),
    'more-rekishi': ('応用行動分析（ABA）ってどこから来たの？',
                     '応用行動分析（ABA）の成り立ちを、短くやさしく紹介します。',
                     'もっと知りたい人へ：応用行動分析ってどこから来たの？'),
    'more-hoshii': ('「買って！」と泣く・おもちゃを取る理由｜「ほしい」から起きる行動',
                    '「買って！」と泣く、おもちゃを取る。理由が「ほしい」のときの見分け方と関わり方を、よくある場面のイラストとクイズでやさしく紹介します。',
                    'もっと知りたい人へ：「ほしい」から起きる行動'),
    'more-chumoku': ('わざと大きな声・ふざけるのはなぜ？｜「注目」から起きる行動',
                     'わざと大きな声を出す、ふざける、叱るともっとやる。理由が「注目」のときの見分け方と関わり方を、イラストとクイズでやさしく紹介します。',
                     'もっと知りたい人へ：「注目」から起きる行動'),
    'more-nigetai': ('片付けない・歯みがきをいやがる理由｜「逃げたい」から起きる行動',
                     '片付けない、着替えや歯みがきをいやがる。理由が「逃げたい」のときの見分け方と関わり方を、イラストとクイズでやさしく紹介します。',
                     'もっと知りたい人へ：「逃げたい」から起きる行動'),
    'more-kankaku': ('指しゃぶり・くるくる回る・跳びはねる理由｜「感覚」から起きる行動',
                     '指しゃぶり、くるくる回る、跳びはねる。理由が「感覚」のときの見分け方と、やめさせるより別の遊びにかえる関わり方をやさしく紹介します。',
                     'もっと知りたい人へ：「感覚」から起きる行動'),
    'scene-aruku': ('「歩きたくない！」と泣く・道で座り込む子どもの理由と関わり方',
                    '抱っこから下ろすと「歩きたくない！」と泣く、道で座り込む。考えられる理由の見分け方と、前もってできること、その場での関わり方をイラストで紹介します。',
                    '場面から考える：「歩きたくない！」'),
    'scene-kigae': ('朝、着替えない・服を全部「イヤ」と言う子どもの理由と関わり方',
        '朝の着替えが進まない、服を何枚出しても「イヤ」。考えられる理由の見分け方と、前の日からできること、その場での関わり方をイラストで紹介します。',
        '場面から考える：「この服、イヤ！」'),
    'scene-iranai': ('「もういらない」と言ったのに片付けると「食べる！」と泣く理由',
        '「もういらない」と言うので片付けたら「食べる！」と大泣き。考えられる理由の見分け方と、食事の前にできること、その場での関わり方を紹介します。',
        '場面から考える：「もういらない」…「食べる！」'),
    'scene-neenee': ('大人が話していると「ねえねえ！」と割りこむ子どもの理由と関わり方',
        'パパとママが話し始めると「ねえねえ！」。大人の会話に割りこむ理由の見分け方と、話す前にできること、その場での関わり方をイラストで紹介します。',
        '場面から考える：「ねえねえ！ねえねえ！」'),
    'scene-nenai': ('寝る前に走り回る・電気を消しても寝ない子どもの理由と関わり方',
        '電気を消すと走り回る、「まだ寝ない！」と言う。寝る前に元気になる理由の見分け方と、ふとんに入る前にできること、その場での関わり方を紹介します。',
        '場面から考える：「まだ寝ない！」'),
    'scene-suwaru': ('すぐ席を立つ・座っていられない子どもの理由と関わり方',
        '外食や食事中に、すぐ席を立つ。「座ってて」と言っても続かない。考えられる理由の見分け方と、出かける前にできること、その場での関わり方をイラストで紹介します。',
        '場面から考える：「座っててね」…すぐ立つ'),
}

src = (ROOT / 'src' / 'index.html').read_text(encoding='utf-8')

# ビューの切り出し
SEC = re.compile(r'<section class="view[^"]*" id="v-([\w-]+)" hidden[^>]*>.*?</section>\n', re.S)
secs = {m.group(1): m for m in SEC.finditer(src)}
for k, m in secs.items():
    assert '<section' not in m.group(0)[8:], k
top_start = src.index('<!-- ========== トップ（目次） ========== -->')
top_end = src.rindex('</div>', 0, src.index('<!-- ========== 第1章')) + len('</div>\n')
assert set(PAGES) == set(secs) | {'top'}, (set(PAGES) ^ (set(secs) | {'top'}))


def text_of(h):
    h = re.sub(r'<(script|style)\b.*?</\1>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(h).replace('\u200b', '')).strip()


search = [{'href': '/' + k + '/', 'title': PAGES[k][2], 'text': text_of(secs[k].group(0))}
          for k in PAGES if k != 'top' and PAGES[k][2]]


def meta_sub(s, pat, val):
    s2, n = re.subn(pat, lambda m: m.group(1) + html.escape(val, quote=True) + m.group(2), s, count=1)
    assert n == 1, pat
    return s2


def build(page):
    s = src
    # ほかのページの中身を取りのぞく（下から順に）
    cut = [(m.start(), m.end()) for k, m in secs.items() if k != page]
    if page != 'top':
        cut.append((top_start, top_end))
    for a, b in sorted(cut, reverse=True):
        s = s[:a] + s[b:]
    if page != 'top':
        s = s.replace(f'id="v-{page}" hidden', f'id="v-{page}"', 1)
        title, desc, _ = PAGES[page]
        url = SITE + page + '/'
        s = meta_sub(s, r'(<title>).*?(</title>)', f'{title}｜{NAME}')
        s = meta_sub(s, r'(<meta name="description" content=").*?(">)', desc)
        s = meta_sub(s, r'(<meta property="og:title" content=").*?(">)', title)
        s = meta_sub(s, r'(<meta property="og:description" content=").*?(">)', desc)
        s = meta_sub(s, r'(<meta property="og:url" content=").*?(">)', url)
        s = meta_sub(s, r'(<link rel="canonical" href=").*?(">)', url)
        s = s.replace('<body class="L3 m-in m-pk m-cards">', f'<body class="L3 m-in m-pk m-cards" data-page="{page}">', 1)
    else:
        data = json.dumps(search, ensure_ascii=False).replace('</', '<\\/')
        s = s.replace('<script src="budoux-ja.js"></script>',
                      f'<script type="application/json" id="searchdata">{data}</script>\n<script src="budoux-ja.js"></script>', 1)
    s = s.replace('<!DOCTYPE html>', '<!DOCTYPE html>\n<!-- このファイルは tools/build.py で作っています。編集は src/index.html へ。 -->', 1)
    out = ROOT / ('index.html' if page == 'top' else f'{page}/index.html')
    out.parent.mkdir(exist_ok=True)
    out.write_text(s, encoding='utf-8')


for p in PAGES:
    build(p)

today = datetime.date.today().isoformat()
urls = [SITE] + [SITE + k + '/' for k in PAGES if k != 'top']
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)
    + '</urlset>\n', encoding='utf-8')
print('built', len(PAGES), 'pages')
