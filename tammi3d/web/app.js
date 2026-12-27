// This page only talks to the local Tammi 3D server. No credentials in the browser.
const $ = id => document.getElementById(id);
const all = selector => Array.from(document.querySelectorAll(selector));
const strings = {
  brand: ['Tammi', '탐미'],
  studio: ['Character studio', '캐릭터 제작실'],
  history: ['Recent', '최근 작업'],
  export: ['Export', '내보내기'],
  source: ['Reference', '입력 그림'], still: ['Front render', '정면 렌더'],
  four: ['Four views', '네 방향'],
  front: ['Front', '정면'], right: ['Right', '오른쪽'], back: ['Back', '뒷면'], left: ['Left', '왼쪽'],
  rotate: ['Spin', '자동 회전'], wave: ['Wave', '손 인사'], blink: ['Blink', '눈 깜빡임'],
  drag: ['Drag to rotate', '드래그로 회전'],
  create: ['Create a character', '캐릭터 만들기'],
  atelier: ['Custom model', '정밀 모델링'],
  draft: ['Quick draft', '빠른 초안'],
  intro: ['Start with one full-body drawing. Your coding AI will sculpt the details and check all four views.', '전신 그림 한 장으로 작업 폴더를 준비하세요. 내 코딩 AI로 그림에 맞춰 모델링하고 네 방향을 검수합니다.'],
  draftIntro: ['Uses a generic rig and preset shapes for a rough preview. Face, clothing and proportions can differ.', '공통 뼈대와 정해진 형태로 만드는 간단한 미리보기입니다. 얼굴, 의상과 비율이 원화와 다를 수 있어요.'],
  prepare: ['Prepare project', '정밀 작업 시작'],
  preparing: ['Preparing folder…', '작업 폴더 준비 중…'],
  privateProject: ['Your drawing stays on this PC until you share it with your coding AI. Check its image access and pricing.', '여기서는 그림을 이 PC에만 저장합니다. 코딩 AI에 작업을 맡기기 전에 이미지 전송 범위와 요금을 확인하세요.'],
  prepared: ['Project prepared', '작업 폴더 준비 완료'],
  instructions: ['Open this folder in a coding assistant that can view images and edit files, such as Codex or Claude Code. Paste the request below to start modeling.', 'Codex나 Claude Code처럼 그림을 보고 파일을 수정할 수 있는 코딩 AI에서 이 폴더를 열고 아래 요청문을 붙여 넣으세요.'],
  pathLabel: ['Project folder', '작업 폴더'],
  promptLabel: ['Request for your coding AI', '코딩 AI에 보낼 요청문'],
  copy: ['Copy request', '요청문 복사'],
  copied: ['Copied. Paste it into your coding AI.', '복사했어요. 코딩 AI에 붙여 넣으세요.'],
  copyHelp: ['Select the text above and copy it manually.', '위 내용을 선택해 직접 복사하세요.'],
  check: ['Check now', '결과 확인'],
  waiting: ['The completed model will open here automatically.', '모델이 완성되면 이 화면에 자동으로 열립니다.'],
  pending: ['No finished model yet. Make sure you started the task in your coding AI.', '아직 완성된 모델이 없어요. 코딩 AI에 요청을 보냈는지 확인하세요.'],
  backToStart: ['Back to setup', '작업 설정으로 돌아가기'],
  codex: ['Copy a Codex CLI command', 'Codex CLI 명령으로 시작'],
  launch: ['Open in Codex', 'Codex 창에서 시작'],
  launchInfo: ['Start in Codex below or open this folder in another coding AI and paste the request.', '아래에서 Codex를 시작하거나, 다른 코딩 AI에서 이 폴더를 열고 요청문을 붙여 넣으세요.'],
  codexPrivacy: ['Your drawing will be sent to your Codex account. Usage limits and charges may apply. Review code before you allow it to run.', '내 Codex 계정으로 원화가 전송되며 요금과 사용량 한도가 적용될 수 있어요. 실행을 승인하기 전에 코드를 검토하세요.'],
  inTerminal: ['Check the Codex window for progress and approval requests.', 'Codex 창에서 작업 상황과 승인 요청을 확인하세요.'],
  codexNote: ['Alternatively, review this command and run it in PowerShell on Windows or a terminal on macOS/Linux to start Codex. Check permission requests there.', '대신 이 명령을 확인하고 Windows PowerShell 또는 macOS·Linux 터미널에 붙여 넣어 Codex를 시작해도 됩니다. 권한 요청은 터미널에서 확인하세요.'],
  copyCommand: ['Copy command', '명령 복사'],
  commandCopied: ['Copied for your terminal.', '터미널에 붙여 넣으세요.'],
  poseStudio: ['Pose Studio · Korean controls', '포즈 스튜디오'],
  designFiles: ['Modeling source', '모델링 소스'],
  pick: ['Drop, paste or choose a picture', '그림 놓기, 붙여넣기 또는 선택'],
  formats: ['PNG, JPG, WebP  ·  16 MB', 'PNG, JPG, WebP  ·  16 MB'],
  provider: ['Your AI', '사용할 AI'],
  more: ['Generation options', '제작 옵션'],
  model: ['Model override (optional)', '모델 직접 지정 (선택)'],
  default: ['Provider default', '제공자 기본값'],
  review: ['Review all four sides with AI', 'AI로 앞뒤와 양옆 검토'],
  blend: ['Also export a Blender project', 'Blender 편집 파일도 만들기'],
  missingBlend: ['Blender not detected on this computer.', '이 컴퓨터에서 Blender를 찾지 못했습니다.'],
  generate: ['Generate quick draft', '빠른 초안 만들기'],
  demo: ['Open sample · No AI needed', '예시 보기 · AI 필요 없음'],
  follow: ['Follow', '제작자 팔로우'],
  close: ['Close', '닫기'], help: ['How it works', '사용 방법'],
  zoomIn: ['Zoom in', '확대'], zoomOut: ['Zoom out', '축소'], reset: ['Reset view', '화면 초기화'],
  opening: ['Opening the model…', '모델을 여는 중…'], full: ['Open full size', '원본 크기로 보기'],
  remove: ['Remove input', '선택한 그림 지우기'],
  remote: ['Generating sends your picture to the selected AI. Reviews also send renders. Your plan’s costs and limits apply.',
           '제작할 때 그림을 선택한 AI에 전송합니다. 검토 시 렌더 이미지도 보냅니다. 이용 요금과 한도는 내 AI 계정에 따라 달라요.'],
  local: ['Generation sends the picture to the configured model endpoint. Review also sends the rendered views.',
          '제작할 때 설정한 모델 주소로 그림을 보냅니다. 검토 시 렌더 이미지도 전송합니다.'],
  ready: ['Ready', '완료'], queued: ['Queued', '준비 중'], design: ['Designing the parts', '부품 설계 중'],
  sculpt: ['Building the model', '입체 모델링 중'], reviewing: ['AI review of all four views', 'AI로 네 방향 검토'],
  render: ['Rendering the views', '네 방향 렌더링 중'], exportFiles: ['Packing the files', '파일 저장 중'],
  working: ['Generating…', '제작 중…'], loading: ['Loading…', '불러오는 중…'],
  empty: ['No saved models yet. Your finished characters will appear here.', '완성한 캐릭터가 여기에 표시됩니다.'],
  sample: ['Sample', '예시'], input: ['Input', '입력'], result: ['Model', '모델'],
  pipra: ['Pipra', '피프라'], fallback: ['Character', '캐릭터'],
  choose: ['Choose one PNG, JPG or WebP file, at least 48 pixels per side and up to 16 MB and 24 megapixels.',
           '가로와 세로 모두 48픽셀 이상, 16MB·2,400만 화소 이하의 PNG, JPG, WebP 파일 하나를 선택하세요.'],
  needsAI: ['Set up an AI provider and restart Tammi 3D to generate. You can explore the sample now.',
            'AI 연결을 설정하고 탐미 3D를 다시 시작하세요. 예시는 지금 바로 볼 수 있습니다.'],
  server: ['Could not reach the local Tammi 3D server. Check the terminal and refresh.',
           '로컬 탐미 3D 서버에 연결할 수 없습니다. 실행 창을 확인하고 새로 고쳐 주세요.'],
  glError: ['The 3D preview could not open. Try a WebGL 2 browser. Use Export to get the available files.',
            '3D 미리보기를 열지 못했습니다. WebGL 2 지원 브라우저를 사용하세요. 내보내기에서 파일을 받을 수 있어요.'],
  imageError: ['Could not open this image.', '이미지를 표시할 수 없습니다.'],
  jobError: ['Generation failed. Check your provider settings and try again.', '제작하지 못했습니다. AI 설정을 확인한 후 다시 시도하세요.'],
  glb: ['Rigged model', '리깅한 모델'], vrm: ['Avatar', '아바타'], project: ['Blender project', 'Blender 편집 파일'],
  recipe: ['Part design', '부품 설계도'], html: ['Standalone viewer', '독립 뷰어'],
  triangles: ['triangles', '삼각형'], bones: ['bones', '뼈'], meshes: ['meshes', '메시'],
  h1: ['1. Select one drawing', '1. 원화 선택'],
  p1: ['Use a clean background. Include the full head, hands and feet. Click the image to replace it or paste from your clipboard.',
       '단순한 배경에 머리부터 손발까지 보이도록 준비하세요. 그림을 눌러 교체하거나 클립보드에서 붙여 넣을 수 있어요.'],
  h2: ['2. Model with your coding AI', '2. 코딩 AI로 모델링'],
  p2: ['Prepare a project. Open its folder in a coding AI with image access and paste the supplied request. It can model individual surfaces in the drawing’s pixel coordinates, render, inspect and revise them. Quick draft uses a simpler preset rig.', '정밀 작업을 시작한 뒤 이미지 인식이 가능한 코딩 AI에서 작업 폴더를 열고 요청문을 붙여 넣으세요. 원화의 픽셀 좌표에 맞춰 부위별 곡면을 만들고 렌더를 확인해 수정하는 방식입니다. 빠른 초안은 간단한 공통 뼈대를 사용합니다.'],
  h3: ['3. Check the result', '3. 결과 확인'],
  shortcuts: ['Keyboard · V switches between original and 3D. Use ← and → for quarter turns, R to spin and 0 to reset.',
              '단축키 · V 원본과 3D 전환, ← → 90도씩 회전, R 자동 회전, 0 화면 초기화'],
  p3: ['Hidden sides are inferred. Check all four views and run the wave before export. Finished work stays on this computer. The bundled sample has its own hand-authored design.',
       '보이지 않는 부분은 추정합니다. 네 방향과 손 인사를 확인한 뒤 파일을 내보내세요. 결과는 이 컴퓨터에 저장됩니다. 예시는 직접 설계한 모델이에요.']
};
let lang = navigator.language.startsWith('ko') ? 1 : 0;
try {
  const saved = localStorage.getItem('tammi3d-language') ?? localStorage.getItem('orbit-language');
  if (saved === 'en' || saved === 'ko') lang = Number(saved === 'ko');
} catch {}
const t = key => strings[key === 'source' && current?.sourceKind === 'render' ? 'still' : key]?.[lang] || key;
const pressed = (el, yes) => el.setAttribute('aria-pressed', String(yes));
const fmt = n => Number(n).toLocaleString(lang ? 'ko-KR' : 'en-US');
let config, selected, current, task, viewer, active = false, ticket = 0, inputTicket = 0;
let draft = false, pendingJob = null, pollTimer;
const provider = () => config?.providers?.find(item => item.id === $('provider').value);
const isDraft = job => job?.provider && !['sample','atelier'].includes(job.provider);
const jobName = j => j.id === 'demo' ? t('pipra') : String(j.name || t('fallback'));

