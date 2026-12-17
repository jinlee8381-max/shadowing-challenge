// ════════════════════════════════════════════════════
//  학생 입장 잠금 (student-guard.js) — my-page.html 전용
// ════════════════════════════════════════════════════
//  쓰는 법: my-page.html <head> 안에 firebase-config.js 다음 줄에 추가
//    <script src="student-guard.js"></script>
//
//  비밀번호를 바꾸려면 (매달 새 챌린지 시작할 때 함께 바꾸세요):
//    터미널에서  printf '새비번' | shasum -a 256
//    나온 값을 아래 PASS_HASH 에 붙여넣고, MONTH_KEY 도 새 챌린지 월로 바꾸기
//    → MONTH_KEY 를 바꾸면 이전 달에 입장했던 학생도 새 비번을 다시 입력하게 됨
//
//  ⚠️ 저장소가 공개라 작정하고 파고들면 우회할 수 있습니다.
//     신청 안 한 사람이 우연히/호기심에 들어오는 것을 막는 용도입니다.
// ════════════════════════════════════════════════════

(function () {
  var MONTH_KEY  = '2026-12';
  var PASS_HASH  = '8abf72eaa8b145d93e6f241713045128cbbef208616cb25148a3636cf8457df1';
  // LJ쌤 관리자 비번으로도 입장 (admin-guard.js 의 PASS_HASH 와 같은 값 — 관리자 비번을 바꾸면 여기도 같이 바꾸기)
  var ADMIN_HASH = 'b3bad974ed019487d06cc3f788e898c78b8430883a6819b4fa5b01aeb4096cea';
  var KEY        = 'lj_student_unlocked_' + MONTH_KEY;

  // 이미 이 기기에서 이번 달 잠금을 푼 적이 있으면 통과
  if (localStorage.getItem(KEY) === PASS_HASH) return;

  // ── 내용이 잠깐이라도 비치지 않도록 즉시 가림 ──
  var style = document.createElement('style');
  style.textContent =
    'html.lj-locked body > *:not(#lj-gate){display:none !important}' +
    '#lj-gate{position:fixed;inset:0;z-index:2147483647;display:flex;align-items:center;' +
    'justify-content:center;padding:24px;background:#F8FAFC;' +
    'font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}' +
    '#lj-gate .b{width:100%;max-width:320px;text-align:center}' +
    '#lj-gate .i{font-size:40px;margin-bottom:14px}' +
    '#lj-gate h1{font-size:1rem;font-weight:800;color:#334155;margin:0 0 6px}' +
    '#lj-gate p{font-size:.8rem;color:#94A3B8;margin:0 0 20px}' +
    '#lj-gate input{width:100%;padding:14px 16px;font-size:1.1rem;text-align:center;letter-spacing:.3em;' +
    'border:1px solid #E2E8F0;border-radius:12px;outline:none;background:#fff;color:#334155}' +
    '#lj-gate input:focus{border-color:#2563EB}' +
    '#lj-gate button{width:100%;margin-top:10px;padding:14px;font-size:.9rem;font-weight:700;color:#fff;' +
    'background:#2563EB;border:0;border-radius:12px;cursor:pointer}' +
    '#lj-gate button:hover{background:#1D4ED8}' +
    '#lj-gate .e{margin-top:12px;font-size:.8rem;font-weight:600;color:#DC2626;min-height:1.2em}' +
    '#lj-gate .rn{margin-top:18px;text-align:left;background:#FFFBEB;border:1px solid #FDE68A;border-radius:12px;' +
    'padding:12px 14px;font-size:.8rem;line-height:1.6;color:#78350F}' +
    '#lj-gate .rn ol{margin:6px 0 0;padding-left:18px}' +
    '#lj-gate .rn a{display:block;margin-top:10px;padding:11px;text-align:center;font-weight:700;color:#fff;' +
    'background:#F59E0B;border-radius:10px;text-decoration:none}' +
    '#lj-gate{overflow-y:auto;align-items:flex-start}#lj-gate .b{margin:auto}' +
    '#lj-gate .ft{margin-top:18px;font-size:.7rem;font-weight:800;letter-spacing:.2em;color:#2563EB}';
  document.documentElement.classList.add('lj-locked');
  (document.head || document.documentElement).appendChild(style);

  async function sha256(text) {
    var buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return Array.from(new Uint8Array(buf))
      .map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  }

  // 지난 달 이름이 남아 있는 분(= 지난 달 참여자) → 이월 신청을 깜빡했을 때 3단계 안내
  function renewHowTo() {
    var name = localStorage.getItem('shadowing_my_name');
    if (!name) return '';
    var y = Number(MONTH_KEY.slice(0, 4)), m = Number(MONTH_KEY.slice(5)) - 1;
    if (m < 1) { m = 12; y--; }
    var prev = y + '-' + (m < 10 ? '0' : '') + m;
    var link = 'result.html?name=' + encodeURIComponent(name) + '&month=' + prev + '#renew';
    return '<div class="rn"><b>이월 신청을 깜빡하셨나요? 지금도 괜찮아요</b>' +
      '<ol><li>' + m + '월 <b>결과</b> 화면에서 "✅ 계속할게요!" 선택</li>' +
      '<li>안내된 금액을 계좌로 입금</li>' +
      '<li>입금 확인 후 받은 <b>입장 코드</b> 입력</li></ol>' +
      '<a href="' + link + '">이월 신청 · 입금하러 가기 →</a></div>';
  }

  function build() {
    var gate = document.createElement('div');
    gate.id = 'lj-gate';
    gate.innerHTML =
      '<div class="b">' +
        '<div class="i">🎙️</div>' +
        '<h1>' + Number(MONTH_KEY.slice(5)) + '월 챌린지 입장 코드</h1>' +
        '<p>안내받은 비밀번호를 입력해 주세요</p>' +
        '<input id="lj-pw" type="password" inputmode="numeric" autocomplete="off" placeholder="••••••">' +
        '<button id="lj-go" type="button">입장하기</button>' +
        '<div class="e" id="lj-err"></div>' +
        renewHowTo() +
        '<div class="ft">LJ ENGLISH</div>' +
      '</div>';
    document.body.appendChild(gate);

    var input = gate.querySelector('#lj-pw');
    var err   = gate.querySelector('#lj-err');
    input.focus();

    async function submit() {
      var h = await sha256(input.value);
      if (h === PASS_HASH || h === ADMIN_HASH) {
        localStorage.setItem(KEY, PASS_HASH);
        document.documentElement.classList.remove('lj-locked');
        gate.remove();
      } else {
        err.textContent = '비밀번호가 맞지 않아요';
        input.value = '';
        input.focus();
      }
    }

    gate.querySelector('#lj-go').addEventListener('click', submit);
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter') submit(); });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', build);
  } else {
    build();
  }
})();
