#!/usr/bin/env python3
"""쉐도잉 무료 체험 — 크레킷 「신청 완료」 페이지 (2026-12-06 LJ쌤 지시, 참고 = /diaryapplysecond)

흐름: 체험 페이지(/shadowingtrial1) 크레킷 신청 칸 → 이 페이지 → [크레킷 버튼] → 체험 앱 입장 화면
      (앱에서 이메일 확인, 처음이면 이름·동의 → 1단계 녹음. 등록 순간 시트 한 줄 → 환영 메일)
구성: HTML 블록 2개 + 그 사이 크레킷 버튼 블록(LJ쌤이 만듦). 버튼은 HTML에 넣지 않는다.
문구 = text.json (GPT 작성). 디자인 = v2 특강 덱 틀(../v2/src/base.css).

  python3 build.py  →  완료_블록1_안내.txt · 완료_블록2_마지막.txt · 크레킷_붙여넣기.txt · preview.html
"""
import html
import json
import pathlib

H = pathlib.Path(__file__).resolve().parent
T = json.loads((H / 'text.json').read_text(encoding='utf-8'))
TRIAL_URL = 'https://jinlee8381-max.github.io/shadowing-challenge/trial/'
BTN_COLOR = '#A21958'   # 체험 페이지 신청 버튼에 LJ쌤이 쓴 색 그대로
LIMIT = 60000

e = lambda s: html.escape(s).replace('\n', '<br>')
base = '<style>\n' + (H.parent / 'v2' / 'src' / 'base.css').read_text(encoding='utf-8') + '</style>\n'

# ── 블록 1: 감사 + 진행 3칸 + 지금 할 일 (바로 아래 크레킷 버튼) ──
steps_cls = ['done', 'now', 'next']
steps = []
for i, (c, label) in enumerate(zip(steps_cls, T['steps'])):
    if i:
        steps.append(f'<span class="ln" style="background:{"var(--berry);opacity:.45" if i == 1 else "var(--line)"}"></span>')
    steps.append(f'<div class="st {c}"><i></i><b>{e(label)}</b></div>')

block1 = base + '''<style>
  #done { padding: 24px 0 4px; text-align: center; }
  .brand { font-size: .72rem; font-weight: 800; letter-spacing: .2em; color: var(--ink); }
  .ok {
    width: 72px; height: 72px; border-radius: 50%; background: var(--berry); margin: 30px auto 0;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 0 0 10px var(--berry-tint), 0 14px 28px -10px rgba(163,23,90,.6);
    animation: pop .55s cubic-bezier(.34,1.45,.64,1) both;
  }
  @keyframes pop { from { opacity: 0; transform: scale(.6); } to { opacity: 1; transform: none; } }
  .thanks { margin-top: 30px; font-size: clamp(1.75rem, 7.4vw, 2.15rem); font-weight: 900; letter-spacing: -.05em; line-height: 1.25; animation: rise .5s ease .1s both; }
  .done-title { margin-top: 8px; font-size: 1.15rem; font-weight: 800; color: var(--berry); line-height: 1.45; letter-spacing: -.03em; animation: rise .5s ease .18s both; }
  .steps { display: flex; justify-content: center; align-items: flex-start; margin-top: 32px; }
  .st { width: 92px; text-align: center; }
  .st i { display: block; width: 14px; height: 14px; border-radius: 50%; margin: 0 auto; }
  .st b { display: block; font-size: .8rem; font-weight: 800; margin-top: 8px; line-height: 1.35; letter-spacing: -.03em; }
  .st.done i { background: var(--berry); opacity: .45; }  .st.done b { color: var(--berry); }
  .st.now i { background: var(--berry); box-shadow: 0 0 0 5px rgba(163,23,90,.18); }  .st.now b { color: var(--ink); }
  .st.next i { background: #fff; border: 2px solid var(--line); }  .st.next b { color: var(--soft); }
  .ln { width: 22px; height: 2px; margin-top: 6px; flex-shrink: 0; }
  .card { margin-top: 30px; background: var(--card); border: 1.5px solid var(--line); border-radius: var(--r); padding: 22px 20px; }
  .card-main { font-size: 1rem; line-height: 1.75; color: var(--mid); }
  .card-point { margin-top: 14px; padding-top: 14px; border-top: 2px solid var(--line); font-size: 1.05rem; font-weight: 800; color: var(--berry); line-height: 1.55; letter-spacing: -.03em; }
</style>
<!-- 신청 완료 안내 — 바로 아래에 크레킷 버튼 블록(체험 시작)이 붙는다 -->
<section id="done">
  <div class="wrap">
    <p class="brand">LJ ENGLISH</p>
    <div class="ok"><svg width="32" height="25" viewBox="0 0 18 14" aria-hidden="true"><path d="M2 7.5l4.5 4.5L16 2.5" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
    <h1 class="thanks">''' + e(T['thanks']) + '''</h1>
    <p class="done-title">''' + e(T['done_title']) + '''</p>
    <div class="steps">''' + ''.join(steps) + '''</div>
    <div class="card">
      <p class="card-main">''' + e(T['card_main']) + '''</p>
      <p class="card-point">''' + e(T['card_point']) + '''</p>
    </div>
  </div>
</section>
'''