function localURL(path) {
  if (!path || typeof path !== 'string') throw new Error(t('server'));
  const u = new URL(path, location.origin);
  if (u.origin !== location.origin || u.protocol !== location.protocol) throw new Error(t('server'));
  return u.href;
}
async function api(path, body) {
  const options = body ? {
    method:'POST', body:JSON.stringify(body),
    headers:{'Content-Type':'application/json','X-Tammi3D-Token':config.token}
  } : {};
  let result, response;
  try {
    response = await fetch(localURL(path), {cache:'no-store', ...options});
    result = await response.json();
  } catch { throw new Error(t('server')); }
  if (!response.ok) throw new Error(result.error || t('server'));
  return result;
}
function tell(message, where = 'notice') {
  $(where).textContent = String(message || '');
  $(where).hidden = !message;
}
function translate() {
  document.documentElement.lang = lang ? 'ko' : 'en';
  document.title = t('brand') + ' 3D · ' + t('studio');
  $('language').textContent = lang ? 'EN' : '한국어';
  all('[data-t]').forEach(el => { el.textContent = t(el.dataset.t); });
  all('[data-title]').forEach(el => {
    el.title = t(el.dataset.title);
    el.setAttribute('aria-label', el.title);
  });
  dropLabel();
  showName();
  updateOptions();
  updateProgress();
  syncHandoff();
}
function showName() {
  document.querySelector('[data-t="source"]').textContent = t('source');
  $('tag').textContent = current ? t(current.id === 'demo' ? 'sample' : isDraft(current) ? 'draft' : 'result') : (selected || pendingJob) ? t('input') : '';
  $('title').textContent = current ? jobName(current) : selected?.name || pendingJob?.name || '';
}
function updateOptions() {
  const p = provider();
  const any = config?.providers?.some(item => item.available);
  $('availability').textContent = p && !p.available
    ? (p.reason || t('needsAI')) : any || !config ? '' : t('needsAI');
  $('availability').classList.toggle('warn', !p?.available);
  $('model').placeholder = p?.model || t('default');
  $('blend').disabled = active || !config?.blend;
  $('missingBlend').hidden = Boolean(config?.blend);
  $('privacy').textContent = t(draft ? (p?.remote === false ? 'local' : 'remote') : 'privateProject');
  $('intro').textContent = t(draft ? 'draftIntro' : 'intro');
  $('intro').classList.toggle('caution', draft);
  $('draftOptions').hidden = !draft;
  pressed($('draft'), draft);
  pressed($('atelier'), !draft);
  $('generate').disabled = active || !config || (draft && !p?.available) || !selected;
  $('generate').querySelector('span').textContent = t(draft ? (active ? 'working' : 'generate') : (active ? 'preparing' : 'prepare'));
}
function updateProgress() {
  $('task').hidden = !task || task.stage === 'error';
  if (!task) return;
  const stage = task.stage === 'export' ? 'exportFiles' : task.stage === 'review' ? 'reviewing' : task.stage;
  $('phase').textContent = strings[stage] ? t(stage) : t('working');
  const n = Math.max(0, Math.min(100, Math.round(task.progress || 0)));
  $('percentage').textContent = n + '%';
  $('progress').value = n;
  $('report').textContent = task.stage === 'ready' ? jobName(task) : task.message || '';
}
function busy(on) {
  active = on;
  $('make').setAttribute('aria-busy', String(on));
  for (const id of ['atelier','draft','file','drop','clear','history','demo','model','provider','review']) $(id).disabled = on;
  updateOptions();
}
function initProviders(data) {
  config = data;
  for (const item of data.providers || []) {
    const option = new Option(item.label, item.id);
    $('provider').add(option);
  }
  let choice = data.providers?.find(item => item.available);
  try {
    const saved = localStorage.getItem('tammi3d-provider') ?? localStorage.getItem('orbit-provider');
    choice = data.providers?.find(item => item.id === saved && item.available) || choice;
  } catch {}
  if (choice) $('provider').value = choice.id;
  updateOptions();
}
$('provider').onchange = () => {
  $('model').value = '';
  try { localStorage.setItem('tammi3d-provider', $('provider').value); } catch {}
  updateOptions();
};
$('language').onclick = () => {
  lang = 1 - lang;
  try { localStorage.setItem('tammi3d-language', lang ? 'ko' : 'en'); } catch {}
  translate();
};

