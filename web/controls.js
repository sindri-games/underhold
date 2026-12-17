// The web host knows which device is playing. Screen width alone also matches
// desktop windows, and touch points alone also match touchscreen laptops.
(() => {
  const mobile = navigator.userAgentData?.mobile ||
    /Android|iPhone|iPod|iPad|Mobile/i.test(navigator.userAgent) ||
    (typeof window.orientation === 'number' && matchMedia('(pointer:coarse)').matches) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (!navigator.maxTouchPoints || !mobile) return;

  const holdMs = 900;
  const canvas = document.querySelector('#sindri-canvas');
  const pad = document.createElement('nav');
  pad.id = 'touch-pad';
  pad.setAttribute('aria-label', 'Mining controls');
  pad.innerHTML = `
    <style>
      #touch-pad {
        --edge: max(12px, 3vmin);
        --size: clamp(48px, 15vmin, 86px);
        --gap: clamp(6px, 2vmin, 14px);
        position: fixed; inset: 0; user-select: none; -webkit-user-select: none;
        -webkit-touch-callout: none; pointer-events: none; touch-action: none;
        -webkit-tap-highlight-color: transparent;
      }
      #touch-pad section {
        display:flex; position:absolute; gap:var(--gap);
        bottom: max(19%, env(safe-area-inset-bottom));
      }
      #touch-pad .port {left:max(var(--edge),env(safe-area-inset-left))}
      #touch-pad .starboard {right:max(var(--edge),env(safe-area-inset-right))}
      #touch-pad .tools {top:max(var(--edge),env(safe-area-inset-top));bottom:auto}
      #touch-pad button {
        font: bold clamp(11px,3vmin,16px) 'JetBrains Mono',monospace;
        color:#d1e8fa; background:#081323df; border:1px solid #65869e;
        border-radius:9px; padding:0; position:relative; touch-action:none;
        pointer-events:auto; box-shadow:inset 0 -4px #41577260,0 2px 3px #02060d80;
        min-width:var(--size); height:var(--size); text-transform:uppercase;
      }
      #touch-pad .tools button {height:clamp(44px,11vmin,60px);padding:0 9px}
      #touch-pad .motion {display:grid;grid-template-columns:repeat(2,var(--size))}
      #touch-pad .motion button {display:grid;place-content:center;justify-items:center;gap:2px}
      #touch-pad svg {width:calc(var(--size)*.41);height:calc(var(--size)*.41);pointer-events:none}
      #touch-pad button[data-code="KeyW"] {grid-column:span 2;justify-self:center;width:var(--size)}
      #touch-pad button[data-code="Space"] {grid-column:2}
      #touch-pad .amber {color:#ffc277;border-color:#dd9651}
      #touch-pad .mint {color:#77ffed;border-color:#56c4ba}
      #touch-pad button.down {background:#79ece0;color:#05121f;transform:translateY(2px)}
      #touch-pad .danger {color:#ffb28c;border-color:#bc704d}
      #touch-pad .danger.down {background:#af4228;color:white}
      #touch-pad .danger.down::after {content:'';position:absolute;left:0;bottom:0;height:4px;background:#ffe1aa;animation:hold ${holdMs}ms linear forwards}
      @keyframes hold {from{width:0} to{width:100%}}
      #touch-pad aside {display:none}
      @media (max-aspect-ratio: 3/2) {
        #touch-pad {--size:clamp(44px,11.5vmin,82px); --edge:2vmin}
        #touch-pad button[data-code="KeyW"] {justify-self:start}
        #touch-pad .tools button {height:clamp(44px,8vmin,56px)}
      }
      @media (orientation:portrait) {
        #touch-pad aside {position:absolute;inset:0;background:radial-gradient(circle at center,#182944,#070f1c);display:grid;
          place-content:center;gap:16px;text-align:center;color:#83feeb;
          font: bold clamp(14px,4vw,26px) 'JetBrains Mono',monospace;pointer-events:auto}
        #touch-pad strong {color:#ffb65e;letter-spacing:4px;font-size:1.6em}
      }
    </style>
    <section class="port tools"></section>
    <section class="starboard tools"></section>
    <section class="port motion"></section>
    <section class="starboard motion"></section>
    <aside><strong>UNDERHOLD</strong>Turn your device sideways to play</aside>`;

  function button(group, code, name, color = '', path = '') {
    const el = document.createElement('button');
    el.dataset.code = code;
    el.className = color;
    el.textContent = name;
    if (path) el.insertAdjacentHTML('afterbegin',
      `<svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2.6"><path d="${path}"/></svg>`);
    pad.querySelectorAll('section')[group].append(el);
  }
  button(0,'KeyJ','Log');
  button(0,'KeyE','Shop / Send','mint');
  button(1,'KeyC','Cable','mint');
  button(1,'KeyB','Build');
  button(1,'KeyR','Hold SOS','danger');
  button(2,'KeyW','Jet','mint','M4 12L12 4L20 12M4 21L12 13L20 21');
  button(3,'Space','Jump','','M5 11L12 4L19 11M12 4V17M5 21H19');
  button(2,'KeyA','Left','','M14 3L5 12L14 21M6 12H22');
  button(2,'KeyD','Right','','M10 3L19 12L10 21M18 12H2');
  button(3,'KeyF','Drill','amber','M2 5H10V19H2ZM10 8L22 12L10 16');
  button(3,'KeyS','Dig','amber','M4 3L12 11L20 3M4 12L12 20L20 12');

  // Route input through the same physical codes the Sindri player uses.
  function key(code, down) {
    canvas.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', {
      code, key: code === 'Space' ? ' ' : code.slice(-1).toLowerCase(),
      bubbles: true, cancelable: true,
    }));
  }
  const fingers = new Map();
  // A pending rescue must be cancellable by dragging out. Movement can
  // slide directly between directions without lifting the steering thumb.
  function press(el, id, time) {
    fingers.set(id, el);
    if (el.classList.contains('down')) return;
    el.classList.add('down');
    const code = el.dataset.code;
    if (code === 'KeyR') el.started = time;
    else key(code,true);
  }
  function release(id, up) {
    const el = fingers.get(id);
    if (!el) return;
    fingers.delete(id);
    if ([...fingers.values()].includes(el)) return;
    el.classList.remove('down');
    const code = el.dataset.code;
    if (code === 'KeyR') {
      // Commit only on a deliberate lift. A delayed frame must never turn
      // cancellation, focus loss or a quick tap into lost cargo.
      if (!up || up.timeStamp - el.started < holdMs ||
          document.elementFromPoint(up.clientX, up.clientY) !== el) return;
      key(code, true);
    }
    key(code, false);
  }
  pad.addEventListener('pointerdown', e => {
    const el = e.target.closest('button');
    if (!el) return;
    e.preventDefault();
    pad.setPointerCapture(e.pointerId);
    press(el,e.pointerId,e.timeStamp);
  });
  pad.addEventListener('pointermove', e => {
    const el = fingers.get(e.pointerId);
    if (!el) return;
    const {left,right,top,bottom} = el.getBoundingClientRect();
    const {clientX:x,clientY:y} = e;
    const slack = el.dataset.code === 'KeyR' ? 3 : 10;
    if (x >= left-slack && x <= right+slack && y >= top-slack && y <= bottom+slack) return;
    release(e.pointerId);
    const next = document.elementFromPoint(x,y)?.closest('button');
    if (next && el.closest('.port.motion')?.contains(next)) press(next,e.pointerId,e.timeStamp);
  });
  pad.addEventListener('pointerup', e => release(e.pointerId, e));
  for (const event of ['pointercancel','lostpointercapture'])
    pad.addEventListener(event, e => release(e.pointerId));
  // Clear captured presses before a tablet reflows.
  const releaseAll = () => [...fingers.keys()].forEach(release);
  for (const event of ['blur','pagehide','orientationchange'])
    window.addEventListener(event,releaseAll);
  matchMedia('(orientation: portrait)').addEventListener('change',releaseAll);
  document.addEventListener('visibilitychange',releaseAll);
  pad.addEventListener('contextmenu',e => e.preventDefault());
  window.addEventListener('sindri:ready', () => {
    document.body.append(pad);
    // The pinned player has no mobile-device query. Send a startup chord
    // for the touch prompts and tap targets. The pad lives only in this host.
    for (const code of ['KeyU','KeyM']) key(code,true);
    setTimeout(() => {
      for (const code of ['KeyM','KeyU']) key(code,false);
    },250);
  }, {once:true});
})();
