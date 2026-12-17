"""쉐도잉 챌린지 썸네일 4장 만들기 (유료·체험 × 가로·정사각).

글은 text.json (GPT 작성). 이 파일은 틀과 색만 정한다.
틀 = 리스닝 마스터 클래스 썸네일(lj-listening/10-course-landing/thumb)과 같은 자리.
색 = 체험 신청 페이지(_crekit-trial)의 베리색. 유료=진한 베리, 체험=연한 베리.

실행: python3 build.py  →  html/*.html + 썸네일_*.png
"""
import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

FONT = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'

# 판 크기: (가로, 세로, 글 영역 left/top/width, 사진 right/width, 제목 최대 폭, 제목 기본 크기, 칩 방향)
SIZES = {
    "wide": dict(w=1600, h=900, left=110, top=90, tw=820, ph_r=90, ph_w=560, h1max=860, h1=128, chips="row", kmt=34, cmt=44),
    "sq": dict(w=1080, h=1080, left=80, top=96, tw=560, ph_r=-30, ph_w=560, h1max=560, h1=124, chips="column", kmt=44, cmt=56),
}

# 색: a=유료(진한 베리), b=체험(연한 베리)
CSS_COLOR = """
.a{background:radial-gradient(60% 90% at 78% 50%,#D2407F 0%,#8E1450 45%,#3A0922 100%);color:#fff}
.a .tag{background:#fff;color:#A3175A}
.a .k{color:#F7CFE0}
.a .mk{color:#FFB3D5}
.a .chips span{background:rgba(255,255,255,.12);border:2px solid rgba(255,179,213,.45)}
.a .chips b{color:#FFB3D5}
.a .who{color:#F7CFE0}.a .who strong{color:#fff}

.b{background:linear-gradient(160deg,#FFF8FB 0%,#FBEAF2 100%);color:#16141B}
.b .disc{position:absolute;border-radius:50%;background:radial-gradient(70% 60% at 50% 40%,#D2407F 0%,#A3175A 55%,#6E0E3C 100%)}
.b .tag{background:#A3175A;color:#fff}
.b .k{color:#4E4954}
.b .mk{color:#A3175A;background:linear-gradient(90deg,#FFE3EF,#F9C2DA) no-repeat 0 90%/100% 32%;padding:0 6px}
.b .chips span{background:#fff;border:2px solid #E9BCD1}
.b .chips b{color:#A3175A}
.b .who{color:#4E4954}.b .who strong{color:#A3175A}
"""


def esc(s):
    return html.escape(s, quote=False)


def wrap(text, part, tag, cls=""):
    """text 안의 part 부분만 태그로 감싼다. part가 없으면 그대로."""
    t = esc(text)
    if not part or part not in text:
        return t
    p = esc(part)
    open_tag = f'<{tag} class="{cls}">' if cls else f"<{tag}>"
    return t.replace(p, f"{open_tag}{p}</{tag}>", 1)


def page(kind, size, d):
    s = SIZES[size]
    disc = ""
    if kind == "b":
        # 사진 뒤 원: 가로판·정사각판 위치
        if size == "wide":
            disc = '<div class="disc" style="right:-60px;top:150px;width:820px;height:820px"></div>'
        else:
            # 제목 둘째 줄(베리색)이 원 위에 얹히면 안 보이므로 원을 오른쪽 아래로 뺀다
            disc = '<div class="disc" style="right:-280px;top:400px;width:820px;height:820px"></div>'
    ph_r = s["ph_r"] if kind == "a" else (-20 if size == "wide" else -30)
    h1 = "<br>".join(wrap(line, d["mark"], "span", "mk") for line in d["title"])
    chips = "".join(f"<span>{wrap(c['text'], c.get('bold', ''), 'b')}</span>" for c in d["chips"])
    # 윗줄이 비어 있으면 줄 자체를 빼고 제목을 태그 아래로 붙인다
    k = "<br>".join(esc(x) for x in d["top"].split("\n")) if d.get("top") else ""
    k_html = f'<p class="k">{k}</p>' if k else ""
    h1_mt = 14 if k else 40
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">{FONT}
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{s['w']}px;height:{s['h']}px;overflow:hidden;font-family:'Pretendard Variable',Pretendard,sans-serif;letter-spacing:-0.03em;word-break:keep-all}}
.t{{position:relative;width:{s['w']}px;height:{s['h']}px;overflow:hidden}}
.ph{{position:absolute;right:{ph_r}px;bottom:0;width:{s['ph_w']}px}}
.txt{{position:absolute;left:{s['left']}px;top:{s['top']}px;width:{s['tw']}px}}
.tag{{display:inline-block;padding:14px 28px;border-radius:40px;font-size:26px;font-weight:800;letter-spacing:.08em}}
.k{{margin-top:{s['kmt']}px;font-size:44px;font-weight:700;line-height:1.3}}
h1{{margin-top:14px;font-size:{s['h1']}px;font-weight:900;line-height:1.08;letter-spacing:-0.05em;white-space:nowrap;display:inline-block}}
.chips{{display:flex;flex-direction:{s['chips']};flex-wrap:wrap;gap:14px;margin-top:{s['cmt']}px}}
.chips span{{display:inline-block;align-self:flex-start;white-space:pre-wrap;padding:16px 26px;border-radius:18px;font-size:32px;font-weight:800}}
.who{{position:absolute;left:{s['left']}px;bottom:80px;font-size:28px;font-weight:700;line-height:1.45}}
.who strong{{display:block;font-size:34px;letter-spacing:.18em;font-weight:900}}
{CSS_COLOR}
</style></head><body>
<div class="t {kind}">
  {disc}
  <img class="ph" src="../photo/lj_glasses.webp">
  <div class="txt">
    <span class="tag">{esc(d['tag'])}</span>
    {k_html}
    <h1 style="margin-top:{h1_mt}px">{h1}</h1>
    <div class="chips">{chips}</div>
  </div>
  <p class="who"><strong>LJ ENGLISH</strong>음성학 전문 성인 회화 강사 LJ쌤</p>
</div>
<script>
// 제목이 사진 얼굴을 덮지 않게: 최대 폭을 넘으면 글자 크기를 줄인다
document.fonts.ready.then(() => {{
  const h = document.querySelector('h1');
  let fs = {s['h1']};
  while (h.getBoundingClientRect().width > {s['h1max']} && fs > 80) {{ fs -= 2; h.style.fontSize = fs + 'px'; }}
}});
</script>
</body></html>"""


NAMES = {"a": "유료챌린지", "b": "무료체험"}


def main():
    data = json.loads((ROOT / "text.json").read_text())
    out = ROOT / "html"
    out.mkdir(exist_ok=True)
    for kind, key in (("a", "paid"), ("b", "trial")):
        for size in ("wide", "sq"):
            s = SIZES[size]
            f = out / f"{key}_{size}.html"
            f.write_text(page(kind, size, data[key]))
            png = ROOT / f"썸네일_{NAMES[kind]}{'_가로' if size == 'wide' else ''}.png"
            subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--disable-gpu",
                            f"--window-size={s['w']},{s['h']}", "--virtual-time-budget=8000",
                            f"--screenshot={png}", f.as_uri()],
                           check=True, capture_output=True)
            print("→", png.name)


if __name__ == "__main__":
    main()