// All view modes use the same model instance until the user changes characters.
async function createViewer() {
  const {THREE, GLTFLoader, OrbitControls} = await import('/vendor/three.js');
  const el = $('canvas');
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .001, 200);
  camera.position.set(0, 0, 5);
  const renderer = new THREE.WebGLRenderer({alpha:true, antialias:true});
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  el.append(renderer.domElement);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false;
  controls.minZoom = .65;
  controls.maxZoom = 4;
  controls.autoRotateSpeed = -2.6;
  controls.minPolarAngle = .2;
  controls.maxPolarAngle = Math.PI - .2;
  const loader = new GLTFLoader();
  const hemi = new THREE.HemisphereLight(0xfffbef,0x7f7664,1.6);
  const key = new THREE.DirectionalLight(0xffeed8,2.1);
  key.position.set(-3,4,5);
  scene.add(hemi, key);
  let model, dims, mixer, action, blinks = [], blinking = null, changed = true;
  function frame() {
    const w = el.clientWidth, h = el.clientHeight;
    if (!dims || !w || !h) return;
    const size = Math.max(dims.y * 1.035, Math.max(dims.x, dims.z) * 1.19 * h/w);
    camera.left = -size * w/h / 2;
    camera.right = -camera.left;
    camera.top = size/2;
    camera.bottom = -camera.top;
    camera.updateProjectionMatrix();
    renderer.setSize(w,h,false);
    renderer.domElement.style.width = renderer.domElement.style.height = '100%';
    changed = true;
  }
  new ResizeObserver(frame).observe(el);
  function updateAngle() {
    const heading = (Math.round(-controls.getAzimuthalAngle() * 180/Math.PI) + 360) % 360;
    $('degrees').textContent = heading + '°';
    for (const el of all('[data-bearing]')) pressed(el, heading === +el.dataset.bearing);
    $('stage').classList.toggle('zoomed', Math.abs(camera.zoom - 1) > .02 || Math.abs(controls.getPolarAngle() - Math.PI/2) > .05);
    changed = true;
  }
  controls.addEventListener('change', updateAngle);
  controls.addEventListener('start', () => spin(false));
  function spin(on) {
    controls.autoRotate = on;
    pressed($('rotate'), on);
  }
  function face(angle) {
    spin(false);
    const r = -angle * Math.PI/180;
    camera.position.set(Math.sin(r)*5, controls.target.y, Math.cos(r)*5);
    controls.update();
    updateAngle();
  }
  function wave(on) {
    if (!action) return;
    if (on) action.reset().play();
    else { action.stop(); mixer.update(0); }
    pressed($('wave'), on);
    changed = true;
  }
  function reset() {
    wave(false);
    camera.zoom = 1;
    camera.updateProjectionMatrix();
    face(0);
  }
  $('rotate').onclick = () => spin(!controls.autoRotate);
  $('wave').onclick = () => wave(!action?.isRunning());
  $('blink').onclick = () => { blinking = performance.now(); };
  $('reset').onclick = reset;
  all('[data-bearing]').forEach(btn => btn.onclick = () => face(+btn.dataset.bearing));
  for (const [name, factor] of [['zoomIn',1.2],['zoomOut',1/1.2]]) {
    $(name).onclick = () => {
      camera.zoom = Math.max(controls.minZoom, Math.min(controls.maxZoom, camera.zoom*factor));
      camera.updateProjectionMatrix();
      updateAngle();
    };
  }
  let last = performance.now();
  function tick(time) {
    requestAnimationFrame(tick);
    const dt = Math.max(0, Math.min(.06, (time-last)/1000));
    last = time;
    if (!model || el.clientWidth === 0) return;
    if (action?.isRunning()) {
      mixer.update(dt);
      if (!action.isRunning()) wave(false);
      changed = true;
    }
    if (blinking !== null) {
      const u = Math.min(1, (time-blinking)/370);
      const weight = Math.min(1, Math.sin(Math.PI * u) * 1.4);
      for (const [mesh, idx] of blinks) mesh.morphTargetInfluences[idx] = u >= 1 ? 0 : weight;
      if (u >= 1) blinking = null;
      changed = true;
    }
    if (controls.autoRotate) controls.update(dt);
    if (changed) {
      renderer.render(scene,camera);
      changed = false;
    }
  }
  requestAnimationFrame(tick);
  function free(root) {
    root.traverse(obj => {
      obj.geometry?.dispose();
      obj.skeleton?.dispose();
      for (const mat of [].concat(obj.material || [])) {
        mat.map?.dispose();
        mat.dispose();
      }
    });
  }
  function clear() {
    spin(false);
    if (!model) return;
    mixer.stopAllAction();
    mixer.uncacheRoot(model);
    scene.remove(model);
    free(model);
    model = mixer = action = dims = blinking = null;
    blinks = [];
    renderer.clear();
  }
  async function load(url, id) {
    const result = await loader.loadAsync(localURL(url));
    if (id !== ticket) { free(result.scene); return; }
    clear();
    model = result.scene;
    model.updateMatrixWorld(true);
    const bounds = new THREE.Box3().setFromObject(model, true);
    dims = bounds.getSize(new THREE.Vector3());
    model.position.x -= (bounds.min.x + bounds.max.x) / 2;
    model.position.y -= (bounds.min.y + bounds.max.y) / 2;
    model.position.z -= (bounds.min.z + bounds.max.z) / 2;
    model.traverse(obj => {
      if (obj.isMesh) obj.frustumCulled = false;
      for (const [name, idx] of Object.entries(obj.morphTargetDictionary || {})) {
        if (/^blink/i.test(name)) blinks.push([obj,idx]);
      }
    });
    scene.add(model);
    mixer = new THREE.AnimationMixer(model);
    const clip = result.animations[0];
    if (clip) {
      action = mixer.clipAction(clip);
      action.setLoop(THREE.LoopOnce,1);
      action.clampWhenFinished = true;
    }
    $('wave').disabled = !action;
    $('blink').disabled = !blinks.length;
    reset();
    frame();
  }
  window.addEventListener('keydown', event => {
    if (!model || $('modal').open || active || event.ctrlKey || event.altKey || event.metaKey) return;
    if (event.target.closest('input,select,textarea,[contenteditable]')) return;
    const key = event.key.toLowerCase();
    if (key === 'v' && current?.files?.source) {
      switchView($('stage').dataset.mode === 'glb' ? 'source' : 'glb');
      return;
    }
    if ($('stage').dataset.mode !== 'glb') return;
    if (key === 'r') spin(!controls.autoRotate);
    if (key === '0') reset();
    if (key === 'arrowleft' || key === 'arrowright') {
      event.preventDefault();
      const quarter = Math.round(-controls.getAzimuthalAngle() * 2/Math.PI);
      face(90 * (quarter + (key === 'arrowright' ? 1 : -1)));
    }
  });
  return {load, clear, frame, spin};
}

