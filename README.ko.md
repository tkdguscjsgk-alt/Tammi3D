# 탐미 3D

**정면 그림 한 장을 보고 코딩 AI와 함께 캐릭터 전용 3D 모델을 만듭니다.** 그림마다 얼굴의 깊이, 머리카락, 옷과 소품, 손가락, 뼈대를 직접 설계합니다.

[Windows 다운로드](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/latest/download/Tammi3D-Windows-x64.zip) · [포즈 스튜디오](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/latest/download/Tammi3D-Pose.html) · [피프라 3D 뷰어 다운로드](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/latest/download/Tammi3D-Pipra.html) · [English](README.md)

![왼쪽은 원화, 오른쪽은 실제 모델로 재생한 손 인사와 360도 회전](examples/showcase.webp)

왼쪽은 공개용으로 새로 생성한 원화입니다. 오른쪽은 이 그림에 맞춰 코딩 AI로 곡면을 설계하고 여러 번 돌려 보며 수정한 피프라입니다. [원화](examples/sprout.png) · [전용 모델링 소스](examples/pipra) · [사선·표정·손 인사](examples/pipra-inspect.png)

![같은 GLB를 같은 배율로 돌린 앞뒤좌우](examples/pipra-four.png)

## 처음 시작하기

1. Windows x64용 ZIP 전체를 압축 해제하고 **Tammi3D.cmd**를 실행합니다. 내장 Python과 예제가 들어 있어요. 창을 열어 둔 채 Chrome이나 Edge에서 피프라를 먼저 돌려 보세요.
2. **정밀 모델링**에서 정면 전신 그림 한 장을 넣고 작업 폴더를 만듭니다. PNG·JPG·WebP, 최대 16 MiB와 2,400만 화소를 지원합니다. 이 단계는 로컬에서 원화와 도구를 준비합니다.
3. **Codex CLI**를 이미 쓰고 있다면 **Codex 창에서 시작**을 누릅니다. 터미널에서 자신의 계정으로 로그인하고 요청 내용을 검토하세요. **Claude Code 등 다른 코딩 AI**는 화면에 나온 프로젝트 폴더를 열고 복사한 요청문을 붙여 넣으세요.
4. AI가 원화와 실제 렌더 이미지를 보고 코드를 편집하고 실행할 수 있어야 합니다. 실행 권한을 요청할 때는 생성된 코드를 확인하세요. AI가 모델을 만들고 검토하는 동안 터미널을 열어 둡니다.
5. 최종 내보내기가 끝나면 제작기에 같은 모델이 표시됩니다. **최근 작업**에서도 다시 열 수 있어요. 앞뒤좌우, 윙크와 손 인사를 보고 GLB, VRM, 독립 HTML 뷰어, 네 방향 PNG와 모델링 소스 ZIP을 저장하세요. Blender 편집본은 Blender가 설치되어 있어야 합니다.

### 포즈 스튜디오

**내보내기 → 포즈 스튜디오**에서 받은 HTML을 브라우저로 여세요. 원화와 같은 GLB를 담은 파일입니다. V 키로 원화와 모델을 오가고, 얼굴 표정과 고개, 팔 각도를 바꾸거나 뼈대와 와이어프레임을 확인할 수 있습니다. 카메라 버튼으로 포즈를 PNG로 저장합니다.

## 정밀 제작 과정

AI는 원화의 픽셀 위치를 재고 `design/`에 전용 파이썬 모듈을 작성합니다. 예를 들어 피프라의 눈은 얼굴 곡률을 따라가며, 눈을 감으면 홍채가 피부 뒤로 들어가고 속눈썹이 남습니다. 모자 안감과 뒤쪽 꽃잎, 어깨를 감아 가방으로 이어지는 끈에도 실제 두께가 있습니다. 원화에 보이지 않는 뒷모습과 깊이는 추정합니다.

`.\build.cmd --preview`로 네 방향과 사선, 눈 감기, 손 인사를 렌더합니다. AI가 직접 이미지를 열어 문제를 확인하고 고친 뒤 `.\build.cmd`로 내보냅니다. 폴더를 옮겼다면 새 설치 위치에서 `.runtime\python.exe -m tammi3d finish "작업 폴더"`를 실행할 수 있습니다. 신뢰하는 소스만 실행하세요.

[작동 원리와 함수 안내](docs/atelier.md) · [AI 작업 지침](skills/tammi3d/SKILL.md) · [예제 재현](examples/README.md) · [소스 설치](README.md#install-from-source)

## 빠른 초안과 차이

**빠른 초안**은 공통 뼈대와 제한된 형상을 쓰던 초기 버전의 선택 기능입니다. 이미지 입력이 가능한 Codex CLI, Claude Code, Gemini API, OpenAI API, 로컬 Ollama, OpenAI 호환 API를 지원합니다. [연결 설정](README.md#optional-quick-draft)과 [JSON 안내](docs/recipe.md)를 참고하세요. 위 피프라는 정밀 제작 결과입니다. 다른 그림의 완성도와 소요 시간은 사용하는 AI와 검수 횟수에 따라 달라집니다.

## 파일과 권리

- 작업은 기본적으로 `tammi3d-output`에 남습니다. 이전 버전을 쓰고 있었다면 기존 작업 폴더를 보존하세요.
- 외부 AI를 사용하면 원화와 필요한 자료가 그 서비스로 전송될 수 있고 계정별 요금과 한도가 적용됩니다. 제작기는 사용자 파일을 GitHub나 제작자에게 자동으로 보내지 않습니다.
- 소스 ZIP에는 작업용 원화가 들어갑니다. 모델이나 뷰어에도 원화가 텍스처로 내장될 수 있어요. 공유 전에 확인하세요. VRM은 기본적으로 개인 사용 메타데이터를 포함합니다.
- 제작기 코드는 [MIT](LICENSE)로 공개합니다. 입력 그림과 타인 저작물의 권리는 각 소유자에게 있습니다. [Three.js 고지](tammi3d/vendor/three.LICENSE.txt)

**제작자 @tammi_insta 팔로우** · [Instagram](https://www.instagram.com/tammi_insta/) · [Threads](https://www.threads.com/@tammi_insta) · [X @tammixxxxx](https://x.com/tammixxxxx)