# ── 블록 2: 버튼 아래 한 줄 + 진행 방법 + 알아 둘 것 + 맨 아래 브랜드 ──
how = ''.join(f'<div class="hw"><span class="hn">{i}</span><div><p class="hw-t">{e(t)}</p><p class="hw-d">{e(d)}</p></div></div>'
              for i, (t, d) in enumerate(T['how'], 1))
notes = ''.join(f'<li>{e(n)}</li>' for n in T['notes'])

block2 = base + '''<style>
  #after { padding: 4px 0 8px; }
  .under { text-align: center; font-size: .86rem; color: var(--mute); line-height: 1.7; }
  .how { margin-top: 30px; }
  .how-t { font-size: 1.05rem; font-weight: 800; letter-spacing: -.03em; margin-bottom: 12px; }
  .hw { display: flex; align-items: flex-start; gap: 14px; background: var(--card); border: 1.5px solid var(--line); border-radius: var(--r-sm); padding: 15px 16px; }
  .hw + .hw { margin-top: 10px; }
  .hn { flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%; background: var(--ink2); color: #fff; font-size: .8rem; font-weight: 800; display: flex; align-items: center; justify-content: center; letter-spacing: 0; margin-top: 1px; }
  .hw:last-child .hn { background: var(--berry); }
  .hw-t { font-size: .97rem; font-weight: 800; line-height: 1.45; }
  .hw-d { font-size: .85rem; color: var(--mid); line-height: 1.6; margin-top: 2px; }
  .notes { list-style: none; margin-top: 18px; background: var(--bar); border-radius: var(--r-sm); padding: 16px 18px; }
  .notes li { position: relative; padding-left: 14px; font-size: .86rem; color: var(--mid); line-height: 1.65; }
  .notes li + li { margin-top: 6px; }
  .notes li::before { content: ''; position: absolute; left: 0; top: .62em; width: 5px; height: 5px; border-radius: 50%; background: var(--berry); }
  .foot { text-align: center; margin-top: 44px; padding-bottom: 8px; }
  .foot-who { font-size: .8rem; color: var(--mute); }
  .foot-brand { margin-top: 8px; font-size: .9rem; font-weight: 800; letter-spacing: .2em; color: var(--ink); }
</style>
<!-- 크레킷 버튼 블록 바로 아래 -->
<section id="after">
  <div class="wrap">
    <p class="under">''' + e(T['under_button']) + '''</p>
    <div class="how">
      <p class="how-t">''' + e(T['how_title']) + '''</p>
      ''' + how + '''
    </div>
    <ul class="notes">''' + notes + '''</ul>
    <div class="foot">
      <p class="foot-who">음성학 전문 성인 회화 강사 LJ쌤</p>
      <p class="foot-brand">LJ ENGLISH</p>
    </div>
  </div>
</section>
'''

blocks = {'완료_블록1_안내': block1, '완료_블록2_마지막': block2}
for name, code in blocks.items():
    if '{{' in code:
        raise SystemExit(f'{name}: 안 채워진 자리 있음')
    if len(code) > LIMIT:
        raise SystemExit(f'{name} {len(code):,}자 — 너무 김')
    (H / f'{name}.txt').write_text(code, encoding='utf-8')