function clearWork() {
  closeHandoff();
  ++ticket;
  current = task = null;
  viewer?.clear();
  tell('');
  tell('', 'stageError');
  $('curtain').hidden = true;
  $('stage').classList.add('noModel');
  $('download').disabled = true;
  $('art').removeAttribute('src');
  updateProgress();
}
function switchView(view) {
  const files = current?.files || pendingJob?.files || {};
  const item = files[view] || (view === 'source' && !current && selected?.image);
  $('stage').dataset.mode = view;
  for (const button of all('[data-view]')) {
    pressed(button, button.dataset.view === view);
    button.disabled = !files[button.dataset.view] ||
      (button.dataset.view === 'glb' && $('stage').classList.contains('noModel'));
  }
  const showArt = view !== 'glb' && Boolean(item);
  $('expandArt').hidden = !showArt || !files[view];
  $('art').hidden = !showArt;
  if (showArt) {
    viewer?.spin(false);
    if (files[view]) $('expandArt').href = localURL(item);
    $('art').alt = view === 'source' && selected && !current ? selected.name : t(view);
    $('art').src = files[view] ? localURL(item) : item;
  } else viewer?.frame();
}
$('art').onerror = () => {
  if ($('art').hasAttribute('src')) tell(t('imageError'),'stageError');
};
all('[data-view]').forEach(el => el.onclick = () => switchView(el.dataset.view));

