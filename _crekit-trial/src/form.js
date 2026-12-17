/* 무료 체험 신청 — 크레킷 HTML 블록용
   크레킷 블록은 바깥 페이지와 막힌 상자(sandbox iframe)라서 원본과 세 가지가 다르다.
   ① 폼 제출(submit)이 막힘 → 버튼 클릭·엔터로 처리
   ② 기기 저장소(localStorage)가 막힘 → 저장 안 함 (시작 버튼 주소에 ?e= 이메일이 들어 있어 체험 페이지에서 바로 입장)
   ③ Firebase 라이브러리 대신 Firestore 주소로 직접 저장 (가볍고, 같은 이메일을 두 번 만들지 않음)
   설정값은 build.py가 trial/trial-config.js에서 읽어 넣는다. 여기서 숫자·주소를 고치지 말 것. */
(function () {
  var CFG = {
    key:        '{{FIREBASE_KEY}}',
    project:    '{{FIREBASE_PROJECT}}',
    trialBase:  '{{TRIAL_BASE}}',
    fullApply:  '{{FULL_APPLY}}',
    levelTest:  '{{LEVEL_TEST}}',
    sheet:      '{{SHEET_MIRROR}}',
    accessDays: {{ACCESS_DAYS}}
  };
  var ROOT = 'projects/' + CFG.project + '/databases/(default)/documents';
  var API  = 'https://firestore.googleapis.com/v1/' + ROOT;

  var $ = function (id) { return document.getElementById(id); };
  var applyForm = $('applyForm'), submitBtn = $('submitBtn'), formError = $('formError'), successMsg = $('successMsg');

  function normEmail(e) { return String(e || '').trim().toLowerCase(); }
  function isValidEmail(e) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normEmail(e)); }
  function emailKey(e) { return normEmail(e).replace(/\//g, '_'); }
  function pad(n) { return String(n).padStart(2, '0'); }
  function todayStr() { var d = new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  // 원본 trialDayInfo(startDate)와 같은 계산 — 신청일부터 며칠째인지, 열람 기간(7일)이 지났는지
  function trialDayInfo(startDate) {
    var s = new Date(startDate + 'T00:00:00');
    var t = new Date(); t.setHours(0, 0, 0, 0);
    var rawDay = Math.floor((t - s) / 86400000) + 1;
    return { day: 1, locked: rawDay > CFG.accessDays };
  }

  // 체험자 읽기 — 없으면 null
  function loadTrialUser(email) {
    return fetch(API + '/trialUsers/' + encodeURIComponent(emailKey(email)) + '?key=' + CFG.key)
      .then(function (r) {
        if (r.status === 404) return null;
        if (!r.ok) throw new Error('load ' + r.status);
        return r.json().then(function (j) {
          var f = j.fields || {};
          return {
            name:      (f.name && f.name.stringValue) || '',
            startDate: (f.startDate && f.startDate.stringValue) || ''
          };
        });
      });
  }

  // 체험자 등록 — 이미 있으면 그대로 돌려줌(시작일 리셋 방지). 원본 createTrialUser와 같은 칸을 저장
  function createTrialUser(o) {
    return loadTrialUser(o.email).then(function (existing) {
      if (existing) { existing.alreadyExisted = true; return existing; }
      var user = { name: o.name, email: normEmail(o.email), startDate: todayStr(), struggle: o.struggle };
      var body = { writes: [{
        update: {
          name: ROOT + '/trialUsers/' + emailKey(o.email),
          fields: {
            name:           { stringValue: user.name },
            email:          { stringValue: user.email },
            startDate:      { stringValue: user.startDate },
            source:         { stringValue: 'apply' },
            struggle:       { stringValue: user.struggle },
            appliedFull:    { booleanValue: false },
            privacyConsent: { booleanValue: true }
          }
        },
        currentDocument:  { exists: false },                                        // 이미 있으면 덮어쓰지 않음
        updateTransforms: [{ fieldPath: 'createdAt', setToServerValue: 'REQUEST_TIME' }]   // = serverTimestamp()
      }] };
      return fetch(API + ':commit?key=' + CFG.key, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
      }).then(function (r) {
        if (r.ok) { user.alreadyExisted = false; return user; }
        // 버튼을 두 번 눌러 그사이 이미 만들어진 경우
        return loadTrialUser(o.email).then(function (again) {
          if (again) { again.alreadyExisted = true; return again; }
          throw new Error('create ' + r.status);
        });
      });
    });
  }

  // 구글 시트에 한 줄 — Apps Script가 환영 메일·리마인드 메일을 보낼 때 씀 (실패해도 신청은 계속)
  function mirrorToSheet(type, data) {
    if (!CFG.sheet) return;
    try {
      var q = new URLSearchParams(Object.assign({ type: type }, data)).toString();
      fetch(CFG.sheet + '?' + q, { method: 'GET', mode: 'no-cors', keepalive: true }).catch(function () {});
    } catch (e) {}
  }

  // 답답한 점 선택 하이라이트
  document.querySelectorAll('.radio-opt input[type="radio"]').forEach(function (radio) {
    radio.addEventListener('change', function () {
      document.querySelectorAll('.radio-opt input[name="' + radio.name + '"]').forEach(function (r) {
        r.closest('.radio-opt').classList.toggle('selected', r.checked);
      });
    });
  });

  function showError(msg) { formError.textContent = msg; formError.style.display = 'block'; }

  function setLevelTestCopy(label, title, desc) {
    var box = $('levelTestBox');
    box.querySelector('.leveltest-label').textContent = label;
    box.querySelector('.leveltest-title').innerHTML = title;
    box.querySelector('.leveltest-desc').innerHTML = desc;
  }

  var busy = false;
  function submit() {
    if (busy) return;
    formError.style.display = 'none';

    var name     = $('name').value.trim();
    var email    = $('email').value.trim();
    var checked  = document.querySelector('input[name="struggle"]:checked');
    var struggle = checked ? checked.value : '';
    var privacy  = $('privacy').checked;

    if (!name)                return showError('이름을 입력해 주세요');
    // 원본은 form 제출 때 브라우저가 type=email 검사를 먼저 했음 → 여기선 직접 부름
    if (!isValidEmail(email) || !$('email').checkValidity()) return showError('이메일 주소를 다시 확인해 주세요');
    if (!struggle)            return showError('가장 답답한 점을 선택해 주세요');
    if (!privacy)             return showError('개인정보 수집 및 이용에 동의해 주세요');

    busy = true;
    submitBtn.textContent = '신청 중...';
    submitBtn.disabled = true;

    createTrialUser({ name: name, email: email, struggle: struggle }).then(function (user) {
      var shownName = user.name || name;

      if (!user.alreadyExisted) {
        mirrorToSheet('signup', { name: shownName, email: normEmail(email), startDate: user.startDate, struggle: struggle });
      }

      var myLink = CFG.trialBase + '?e=' + encodeURIComponent(normEmail(email));
      $('startBtn').href = myLink;
      // 원본은 이 기기에 이메일을 기억해 뒀음(크레킷에선 막힘) → 아래 「내 체험 현황 보기」에도 이메일을 붙여 바로 입장
      var footLink = document.querySelector('footer a');
      if (footLink) footLink.href = myLink;
      $('successName').textContent = shownName;
      $('levelTestBtn').href = CFG.levelTest;

      if (user.alreadyExisted) {
        var info = trialDayInfo(user.startDate);
        if (info.locked) {
          $('successTitle').textContent = '체험 기간이 종료되었어요';
          $('successDesc').innerHTML =
            '<strong>' + esc(shownName) + '</strong>님은 이미 무료 체험을 이용하셨어요.<br>' +
            '체험은 한 분당 한 번만 가능해요. 본 챌린지에서 이어가요!';
          $('startBtn').textContent = '🎙️ 본 챌린지 신청하러 가기 →';
          $('startBtn').href = CFG.fullApply;
          setLevelTestCopy('Check', '지금 내 리스닝,<br>어디쯤 와 있을까요?',
            'Friends 한 장면 받아쓰기 20문항, 5분이면 끝나요.<br>지금 실력을 알면 <strong>어디부터 손대야 하는지</strong>가 분명해져요.');
        } else {
          $('successTitle').textContent = '이미 체험 중이시네요!';
          $('successDesc').innerHTML =
            '<strong>' + esc(shownName) + '</strong>님은 지금 <strong>' + info.day + '단계</strong> 진행 중이에요.<br>이어서 계속 하시면 돼요!';
          $('startBtn').textContent = '🎙️ 이어서 하러 가기 →';
          setLevelTestCopy('Check', '지금 내 리스닝,<br>어디쯤 와 있을까요?',
            'Friends 한 장면 받아쓰기 20문항, 5분이면 끝나요.<br>지금 실력을 알면 <strong>어디에 집중할지</strong>가 분명해져요.');
        }
      }

      // 크레킷 블록 높이는 줄어들지 않음 → 신청 칸 높이를 그대로 붙잡아 빈 곳이 하단 아래가 아니라 이 흰 칸 안에 생기게
      //   (오류 문구가 떴다 사라진 만큼 이미 남은 빈 곳도 함께 채움)
      var gap = Math.max(0, document.documentElement.scrollHeight - document.body.offsetHeight);
      $('apply').style.minHeight = ($('apply').offsetHeight + gap) + 'px';
      applyForm.style.display = 'none';
      successMsg.style.display = 'block';
      // 완료 화면이 화면 위쪽에 오게 (바깥 페이지까지 스크롤됨 — 안 되는 브라우저면 그대로 둠)
      try { $('apply').scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) {}
    }).catch(function (err) {
      console.error(err);
      showError('오류가 발생했어요. 잠시 후 다시 시도해 주세요.');
      submitBtn.textContent = '무료 체험 바로 시작하기';
      submitBtn.disabled = false;
      busy = false;
    });
  }

  submitBtn.addEventListener('click', submit);
  // 원본처럼 이름·이메일 칸에서 엔터를 치면 신청
  ['name', 'email'].forEach(function (id) {
    $(id).addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); submit(); }
    });
  });
})();