guide = f"""쉐도잉 챌린지 무료 체험 — 「신청 완료」 페이지 (크레킷) · HTML 블록 2개 + 버튼 블록 1개
(만든 곳: ~/work/shadowing/_crekit-trial/done · 문구는 text.json(GPT) 고치고 python3 build.py)

① 크레킷에서 새 페이지 만들기 — 이름 예: 쉐도잉 챌린지 체험 신청 완료 / 주소 예: /shadowingtrial2
   (다른 완료 페이지처럼 머리글·바닥글은 끔)
② HTML 블록 → [완료_블록1_안내] 통째로
③ 그 아래 버튼 블록
     글자:   {T['button_text']}
     이동:   주소(URL) → {TRIAL_URL}   (새 탭 아님)
     색:     배경 {BTN_COLOR} · 글자 흰색 · 블록 배경 흰색
④ 그 아래 HTML 블록 → [완료_블록2_마지막] 통째로
⑤ 체험 신청 페이지(/shadowingtrial1) 신청 칸 버튼의 「이동」 주소를
     지금 https://crekit.io  →  ①에서 만든 페이지 주소로 바꾸기

⑥ 같은 신청 칸 버튼 동작에 「이메일 보내기」 → 「쉐도잉 체험 신청 직후 (신청 완료)」 메일 고르기
     (크레킷 이메일 목록에 초안으로 만들어 둠. 문구 = mail.json(GPT) → python3 build_mail.py)

※ 체험 앱 입장 화면은 2026-12-06 배포 완료(실제 사이트에서 처음 오는 이메일 등록·환영 메일 확인함).
"""
parts = [guide]
for name, code in blocks.items():
    parts.append(f"\n=================== [{name}] 여기부터 ({len(code):,}자) ===================\n{code}\n=================== [{name}] 여기까지 ===================\n")
(H / '크레킷_붙여넣기.txt').write_text(''.join(parts), encoding='utf-8')

# ── 미리보기: 크레킷과 같은 조건(막힌 상자 + 높이 자동 + 둘레 24px) + 가운데 가짜 버튼 블록 ──
CREKIT_HEAD = '<base target="_top"><style>html,body{margin:0;padding:0;}html{overflow:hidden;}</style>'
HEIGHT = ('<script>(function(){var id="ID";function send(){var b=document.body;var d=document.documentElement;'
          'var h=Math.max(d?d.scrollHeight:0,b?b.scrollHeight:0);parent.postMessage({source:"crekit-html-iframe",id:id,height:h},"*");}'
          'send();if(typeof ResizeObserver!=="undefined"){var ro=new ResizeObserver(send);'
          'if(document.documentElement)ro.observe(document.documentElement);if(document.body)ro.observe(document.body);}'
          'window.addEventListener("load",send);})();</script>')
SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox allow-top-navigation-by-user-activation'


def frame(bid, label, code):
    doc = CREKIT_HEAD + code + HEIGHT.replace('"ID"', f'"{bid}"')
    return (f'<div class="blk"><span class="no">{label}</span><iframe data-id="{bid}" sandbox="{SANDBOX}" '
            f'style="width:100%;border:0;display:block;height:200px" srcdoc="{html.escape(doc, quote=True)}"></iframe></div>')


btn = (f'<div class="blk btnblk"><span class="no">크레킷 버튼 블록 (LJ쌤이 만듦)</span>'
       f'<a class="cbtn" href="{TRIAL_URL}" target="_blank" rel="noopener">{html.escape(T["button_text"])}</a></div>')
preview = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>미리보기 — 쉐도잉 체험 신청 완료 페이지</title>
<style>
body{{margin:0;background:#E9E7EC;font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif}}
.page{{max-width:430px;margin:18px auto 60px;background:#fff;box-shadow:0 8px 40px rgba(0,0,0,.12)}}
.blk{{position:relative;padding:24px;background:#fff}}
.blk+.blk{{border-top:1px dashed #E4E2E6}}
.no{{position:absolute;top:4px;right:8px;font-size:10px;font-weight:700;color:#B9B4BF}}
.btnblk{{padding:20px 24px;text-align:center}}
.cbtn{{display:inline-block;background:{BTN_COLOR};color:#fff;font-size:16px;font-weight:500;text-decoration:none;border-radius:12px;padding:14px 26px}}
</style></head><body>
<div class="page">
{frame('d1', '완료 블록1 안내', block1)}
{btn}
{frame('d2', '완료 블록2 마지막', block2)}
</div>
<script>
addEventListener("message",function(e){{var d=e.data;if(!d||d.source!=="crekit-html-iframe")return;
var f=document.querySelector('iframe[data-id="'+d.id+'"]');if(f)f.style.height=d.height+"px";}});
</script></body></html>'''
(H / 'preview.html').write_text(preview, encoding='utf-8')

for name, code in blocks.items():
    print(f'{name}: {len(code):,}자')