async function openJob(job, scroll = false) {
  clearWork();
  const id = ticket;
  current = job;
  showName();
  $('curtain').hidden = false;
  $('download').disabled = false;
  switchView('glb');
  if (scroll && innerWidth <= 820) window.scrollTo({top:0});
  try {
    viewer ??= await createViewer();
    if (id !== ticket) return;
    await viewer.load(job.files.glb,id);
    if (id !== ticket) return;
    $('stage').classList.remove('noModel');
    switchView('glb');
  } catch {
    if (id !== ticket) return;
    $('stage').classList.add('noModel');
    switchView(job.files.four ? 'four' : 'source');
    tell(t('glError'),'stageError');
  } finally {
    if (id === ticket) $('curtain').hidden = true;
  }
  if (Array.isArray(job.warnings)) tell(job.warnings.join('\n'));
}

async function openDemo(scroll = true) {
  if (active) return;
  const id = ++ticket;
  try {
    $('curtain').hidden = false;
    const j = await api('/api/jobs/demo');
    if (ticket === id) {
      const previous = $('notice').textContent;
      await openJob(j,scroll);
      if (!scroll && previous && ticket === id + 1) tell(previous);
    }
  } catch (err) {
    if (ticket === id) {
      $('curtain').hidden = true;
      tell(err.message,'stageError');
    }
  }
}
$('demo').onclick = () => openDemo();
function dropLabel() {
  $('dropLabel').textContent = selected?.name || t('pick');
  $('formats').textContent = selected ? selected.size : t('formats');
  $('sticker').toggleAttribute('hidden', Boolean(selected));
  $('preview').hidden = !selected;
}
$('drop').onclick = () => $('file').click();
$('clear').onclick = () => {
  ++inputTicket;
  $('file').value = '';
  selected = null;
  $('preview').removeAttribute('src');
  tell('');
  dropLabel();
  updateOptions();
  if (!current) openDemo(false);
};
function readFile(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error(t('choose')));
    reader.readAsDataURL(file);
  });
}
async function accept(files) {
  if (active || !files.length) return;
  const req = ++inputTicket;
  const file = files[0];
  try {
    if (files.length !== 1 || !/^image\/(png|jpeg|webp)$/i.test(file.type)
        || file.size > 16*1024**2 || !file.size) throw new Error();
    const image = await readFile(file);
    const picture = new Image();
    picture.src = image;
    await picture.decode();
    if (Math.min(picture.width, picture.height) < 48 || picture.width * picture.height > 24000000) throw new Error();
    if (req !== inputTicket || active) return;
    selected = {
      image, name:file.name,
      size:picture.width + ' × ' + picture.height + ' px  ·  ' + (file.size/1024**2).toFixed(2) + ' MB'
    };
    $('preview').src = image;
    clearWork();
    dropLabel();
    showName();
    switchView('source');
    updateOptions();
  } catch {
    if (req !== inputTicket || active) return;
    if (selected) $('clear').click();
    tell(t('choose'));
  }
}
$('file').onchange = e => {
  accept(Array.from(e.target.files));
  e.target.value = '';
};
window.addEventListener('paste',e => {
  if (e.clipboardData?.files.length) {
    e.preventDefault();
    accept(e.clipboardData.files);
  }
});
window.addEventListener('dragover', e => {
  e.preventDefault();
  if (e.dataTransfer.types.includes('Files') && !active) document.body.classList.add('dragging');
});
window.addEventListener('dragleave', e => {
  if (!e.relatedTarget) document.body.classList.remove('dragging');
});
window.addEventListener('drop', e => {
  e.preventDefault();
  document.body.classList.remove('dragging');
  accept(e.dataTransfer.files);
});
// Custom modeling is a local coding project. Preparing a folder and
// opening a terminal are separate user actions. Only a real build produces a model.
for (const mode of ['atelier','draft']) $(mode).onclick = () => {
  if (active || pendingJob || draft === (mode === 'draft')) return;
  draft = mode === 'draft';
  task = null;
  updateProgress();
  tell('');
  updateOptions();
};

