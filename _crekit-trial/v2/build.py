#!/usr/bin/env python3
"""쉐도잉 무료 체험 신청 — 크레킷 v2 (특강 덱 디자인, 2026-12-05 LJ쌤 지시)

섹션마다 HTML 블록 하나 (8개). 버튼은 HTML에 넣지 않는다 — LJ쌤이 크레킷 버튼 블록을 원하는 자리에 끼운다.
  1 첫화면 · 2 공감 · 3 후기 · 4 체험내용 · 5 앱화면 · 6 진행방법 · 7 실제챌린지 · 8 신청
  (8 신청 안의 「무료 체험 바로 시작하기」는 입력칸을 보내는 버튼이라 HTML에 남는다)

고칠 곳 = src/ (base.css 공통 · hero.html · intro.html[섹션 2~7] · form_markup.html). 신청 동작은 ../src/form.js 를 같이 쓴다.
설정값 = ../../trial/trial-config.js 에서 읽음. 덱 사진은 쉐도잉 사이트 images/deck/ 에 올려 둠 (2026-12-05).

  python3 build.py   →  블록1_첫화면.txt … 블록8_신청.txt · 크레킷_붙여넣기.txt(순서 안내) · preview.html
"""
import html
import pathlib
import re

H = pathlib.Path(__file__).resolve().parent
SRC = H / 'src'
CONFIG = (H.parent.parent / 'trial' / 'trial-config.js').read_text(encoding='utf-8')
LIMIT = 60000   # 크레킷 블록은 약 65,000자에서 잘림
FORM_BLOCK = '177dc55f-5b94-45f7-ae21-747b74ee119d'   # /new-page 지금 신청 칸 블록 (살려서 내용만 바꾸면 번호 유지)


def conf(pattern):
    m = re.search(pattern, CONFIG)
    if not m:
        raise SystemExit(f'trial-config.js에서 못 찾음: {pattern}')
    return m.group(1)


VALUES = {
    'FIREBASE_KEY':     conf(r"apiKey:\s*\"([^\"]+)\""),
    'FIREBASE_PROJECT': conf(r"projectId:\s*\"([^\"]+)\""),
    'TRIAL_BASE':       conf(r"const TRIAL_BASE_URL = '([^']+)'"),
    'FULL_APPLY':       conf(r"const FULL_APPLY_URL = '([^']+)'"),
    'LEVEL_TEST':       conf(r"const LEVEL_TEST_URL = '([^']+)'"),
    'SHEET_MIRROR':     conf(r"const SHEET_MIRROR_URL = '([^']+)'"),
    'ACCESS_DAYS':      conf(r"const TRIAL_ACCESS_DAYS = (\d+)"),
    'IMG':              'https://jinlee8381-max.github.io/shadowing-challenge/images',
    'DECKIMG':          'https://jinlee8381-max.github.io/shadowing-challenge/images/deck',
    'LOGO':             'https://lj-boosters.jinlee8381.workers.dev/img/logo.png',
}


def fill(text):
    for k, v in VALUES.items():
        text = text.replace('{{' + k + '}}', v)
    left = re.findall(r'\{\{[A-Z_]+\}\}', text)
    if left:
        raise SystemExit(f'안 채워진 자리: {left}')
    return text


# 블록마다 크레킷이 둘레에 24px 흰 여백을 붙인다 → 섹션 위아래 여백을 줄여 섹션 사이 간격을 원래(약 80px)와 맞춤
SPLIT_PAD = '<style>#hero{padding:16px 0 12px}#why,#proof,#what,#preview,#how,#about,#apply{padding:16px 0}</style>\n'
base = '<style>\n' + (SRC / 'base.css').read_text(encoding='utf-8') + '</style>\n'

