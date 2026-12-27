// This page only talks to the local Orbit server. No credentials in the browser.
const $ = id => document.getElementById(id);
const all = selector => Array.from(document.querySelectorAll(selector));
const strings = {
  studio: ['Character studio', '캐릭터 제작실'],
  history: ['Recent', '최근 작업'],
  export: ['Export', '내보내기'],
  source: ['Reference', '입력 그림'], still: ['Front render', '정면 렌더'],
  four: ['Four views', '네 방향'],
  front: ['Front', '정면'], right: ['Right', '오른쪽'], back: ['Back', '뒷면'], left: ['Left', '왼쪽'],
  rotate: ['Spin', '자동 회전'], wave: ['Wave', '손 인사'], blink: ['Blink', '눈 깜빡임'],
  drag: ['Drag to rotate', '드래그로 회전'],
  create: ['Create a character', '캐릭터 만들기'],
  intro: ['Start with one full-body illustration, facing forward.', '정면을 바라보는 전신 그림 한 장으로 시작하세요.'],
  pick: ['Drop, paste or choose a picture', '그림 놓기, 붙여넣기 또는 선택'],
  formats: ['PNG, JPG, WebP  ·  16 MB', 'PNG, JPG, WebP  ·  16 MB'],
  provider: ['Your AI', '사용할 AI'],
  more: ['Generation options', '제작 옵션'],
  model: ['Model override (optional)', '모델 직접 지정 (선택)'],
  default: ['Provider default', '제공자 기본값'],
  review: ['Review all four sides with AI', 'AI로 앞뒤와 양옆 검토'],
  blend: ['Also export a Blender project', 'Blender 편집 파일도 만들기'],
  missingBlend: ['Blender not detected on this computer.', '이 컴퓨터에서 Blender를 찾지 못했습니다.'],
  generate: ['Generate 3D', '3D 만들기'],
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
  courier: ['Pip the Sky Courier', '하늘 배달부 핍'], fallback: ['Character', '캐릭터'],
  choose: ['Choose one PNG, JPG or WebP file under 16 MB and 24 megapixels.',
           '16MB, 2,400만 화소 이하의 PNG, JPG, WebP 파일 하나를 선택하세요.'],
  needsAI: ['Set up an AI provider and restart Orbit to generate. You can explore the sample now.',
            'AI 연결을 설정하고 Orbit을 다시 시작하세요. 예시는 지금 바로 볼 수 있습니다.'],
  server: ['Could not reach the local Orbit server. Check the terminal and refresh.',
           '로컬 Orbit 서버에 연결할 수 없습니다. 실행 창을 확인하고 새로 고쳐 주세요.'],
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
  h2: ['2. Connect your AI', '2. AI 연결'],
  p2: ['Set up a supported CLI or model as described in the README, then restart Orbit. Keep credentials in the local environment. A review may use additional model calls.',
       'README에 따라 CLI나 모델을 설정하고 Orbit을 다시 시작하세요. 키는 로컬 환경에서 관리합니다. AI 검토에는 추가 호출이 필요할 수 있어요.'],
  h3: ['3. Check the result', '3. 결과 확인'],
  shortcuts: ['Keyboard · V switches between original and 3D. Use ← and → for quarter turns, R to spin and 0 to reset.',
              '단축키 · V 원본과 3D 전환, ← → 90도씩 회전, R 자동 회전, 0 화면 초기화'],
  p3: ['Hidden sides are inferred. Check all four views and run the wave before export. Finished work stays on this computer. The bundled sample has its own hand-authored design.',
       '보이지 않는 부분은 추정합니다. 네 방향과 손 인사를 확인한 뒤 파일을 내보내세요. 결과는 이 컴퓨터에 저장됩니다. 예시는 직접 설계한 모델이에요.']
};
let lang = navigator.language.startsWith('ko') ? 1 : 0;
try {
  const saved = localStorage.getItem('orbit-language');
  if (saved === 'en' || saved === 'ko') lang = Number(saved === 'ko');
} catch {}
const t = key => strings[key === 'source' && (current?.id === 'demo' || current?.sourceKind === 'render') ? 'still' : key]?.[lang] || key;
const pressed = (el, yes) => el.setAttribute('aria-pressed', String(yes));
const fmt = n => Number(n).toLocaleString(lang ? 'ko-KR' : 'en-US');
let config, selected, current, task, viewer, active = false, ticket = 0, inputTicket = 0;
const provider = () => config?.providers.find(item => item.id === $('provider').value);
const jobName = j => j.id === 'demo' ? t('courier') : String(j.name || t('fallback'));