function syncHandoff() {
  const job = pendingJob;
  $('make').hidden = $('workflow').hidden = $('intro').hidden = !!job;
  $('handoff').hidden = !job;
  document.querySelector('h1').textContent = t(job ? 'prepared' : 'create');
  $('copyResult').textContent = $('cmdFeedback').textContent = '';
  if (!job) return;
  const canLaunch = !!(job.codex && job.launch);
  document.querySelector('[data-t="instructions"]').textContent = t(canLaunch ? 'launchInfo' : 'instructions');
  $('workFolder').textContent = job.folder;
  $('request').value = job.prompt[lang ? 'ko' : 'en'];
  $('codexOption').hidden = !(job.codex && job.command);
  $('command').textContent = job.command || '';
  $('codexLaunch').hidden = !canLaunch;
  $('launch').disabled = !!(job.launched || job.launching);
  $('launched').textContent = job.launched ? t('inTerminal') : '';
  $('checkStatus').textContent = t('waiting');
}
function closeHandoff() {
  clearTimeout(pollTimer);
  pendingJob = null;
  try { sessionStorage.removeItem('tammi3d-prepared'); } catch {}
  $('codexOption').open = false;
  syncHandoff();
}

async function checkProject(manual = false) {
  const project = pendingJob;
  if (!project || project.checking) return;
  clearTimeout(pollTimer);
  project.checking = $('check').disabled = true;
  try {
    const status = await api('/api/jobs/' + encodeURIComponent(project.id));
    if (project !== pendingJob) return;
    if (status.stage === 'ready') {
      await openJob(status,true);
      return;
    }
    if (status.stage === 'error') throw new Error(status.error || status.message || t('jobError'));
    if (!project.launching && typeof status.launched === 'boolean') {
      project.launched = status.launched;
      $('launch').disabled = project.launched;
      $('launched').textContent = project.launched ? t('inTerminal') : '';
    }
    $('checkStatus').textContent = t(manual ? 'pending' : 'waiting');
  } catch (error) {
    if (project === pendingJob) $('checkStatus').textContent = error.message || t('server');
  } finally {
    project.checking = false;
    if (project === pendingJob) {
      $('check').disabled = false;
      pollTimer = setTimeout(checkProject, 5500);
    }
  }
}
$('check').onclick = () => checkProject(true);
$('back').onclick = () => {
  closeHandoff();
  tell('');
  if (!selected) openDemo(false);
  else { showName(); switchView('source'); }
};
function openProject(job, restore = false) {
  if (!job?.id || !job.prompt?.ko || !job.prompt?.en || !job.folder) throw new Error(t('jobError'));
  if (restore) {
    ++inputTicket;
    selected = null;
    $('preview').removeAttribute('src');
    dropLabel();
  }
  clearWork();
  draft = false;
  pendingJob = job;
  try {
    sessionStorage.setItem('tammi3d-prepared', job.id);
  } catch {}
  $('check').disabled = false;
  showName();
  syncHandoff();
  switchView('source');
  updateOptions();
  $('handoff').parentElement.scrollTop = 0;
  if (innerWidth <= 820) $('handoff').parentElement.scrollIntoView({block:'start'});
  pollTimer = setTimeout(checkProject, 5500);
}
async function resumeProject(id) {
  const revision = ++ticket;
  try {
    const job = await api('/api/jobs/' + encodeURIComponent(id));
    if (revision !== ticket) return;
    if (job.stage === 'ready') await openJob(job,true);
    else openProject(job,true);
  } catch (error) {
    if (revision !== ticket) return;
    closeHandoff();
    tell(error.message || t('jobError'));
    if (!current && !selected) openDemo(false);
  }
}
async function prepareProject() {
  busy(true);
  tell('');
  try {
    const job = await api('/api/atelier', {
      image:selected.image, blend:!!(config.blend && $('blend').checked)
    });
    openProject(job);
  } catch (error) {
    tell(error.message || t('jobError'));
    $('notice').scrollIntoView({block:'nearest'});
  } finally {
    busy(false);
  }
}
$('launch').onclick = async () => {
  const project = pendingJob;
  if (!project?.codex || !project.launch || project.launched || project.launching) return;
  project.launching = $('launch').disabled = true;
  try {
    await api('/api/atelier/' + encodeURIComponent(project.id) + '/launch', {language:lang ? 'ko' : 'en'});
    project.launched = true;
    if (pendingJob === project) $('launched').textContent = t('inTerminal');
  } catch (error) {
    if (pendingJob === project) {
      $('launched').textContent = error.message || t('server');
      $('launch').disabled = false;
    }
  } finally {
    project.launching = false;
  }
};
async function copyText(field, feedback, message) {
  const el = $(field);
  const value = field === 'request' ? el.value : el.textContent;
  if (!pendingJob || !value) return;
  try {
    await navigator.clipboard.writeText(value);
    $(feedback).textContent = t(message);
  } catch {
    el.focus();
    if (el.select) el.select();
    else window.getSelection()?.selectAllChildren(el);
    $(feedback).textContent = t('copyHelp');
  }
}
$('copy').onclick = () => copyText('request','copyResult','copied');
$('copyCommand').onclick = () => copyText('command','cmdFeedback','commandCopied');