# ── 섹션 2~7: intro.html 을 섹션별로 자르고, 그 섹션이 쓰는 스타일만 붙인다 ──
intro = (SRC / 'intro.html').read_text(encoding='utf-8')
css_all = re.search(r'<style>(.*?)</style>', intro, re.S).group(1)
css = {m.group(1): m.group(2) for m in re.finditer(r'/\* ── (\S+)[^\n]*\n(.*?)(?=\n\s*/\* ── |\Z)', css_all, re.S)}
script = re.search(r'<script>.*?</script>', intro, re.S).group(0)
sections = {m.group(1): m.group(0) for m in re.finditer(r'<!-- ═+ [^\n]*-->\s*<section id="(\w+)">.*?</section>', intro, re.S)}
USES = {   # 섹션 → 쓰는 스타일 묶음
    'why': ['WHY'], 'proof': ['PROOF', '액자'], 'what': ['WHAT'],
    'preview': ['액자'], 'how': ['HOW'], 'about': ['ABOUT'],
}
for k, names in USES.items():
    if k not in sections:
        raise SystemExit(f'intro.html에서 섹션 못 찾음: {k}')
    for n in names:
        if n not in css:
            raise SystemExit(f'intro.html에서 스타일 묶음 못 찾음: {n}')


def intro_block(key):
    style = '<style>\n' + '\n'.join(css[n] for n in USES[key]) + '\n</style>\n'
    return base + style + SPLIT_PAD + sections[key] + ('\n' + script if key == 'how' else '') + '\n'


blocks = {
    '블록1_첫화면':     base + (SRC / 'hero.html').read_text(encoding='utf-8') + SPLIT_PAD,
    '블록2_공감':       intro_block('why'),
    '블록3_후기':       intro_block('proof'),
    '블록4_체험내용':   intro_block('what'),
    '블록5_앱화면':     intro_block('preview'),
    '블록6_진행방법':   intro_block('how'),
    '블록7_실제챌린지': intro_block('about'),
    '블록8_신청':       base + (SRC / 'form_markup.html').read_text(encoding='utf-8') + SPLIT_PAD
                        + '\n<script>\n' + (H.parent / 'src' / 'form.js').read_text(encoding='utf-8') + '</script>\n',
}
blocks = {k: fill(v) for k, v in blocks.items()}

# 섹션이 하나도 안 빠졌는지
for sid in ['hero', 'why', 'proof', 'what', 'preview', 'how', 'about', 'apply']:
    n = sum(f'<section id="{sid}">' in c for c in blocks.values())
    if n != 1:
        raise SystemExit(f'섹션 {sid}가 블록 {n}개에 들어감')

# ── 붙여넣기 파일 ──
for old in H.glob('블록*.txt'):
    old.unlink()
for name, code in blocks.items():
    if len(code) > LIMIT:
        raise SystemExit(f'{name} {len(code):,}자 — 크레킷 한도에 가까움, 나눠야 함')
    (H / f'{name}.txt').write_text(code, encoding='utf-8')

names = list(blocks)
parts = [f"""쉐도잉 챌린지 무료 체험 신청 — 크레킷 v2 (특강 덱 디자인) · HTML 블록 8개
(만든 곳: ~/work/shadowing/_crekit-trial/v2 · 고칠 땐 src/ 고치고 python3 build.py)

버튼은 HTML에 없음 — 크레킷 버튼 블록을 원하는 블록 사이에 직접 넣기.
  버튼이 신청 칸으로 가게 하려면: 「블록으로 이동」에서 블록8(신청) 선택, 없으면 링크 칸에  #block-{FORM_BLOCK}
  (블록8 안의 「무료 체험 바로 시작하기」는 이름·이메일을 보내는 버튼이라 HTML에 남김)

크레킷 /new-page 에서 하는 순서 (지금 HTML 블록 2개를 살려 쓰면 신청 칸 번호가 안 바뀜)
① 지금 첫 번째 HTML 블록 → 내용 전부 지우고 [{names[0]}]
② 지금 두 번째 HTML 블록(신청 칸) → 내용 전부 지우고 [{names[7]}]
③ 그 사이에 HTML 블록 6개 새로 넣고 차례대로 [{'] ['.join(names[1:7])}]
④ 버튼 블록은 원하는 자리에
"""]
for name, code in blocks.items():
    parts.append(f"\n=================== [{name}] 여기부터 ({len(code):,}자) ===================\n{code}\n=================== [{name}] 여기까지 ===================\n\n")
