#!/usr/bin/env python3
"""쉐도잉 무료 체험 신청 페이지 → 크레킷 HTML 블록 2개.

원본 = ../trial/apply.html (깃허브 페이지에서 지금 쓰는 신청 페이지)
고칠 곳 = src/ (base.css 공통 · intro.html 블록 1 · form_markup.html + form.js 블록 2)
설정값(주소·Firebase·체험 기간) = ../trial/trial-config.js 에서 읽음. 여기 적지 않는다.

  python3 build.py   →  블록1_소개.txt · 블록2_신청.txt · 크레킷_붙여넣기.txt · preview.html

FORM_BLOCK = 크레킷 페이지에서 블록 2(신청)를 감싼 div의 id (block-… 뒤 부분).
  블록 1 맨 위 버튼이 이 칸으로 내려간다. 블록 2를 새로 만들면 번호가 바뀌니 다시 넣고 블록 1을 다시 붙인다.
"""
import html
import pathlib
import re

FORM_BLOCK = '177dc55f-5b94-45f7-ae21-747b74ee119d'   # 크레킷 /new-page 블록 2 (2026-12-05 실제 페이지에서 읽음)

H = pathlib.Path(__file__).resolve().parent
SRC = H / 'src'
CONFIG = (H.parent / 'trial' / 'trial-config.js').read_text(encoding='utf-8')
LIMIT = 60000   # 크레킷 블록은 약 65,000자에서 잘림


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
    'FORM_BLOCK':       FORM_BLOCK or '신청칸번호',
}


def fill(text):
    for k, v in VALUES.items():
        text = text.replace('{{' + k + '}}', v)
    left = re.findall(r'\{\{[A-Z_]+\}\}', text)
    if left:
        raise SystemExit(f'안 채워진 자리: {left}')
    return text


base = '<style>\n' + (SRC / 'base.css').read_text(encoding='utf-8') + '</style>\n'
blocks = {
    '블록1_소개': fill(base + (SRC / 'intro.html').read_text(encoding='utf-8')),
    '블록2_신청': fill(base + (SRC / 'form_markup.html').read_text(encoding='utf-8')
                      + '\n<script>\n' + (SRC / 'form.js').read_text(encoding='utf-8') + '</script>\n'),
}

for name, code in blocks.items():
    if len(code) > LIMIT:
        raise SystemExit(f'{name} {len(code):,}자 — 크레킷 한도에 가까움, 나눠야 함')
    (H / f'{name}.txt').write_text(code, encoding='utf-8')

guide = f"""쉐도잉 챌린지 무료 체험 신청 — 크레킷 HTML 블록 2개
(만든 곳: ~/work/shadowing/_crekit-trial · 고칠 땐 src/ 고치고 python3 build.py)

붙이는 순서
1. 크레킷 새 페이지에 HTML 블록을 2개 만들고, 위에서부터 [블록 1] → [블록 2] 순서로 붙여넣기
2. 저장 후 페이지 주소를 Claude에게 알려주기
   → 블록 1 맨 위 「무료 체험 시작하기」 버튼이 블록 2(신청 칸)로 내려가도록 번호를 넣은 블록 1을 다시 드려요.
   {'(번호 들어가 있음: ' + FORM_BLOCK + ')' if FORM_BLOCK else '(지금은 번호가 비어 있어서 이 버튼만 아직 안 움직여요)'}

=================== [블록 1 · 소개] 여기부터 ({len(blocks['블록1_소개']):,}자) ===================
{blocks['블록1_소개']}
=================== [블록 1 · 소개] 여기까지 ===================



=================== [블록 2 · 신청] 여기부터 ({len(blocks['블록2_신청']):,}자) ===================
{blocks['블록2_신청']}
=================== [블록 2 · 신청] 여기까지 ===================
"""
(H / '크레킷_붙여넣기.txt').write_text(guide, encoding='utf-8')

# 미리보기 — 크레킷과 같은 조건(막힌 상자 + 높이 자동 맞춤 + 링크는 바깥 페이지로)
CREKIT_HEAD = ('<base target="_top"><style>html,body{margin:0;padding:0;}html{overflow:hidden;}</style>')
HEIGHT = ('<script>(function(){var id="ID";function send(){var b=document.body;var d=document.documentElement;'
          'var h=Math.max(d?d.scrollHeight:0,b?b.scrollHeight:0);parent.postMessage({source:"crekit-html-iframe",id:id,height:h},"*");}'
          'send();if(typeof ResizeObserver!=="undefined"){var ro=new ResizeObserver(send);'
          'if(document.documentElement)ro.observe(document.documentElement);if(document.body)ro.observe(document.body);}'
          'window.addEventListener("load",send);})();</script>')
SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox allow-top-navigation-by-user-activation'
frames = []
for i, (name, code) in enumerate(blocks.items()):
    block_id = VALUES['FORM_BLOCK'] if i == 1 else f'preview-{i}'
    doc = CREKIT_HEAD + code + HEIGHT.replace('"ID"', f'"{block_id}"')
    frames.append(f'<div id="block-{block_id}" style="padding:24px;background:#fff">'
                  f'<iframe data-id="{block_id}" sandbox="{SANDBOX}" style="width:100%;border:0;display:block;height:300px" '
                  f'srcdoc="{html.escape(doc, quote=True)}"></iframe></div>')
preview = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           '<title>크레킷 미리보기 — 쉐도잉 무료 체험</title>'
           '<body style="margin:0;background:#fff"><div style="max-width:720px;margin:0 auto">' + ''.join(frames) + '</div>'
           '<script>addEventListener("message",function(e){var d=e.data;if(!d||d.source!=="crekit-html-iframe")return;'
           'var f=document.querySelector(\'iframe[data-id="\'+d.id+\'"]\');if(f)f.style.height=d.height+"px";});</script>')
(H / 'preview.html').write_text(preview, encoding='utf-8')

for name, code in blocks.items():
    print(f'{name}: {len(code):,}자')
print('FORM_BLOCK:', FORM_BLOCK or '(비어 있음 — 페이지에 붙인 뒤 채우기)')