$('make').onsubmit = async event => {
  event.preventDefault();
  if (!selected || !config || active) return;
  if (!draft) return prepareProject();
  if (!provider()?.available) return;
  busy(true);
  clearWork();
  switchView('source');
  showName();
  task = {stage:'queued',progress:0};
  updateProgress();
  $('task').scrollIntoView({block:'nearest'});
  try {
    const {id} = await api('/api/jobs', {
      image:selected.image, provider:provider().id, model:$('model').value.trim(),
      review:$('review').checked, blend:$('blend').checked && config.blend
    });
    for (;;) {
      const status = await api('/api/jobs/' + encodeURIComponent(id));
      if (status.stage === 'error') throw new Error(status.error || status.message || t('jobError'));
      if (status.stage === 'ready') {
        await openJob(status,true);
        task = status;
        break;
      }
      task = status;
      updateProgress();
      await new Promise(r => setTimeout(r,1000));
    }
  } catch (err) {
    tell(err.message || t('jobError'));
    task = null;
    $('notice').scrollIntoView({block:'nearest'});
  } finally {
    busy(false);
    updateProgress();
  }
};

function showModal(title) {
  $('modalTitle').textContent = t(title);
  $('body').replaceChildren();
  $('modal').showModal();
}
function append(tag, text, parent = $('body')) {
  const el = document.createElement(tag);
  el.textContent = text;
  parent.append(el);
  return el;
}
$('done').onclick = () => $('modal').close();
$('helpBtn').onclick = () => {
  showModal('help');
  for (const i of [1,2,3]) {
    append('b', t('h'+i));
    append('p', t('p'+i));
  }
  append('small', t('shortcuts'));
};
$('download').onclick = () => {
  if (!current) return;
  showModal('export');
  append('b', (isDraft(current) ? t('draft') + ' · ' : '') + jobName(current));
  const stats = current.stats || {};
  const info = ['meshes','bones','triangles'].filter(k=>stats[k])
    .map(k=>fmt(stats[k])+' '+t(k)).join(' · ');
  if (info) append('p',info);
  if (current.files.design) append('p', lang ?
    '모델링 ZIP에는 입력 그림이 들어 있습니다. 모델과 뷰어에도 텍스처로 그림이 포함될 수 있어요. 공유 전에 확인하세요.' :
    'The source ZIP contains the drawing. Models and viewers may also embed it as a texture. Check before sharing.');
  for (const [key, label, type] of [
    ['glb','glb','GLB'], ['vrm','vrm','VRM'], ['blend','project','BLEND'],
    ['pose','poseStudio','HTML'], ['design','designFiles','ZIP'], ['four','four','PNG'], ['html','html','HTML'], ['recipe','recipe','JSON'], ['source','source','']
  ]) {
    if (!current.files[key]) continue;
    const url = localURL(current.files[key]);
    const row = append('a',t(label));
    row.href = url;
    row.download = '';
    row.className = 'row';
    append('small',type,row);
    row.append($('download').querySelector('svg').cloneNode(true));
  }
};
$('history').onclick = async () => {
  showModal('history');
  const hint = append('p',t('loading'));
  try {
    const jobs = await api('/api/history');
    if (!hint.isConnected || !$('modal').open) return;
    hint.textContent = jobs.length ? '' : t('empty');
    for (const job of jobs) {
      const row = append('button', (job.stage === 'prepared' ? t('prepared') + ' · ' : isDraft(job) ? t('draft') + ' · ' : '') + jobName(job));
      row.className = 'row';
      const date = new Date(job.created);
      if (!Number.isNaN(date.getTime())) append('small',date.toLocaleString(lang ? 'ko-KR':'en-US'),row);
      row.onclick = () => {
        $('modal').close();
        if (job.stage === 'prepared') resumeProject(job.id);
        else openJob(job,true);
      };
    }
  } catch (error) { hint.textContent = error.message; }
};

translate();
api('/api/config').then(initProviders).catch(e => tell(e.message));
let resumeId;
try { resumeId = sessionStorage.getItem('tammi3d-prepared'); } catch {}
if (resumeId) resumeProject(resumeId);
else openDemo(false);