(H / '크레킷_붙여넣기.txt').write_text(''.join(parts), encoding='utf-8')

# ── 미리보기: 크레킷과 같은 조건(막힌 상자 + 높이 자동 맞춤 + 둘레 24px + 링크는 바깥 페이지로) ──
CREKIT_HEAD = '<base target="_top"><style>html,body{margin:0;padding:0;}html{overflow:hidden;}</style>'
HEIGHT = ('<script>(function(){var id="ID";function send(){var b=document.body;var d=document.documentElement;'
          'var h=Math.max(d?d.scrollHeight:0,b?b.scrollHeight:0);parent.postMessage({source:"crekit-html-iframe",id:id,height:h},"*");}'
          'send();if(typeof ResizeObserver!=="undefined"){var ro=new ResizeObserver(send);'
          'if(document.documentElement)ro.observe(document.documentElement);if(document.body)ro.observe(document.body);}'
          'window.addEventListener("load",send);})();</script>')
SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox allow-top-navigation-by-user-activation'


def frame(i, name, code):
    bid = 'form' if i == 8 else f'b{i}'
    doc = CREKIT_HEAD + code + HEIGHT.replace('"ID"', f'"{bid}"')
    return (f'<div id="block-{bid}" class="blk"><span class="no">{name.replace("_", " ")}</span>'
            f'<iframe data-id="{bid}" sandbox="{SANDBOX}" '
            f'style="width:100%;border:0;display:block;height:200px" srcdoc="{html.escape(doc, quote=True)}"></iframe></div>')


frames = '\n'.join(frame(i, n, c) for i, (n, c) in enumerate(blocks.items(), 1))
preview = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>미리보기 v2 — 쉐도잉 무료 체험 (HTML 블록 8개)</title>
<style>
body{{margin:0;background:#E9E7EC;font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif}}
.bar{{position:sticky;top:0;z-index:5;display:flex;gap:8px;align-items:center;justify-content:center;flex-wrap:wrap;padding:10px;background:#16141B;color:#fff;font-size:13px}}
.bar button{{font:inherit;font-weight:700;border:0;border-radius:999px;padding:6px 14px;cursor:pointer;background:#fff;color:#16141B}}
.bar button.on{{background:#A3175A;color:#fff}}
.page{{max-width:430px;margin:18px auto 60px;background:#fff;box-shadow:0 8px 40px rgba(0,0,0,.12)}}
.page.pc{{max-width:760px}}
.blk{{position:relative;padding:24px;background:#fff}}
.blk+.blk{{border-top:1px dashed #E4E2E6}}
.no{{position:absolute;top:4px;right:8px;font-size:10px;font-weight:700;color:#B9B4BF}}
.page.clean .blk+.blk{{border-top:0}} .page.clean .no{{display:none}}
</style></head><body>
<div class="bar">폭 <button class="on" data-w="m">폰</button><button data-w="pc">PC</button>
 · 블록 경계 <button class="on" id="lines">보기</button></div>
<div class="page">
{frames}
</div>
<script>
addEventListener("message",function(e){{var d=e.data;if(!d||d.source!=="crekit-html-iframe")return;
var f=document.querySelector('iframe[data-id="'+d.id+'"]');if(f)f.style.height=d.height+"px";}});
document.querySelectorAll('.bar button[data-w]').forEach(function(b){{b.onclick=function(){{
document.querySelectorAll('.bar button[data-w]').forEach(function(x){{x.classList.toggle('on',x===b)}});
document.querySelector('.page').classList.toggle('pc',b.dataset.w==='pc');}}}});
document.getElementById('lines').onclick=function(){{this.classList.toggle('on');
document.querySelector('.page').classList.toggle('clean',!this.classList.contains('on'));}};
</script></body></html>'''
(H / 'preview.html').write_text(preview, encoding='utf-8')

for name, code in blocks.items():
    print(f'{name}: {len(code):,}자')