function localURL(path) {
  if (!path || typeof path !== 'string') throw new Error(t('server'));
  const u = new URL(path, location.origin);
  if (u.origin !== location.origin || u.protocol !== location.protocol) throw new Error(t('server'));
  return u.href;
}
async function api(path, body) {
  const options = body ? {
    method:'POST', body:JSON.stringify(body),
    headers:{'Content-Type':'application/json','X-Orbit-Token':config.token}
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
}
function showName() {
  document.querySelector('[data-t="source"]').textContent = t('source');
  $('tag').textContent = current ? t(current.id === 'demo' ? 'sample' : 'result') : selected ? t('input') : '';
  $('title').textContent = current ? jobName(current) : selected?.name || '';
}
function updateOptions() {
  const p = provider();
  const any = config?.providers.some(item => item.available);
  $('availability').textContent = p && !p.available
    ? (p.reason || t('needsAI')) : any || !config ? '' : t('needsAI');
  $('availability').classList.toggle('warn', !p?.available);
  $('model').placeholder = p?.model || t('default');
  $('blend').disabled = active || !config?.blend;
  $('missingBlend').hidden = Boolean(config?.blend);
  $('privacy').textContent = t(p?.remote === false ? 'local' : 'remote');
  $('generate').disabled = active || !p?.available || !selected;
  $('generate').querySelector('span').textContent = t(active ? 'working' : 'generate');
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
  for (const id of ['file','drop','clear','history','demo','model','provider','review']) $(id).disabled = on;
  updateOptions();
}
function initProviders(data) {
  config = data;
  for (const item of data.providers) {
    const option = new Option(item.label, item.id);
    $('provider').add(option);
  }
  let choice = data.providers.find(item => item.available);
  try {
    const saved = localStorage.getItem('orbit-provider');
    choice = data.providers.find(item => item.id === saved && item.available) || choice;
  } catch {}
  if (choice) $('provider').value = choice.id;
  updateOptions();
}
$('provider').onchange = () => {
  $('model').value = '';
  try { localStorage.setItem('orbit-provider', $('provider').value); } catch {}
  updateOptions();
};
$('language').onclick = () => {
  lang = 1 - lang;
  try { localStorage.setItem('orbit-language', lang ? 'ko' : 'en'); } catch {}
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
  const files = current?.files || {};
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
    $('art').alt = view === 'source' && !current ? selected.name : t(view);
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
    if (picture.width * picture.height > 24000000) throw new Error();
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
$('make').onsubmit = async event => {
  event.preventDefault();
  if (!selected || !provider()?.available || active) return;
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
  append('b', jobName(current));
  const stats = current.stats || {};
  const info = ['meshes','bones','triangles'].filter(k=>stats[k])
    .map(k=>fmt(stats[k])+' '+t(k)).join(' · ');
  if (info) append('p',info);
  for (const [key, label, type] of [
    ['glb','glb','GLB'], ['vrm','vrm','VRM'], ['blend','project','BLEND'],
    ['four','four','PNG'], ['html','html','HTML'], ['recipe','recipe','JSON'], ['source','source','']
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
      const row = append('button',jobName(job));
      row.className = 'row';
      const date = new Date(job.created);
      if (!Number.isNaN(date.getTime())) append('small',date.toLocaleString(lang ? 'ko-KR':'en-US'),row);
      row.onclick = () => {
        $('modal').close();
        openJob(job,true);
      };
    }
  } catch (error) { hint.textContent = error.message; }
};

translate();
api('/api/config').then(initProviders).catch(e => tell(e.message));
openDemo(false);
