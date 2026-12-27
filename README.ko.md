# 탐미 3D

> **배포 안내**  아래 v0.1.0은 공통 뼈대 위에 정해진 부품을 조립하는 초안 전용입니다. 그림별로 곡면과 표정, 의상, 뒷모습을 직접 설계하는 정밀 제작과 차이가 있습니다.

**정면 전신 그림 한 장으로 움직이는 3D 캐릭터를 만드세요.** 평소 사용하는 AI를 연결하면 옷과 머리, 얼굴, 장비의 입체 구조를 설계하고 실제 모델을 앞뒤좌우로 돌려 검토합니다.

[Windows용 다운로드](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/tag/v0.1.0) · [English](README.md) · [부품 설계 문서](docs/recipe.md)

**제작자 @tammi_insta 팔로우** · [인스타그램](https://www.instagram.com/tammi_insta/) · [Threads](https://www.threads.com/@tammi_insta) · [X @tammixxxxx](https://x.com/tammixxxxx)

![정면 그림 한 장에서 Codex로 생성한 캐릭터의 네 방향](examples/sprout-four.png)

[공개용 입력 그림](examples/sprout.png) 한 장을 Codex CLI에 넣어 만들었습니다. AI가 네 방향 렌더를 확인하고 부품을 수정한 결과입니다. 별도로 제작기에 들어 있는 [우편배달부 예시](examples/courier-four.png)는 사람이 편집할 수 있는 부품 명세를 직접 작성해 만든 모델입니다.

## Windows에서 바로 실행하기

1. [최신 버전](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/tag/v0.1.0) 아래에서 **Orbit3D-Windows-x64.zip**을 내려받아 폴더 전체의 압축을 풉니다.
2. **Orbit3D.cmd**를 더블클릭하세요. 제작기가 열리면 실습용 모델부터 돌려볼 수 있어요. 브라우저를 사용하는 동안 검은 실행 창은 열어 두세요.
3. 처음 한 번 사용할 AI를 준비하세요. Codex CLI가 설치돼 있고 로그인되어 있다면 바로 선택할 수 있어요. AI 설정을 바꾸면 제작기를 다시 여세요.
4. 팔다리가 잘 보이는 정면 전신 그림을 끌어 놓거나 붙여넣고 **3D 만들기**를 누릅니다. PNG·JPG·WebP 한 장을 받습니다. 최대 16 MiB, 2,400만 화소입니다.
5. **네 방향**과 **손 인사**를 확인하세요. **내보내기**에서 모델과 네 방향 이미지, 독립 실행 HTML 뷰어, 편집용 JSON을 내려받을 수 있습니다.

WebGL 2를 지원하는 브라우저가 필요합니다. Chrome이나 Edge가 있어야 네 방향 렌더와 자동 검토가 원활합니다. 편집용 .blend 파일은 Blender를 별도로 설치한 경우 제작 옵션에서 선택하세요. 기본 GLB에도 뼈대와 인사 동작이 있습니다. VRM은 T자 자세이며 개인 사용 기준의 메타데이터를 담습니다. 권리와 용도에 맞게 확인하세요.

## 각자 쓰는 AI 연결

| 사용할 AI | 준비 방법 |
|---|---|
| [Codex CLI](https://developers.openai.com/codex/cli/) | 최신 CLI를 설치하고 터미널에서 `codex login`으로 로그인합니다. |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | `claude`가 터미널에서 동작하고 로그인되어 있어야 합니다. |
| Gemini API | 실행 환경의 `GEMINI_API_KEY`에 본인 키를 설정합니다. 계정에서 사용할 수 있는 이미지 입력 모델을 선택하세요. |
| OpenAI API | `OPENAI_API_KEY`를 설정합니다. API는 별도 과금될 수 있습니다. |
| 로컬 Ollama | 로컬에서 서버를 실행하고 이미지를 볼 수 있는 모델을 설치한 뒤 모델 이름을 확인합니다. |
| OpenAI 호환 서비스 | `ORBIT_BASE_URL`에 /v1을 포함한 주소, `ORBIT_CUSTOM_MODEL`에 모델 이름을 설정합니다. 필요할 때 `ORBIT_API_KEY`도 설정합니다. |

클라우드 AI를 사용하면 선택한 서비스로 작업용 이미지와 설명을 보냅니다. 검토 옵션을 켜면 원화와 네 방향 결과를 한 번 더 보내거나 첫 설계의 오류를 수정합니다. 각 서비스의 요금과 사용량 한도가 적용됩니다. 공개된 소스나 웹 화면에 API 키를 입력하지 마세요. **원화와 결과물이 GitHub나 제작자에게 자동 전송되지는 않습니다.**

작업은 `orbit-output` 폴더에 저장됩니다. 입력 원본은 변경하지 않으며, 작업용 사본은 긴 변 최대 1,500픽셀로 정리합니다. 완성한 모델은 폴더를 그대로 유지하면 **최근 작업**에서 다시 열 수 있습니다.

## 잘 나오는 그림

정면을 보는 사람형 일러스트에 맞춰 만들었습니다. 모자 끝부터 발바닥까지 보이고 손과 몸 사이에 틈이 있는 그림을 권장합니다. 보이지 않는 뒷면과 옆모습은 AI가 추정해 설계합니다. 얼굴 인상과 비율이 달라지거나 옷과 소품이 겹칠 수 있어요. 필요하면 JSON을 고친 뒤 AI를 다시 호출하지 않고 재조립할 수 있습니다.

[소스 설치와 명령어](README.md#start) · [AI 스킬](skills/orbit3d/SKILL.md) · [제작기 MIT 라이선스](LICENSE) · [Three.js 고지](orbit/vendor/three.LICENSE.txt)
