#!/usr/bin/env python3
"""쉐도잉 무료 체험 — 크레킷 「신청 완료」 메일 (신청 칸 제출 즉시, 2026-12-06 LJ쌤 지시)

LJ쌤 지시(12-06): 부드럽고 환영하는 말 · 무엇을 얻고 배우는지 · 진행 방법은 읽기 쉽게 ·
                  한 문장마다 줄바꿈 + 가운데 맞춤 · 따뜻하고 설레는 마지막 인사.
문구 = mail.json (GPT 작성, 배열 한 칸 = 한 줄). {{userName}} = 받는 사람 이름. 이메일 주소는 못 넣음 → 버튼은 체험 앱 입장 화면.
메일은 <style>이 지워지므로 전부 인라인 style. 색 = 특강 덱(베리).

  python3 build_mail.py  →  크레킷_신청완료메일.html (본문) · 크레킷_신청완료메일_미리보기.html
"""
import html
import json
import pathlib

H = pathlib.Path(__file__).resolve().parent
M = json.loads((H / 'mail.json').read_text(encoding='utf-8'))
TRIAL_URL = 'https://jinlee8381-max.github.io/shadowing-challenge/trial/'
INK, INK2, MID, MUTE, LINE, BAR, BERRY, TINT, BLINE = '#16141B', '#2B2830', '#4E4954', '#8B8490', '#E4E2E6', '#F4F3F6', '#A3175A', '#FBF0F5', '#E9BCD1'
FONT = "-apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Noto Sans KR',sans-serif"


def e(s):
    return html.escape(s)   # {{userName}}은 그대로 남음


def lines(items, size=15, color=MID, gap=4, weight=400):
    return ''.join(f'<p style="margin:{gap}px 0 0;font-size:{size}px;line-height:1.7;color:{color};font-weight:{weight};">{e(x)}</p>' for x in items)


def heading(t):
    return (f'<p style="margin:0 0 4px;font-size:12px;font-weight:800;letter-spacing:.12em;color:{BERRY};">●</p>'
            f'<p style="margin:0 0 16px;font-size:18px;font-weight:800;line-height:1.45;color:{INK};">{e(t)}</p>')


welcome = ''
for x in M['welcome']:
    big = '{{userName}}' in x
    welcome += (f'<p style="margin:{10 if big else 4}px 0 {6 if big else 0}px;font-size:{19 if big else 15}px;line-height:1.6;'
                f'color:{INK if big else MID};font-weight:{800 if big else 400};">{e(x)}</p>')

gain = ''.join(
    f'<div style="background:#FFFFFF;border:1.5px solid {LINE};border-radius:16px;padding:18px 16px;margin:0 0 10px;">'
    f'<p style="margin:0;font-size:16px;font-weight:800;color:{BERRY};line-height:1.5;">{e(t)}</p>'
    f'<p style="margin:6px 0 0;font-size:14.5px;color:{MID};line-height:1.65;">{e(d)}</p></div>'
    for t, d in M['gain'])

steps = ''
for i, (label, t, d) in enumerate(M['steps']):
    last = i == len(M['steps']) - 1
    if i:
        steps += f'<p style="margin:0;font-size:18px;line-height:1.2;color:{BLINE};">↓</p>'
    steps += (f'<div style="background:#FFFFFF;border:1.5px solid {BLINE if last else LINE};border-radius:16px;padding:18px 16px;margin:6px 0;">'
              f'<span style="display:inline-block;font-size:12px;font-weight:800;color:#FFFFFF;background:{BERRY if last else INK2};border-radius:999px;padding:4px 12px;">{e(label)}</span>'
              f'<p style="margin:10px 0 0;font-size:16px;font-weight:800;color:{INK};line-height:1.5;">{e(t)}</p>'
              f'<p style="margin:4px 0 0;font-size:14.5px;color:{MID};line-height:1.65;">{e(d)}</p></div>')

body = f'''<div style="display:none;max-height:0;overflow:hidden;opacity:0;mso-hide:all;">{e(M['preview'])}&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;</div>
<div style="font-family:{FONT};background:{BAR};padding:32px 12px;">
<div style="max-width:520px;margin:0 auto;background:#FFFFFF;border:1px solid {LINE};border-radius:20px;padding:36px 22px 32px;color:{INK};text-align:center;word-break:keep-all;">
<p style="margin:0 0 4px;font-size:11px;font-weight:800;letter-spacing:.18em;color:{INK};">LJ ENGLISH</p>
<p style="margin:0;font-size:14.5px;font-weight:800;color:{BERRY};">🎙️ 쉐도잉 챌린지 무료 체험</p>
<div style="width:44px;height:3px;background:{BERRY};border-radius:2px;margin:20px auto 22px;"></div>
{welcome}
<div style="background:{TINT};border-radius:18px;padding:26px 16px 16px;margin:30px 0 0;">
{heading(M['gain_title'])}
{gain}
</div>
<div style="padding:30px 0 0;">
{heading(M['steps_title'])}
{steps}
</div>
<div style="margin:30px 0 0;">
{lines(M['cta_lead'], size=15.5, color=INK, weight=700)}
</div>
<div style="margin:18px 0 14px;">
<a href="{TRIAL_URL}" style="display:inline-block;background:#A21958;color:#FFFFFF;text-decoration:none;font-size:16px;font-weight:800;padding:16px 30px;border-radius:12px;">{e(M['button_text'])}</a>
</div>
{lines(M['start_lines'], size=13.5, color=MID, gap=2)}
<div style="background:{BAR};border-radius:14px;padding:16px 14px;margin:26px 0 0;">
{lines(M['info'], size=13.5, color=MID, gap=2)}
</div>
<div style="margin:32px 0 0;">
{lines(M['closing'], size=15.5, color=INK, gap=4)}
<p style="margin:18px 0 0;font-size:15px;font-weight:800;color:{BERRY};">{e(M['signoff'])}</p>
</div>
</div>
<p style="max-width:520px;margin:16px auto 0;text-align:center;font-size:11px;color:{MUTE};line-height:1.8;">음성학 전문 성인 회화 강사 LJ쌤<br><b style="letter-spacing:.16em;color:{INK};">LJ ENGLISH</b></p>
</div>'''

if '{{' in body.replace('{{userName}}', ''):
    raise SystemExit('안 채워진 자리 있음')
(H / '크레킷_신청완료메일.html').write_text(body, encoding='utf-8')
(H / '크레킷_신청완료메일.txt').write_text(body, encoding='utf-8')   # 크레킷 편집기에 직접 붙일 때
prev = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>미리보기 — 신청 완료 메일</title></head><body style="margin:0">'
        f'<div style="font:13px {FONT};padding:10px 16px;background:#16141B;color:#fff">제목: {html.escape(M["subject"]).replace("{{userName}}", "홍길동")}'
        f'<br><span style="opacity:.7">미리보기: {html.escape(M["preview"])}</span></div>'
        + body.replace('{{userName}}', '홍길동') + '</body></html>')
(H / '크레킷_신청완료메일_미리보기.html').write_text(prev, encoding='utf-8')
print('메일 본문', len(body), '자 | 제목:', M['subject'])
