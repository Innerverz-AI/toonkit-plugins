# Toonkit Plugins

[English](README.md) | **한국어**

Toonkit의 이미지·영상 생성과 Canvas 작업을 위한 **Skill 3종 + MCP 연결 설정** 패키지입니다.
하나의 `plugins/toonkit`을 Codex와 Claude Code가 공유합니다. MCP 서버는 Toonkit에서
운영하므로 사용자가 별도 서버를 실행할 필요는 없습니다.

프리비즈는 서버의 `toonkit_previz_*` 도구와 사용자가 열어 둔 Previz 편집기 탭으로 작업합니다. 0.5.0은 요청한 편집 작업별로 전용 도구가 연결에 표시되어야 합니다.
현재 패키지 버전은 [CHANGELOG](CHANGELOG.md), 검증 범위는 [validation](validation/README.md)을
참고하세요. 두 클라이언트의 새 설치·OAuth는 라이브 검증이 남아 있습니다.
이 저장소는 호스트가 운영하는 공식 플러그인 디렉터리에 등록되어 있지 않습니다.

## 준비

- 플러그인 기능을 지원하는 Codex 또는 Claude Code
- Toonkit 계정과 [연결 설정](https://toonkit.io/en/settings/connections)의
  **Allow connected apps** 활성화
- 유료 생성에 사용할 크레딧. 필요하면 연결 설정에서 사용 한도를 지정합니다.

`previz`에는 다음이 추가로 필요합니다.

- Previz가 켜진 Toonkit 연결과 승인된 Previz 권한
- 브라우저 탭에 열어 둔 해당 장면의 Previz 편집기(편집과 렌더는 그 탭에서 실행됩니다)
- 3D 생성·리깅·영상 기반 모션 캡처는 크레딧을 쓰며, 그 기능을 제공하는 연결에서만 보입니다.

`toonkit-motion-mv`에는 다음이 추가로 필요합니다.

- 처리 도구용 ffmpeg(libvpx-vp9 포함)와 Node 20+. 렌더러 HyperFrames는 Node 22+와 npm이 필요하며,
  프로젝트마다 버전을 고정해 설치합니다(첫 스캐폴드에 네트워크 필요).

플러그인 설치와 Toonkit 계정 인증은 별도 단계입니다. 비밀번호나 토큰을 이 저장소의
설정 파일에 적지 않습니다.

## Skill

| Skill | 용도 |
|---|---|
| `toonkit-project-manager` | Toonkit 이미지·영상·음성 작업에서 켜집니다. 제작을 계획하고, 유료 작업 전에 크레딧을 견적하고, 생성을 실행해 Canvas로 전달합니다. |
| `toonkit-motion-mv` | Toonkit 캐릭터로 만드는 2D 애니 모션그래픽 영상. 명시적으로 요청하거나 project manager가 넘겨줄 때만 씁니다. 비트에 맞춘 샷 계획, 크로마키 배경 캐릭터 시트·포즈 스틸·짧은 셀애니 플레이트 생성, 키잉·리타임, HyperFrames + GSAP 결정적 합성을 로컬에서 MP4로 렌더합니다. |
| `previz` | 3D 프리비즈(previz, 3D 장면). MCP로 Toonkit Previz 장면에 대역·동작·카메라·컷을 만들고, 프레임을 확인한 뒤 컷마다 MP4로 내보냅니다. 유료인 3D 생성·리깅·모션 캡처는 견적을 보여 주고 확인을 받은 뒤에만 실행합니다. |

## 설치

### Codex

터미널에서 실행합니다.

```sh
codex plugin marketplace add Innerverz-AI/toonkit-plugins
codex plugin add toonkit@toonkit
```

새 대화를 열고 Toonkit MCP 연결의 인증 안내에 따라 브라우저에서 로그인하고
권한에 동의합니다. 연결 이름은 클라이언트에서 플러그인 이름으로 구분될 수 있으므로
표시된 Toonkit 연결을 사용합니다. 플러그인이 연결을 등록하므로 별도로
`codex mcp add`를 실행할 필요는 없습니다.

### Claude Code

터미널에서 실행합니다.

```sh
claude plugin marketplace add Innerverz-AI/toonkit-plugins
claude plugin install toonkit@toonkit --scope user
```

새 Claude Code 세션을 시작한 뒤 `/mcp`에서 Toonkit 연결을 선택해 브라우저에서
인증합니다. Toonkit 로그인이 필요하면 로그인하고 요청된 권한을 승인합니다.

## 사용 예

- “Toonkit으로 비 오는 도쿄 골목 이미지를 만들어줘.”
- “이 Toonkit Canvas에서 사용할 이미지 모델과 옵션을 확인해줘.”
- “이 이미지로 영상을 만들 때 필요한 크레딧을 먼저 알려줘.”
- “내 Toonkit 캐릭터와 키네틱 타이포로 128 BPM에 맞춘 12초 2D 애니 모션그래픽 인트로를 만들어줘.”
- “캐릭터가 천천히 물러나는 카메라를 향해 걸어오는 6초 16:9 프리비즈를 만들어줘.”

project-manager Skill은 생성 전에 서버의 `toonkit_get_generation_guide`를 읽습니다.
모델 목록, 가격, 상세 생성 규칙은 서버가 관리하고, 번들된 문서에는 판단 규칙만 담습니다.

“계획해줘”가 없어도 유료 작업 전에 에셋·작업 수, 정확한 모델·설정과 선택 이유,
참조 관계 및 크레딧 산정 근거를 보고합니다. 간단한 요청은 짧게 설명하고 기존 승인은
재사용합니다. 계획만 요청하면 생성을 시작하지 않습니다. 아직 없는 참조를 쓰는 후속 비용은
실제 입력으로 견적하기 전까지 잠정값으로 구분합니다. 이는 Skill 지침이며 서버가 강제하는
생성 차단 장치는 아닙니다.

## 구성

```text
.agents/plugins/marketplace.json       Codex marketplace
.claude-plugin/marketplace.json        Claude Code marketplace
plugins/toonkit/
  .codex-plugin/plugin.json            Codex manifest + MCP configuration
  .claude-plugin/plugin.json           Claude Code manifest + MCP configuration
  skills/toonkit-project-manager/      Production planning, cost gates, AI generation
  skills/toonkit-motion-mv/            Motion-graphics MV workflow, spec, mvkit toolkit, motion kit
  skills/previz/                       Previz scene workflow over the toonkit_previz_* tools
validation/                           Development tests; not skill runtime inputs
scripts/release.py                     Version/path checks, reproducible archive, OpenAI submission ZIP
scripts/openai/logo.png                OpenAI directory listing icon (512×512)
docs/openai-submission.md              OpenAI review cases and portal form values
.github/workflows/validate.yml         CI checks and tag-matched artifacts
```

두 클라이언트는 같은 플러그인 디렉터리를 설치하고 같은 Skill을 공유합니다.

두 매니페스트는 각자의 `mcpServers`에 운영 `https://toonkit.io/mcp` 연결 설정을 담습니다.
OAuth 클라이언트 ID는 지정하지 않습니다. Toonkit이
[Client ID Metadata Document](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization#client-id-metadata-documents)(CIMD)를
지원하므로 Codex와 Claude Code가 각자 공개한 메타데이터 문서로 스스로 식별하며, 별도 등록 절차가 없습니다.

previz Skill은 세션마다 서버의 Previz 가이드를 한 번 읽고, 명령 목록·한도·가격을 복사해 두지 않습니다.
장면 편집, 프레임 캡처, 컷 내보내기는 크레딧을 쓰지 않습니다. 크레딧을 쓰는 도구(3D 생성, 리깅,
영상 기반 모션 캡처)는 먼저 견적을 보여 주고 확인을 받은 뒤에만 실행하며, 응답을 놓치면 같은 멱등 키로
복구합니다. Canvas의 3D Reference 노드는 편집기에서 사람이 편집합니다. Previz가 켜진 서버는 그 노드용
도구를 제공하지 않습니다.

이전에 고정 클라이언트 ID(`toonkit-codex`, `toonkit-claude-code`)로 연결했다면 그 연결은 계속 동작합니다.
플러그인으로 인증하면 별도 연결이 하나 더 생기므로, 필요 없으면
[연결 설정](https://toonkit.io/en/settings/connections)에서 이전 연결을 해제합니다.

## 검증 범위

- 오프라인 검증: 패키지 구성, 문서 링크, previz Skill frontmatter. previz Skill에는 로컬 코드가 없습니다.
- previz 라이브 확인(macOS, Claude Code, 도구 직접 호출): 0.4.0은 개발 MCP, 0.5.0은 운영 MCP에서 장면·대역·풀샷 카메라·컷·
  프레임 캡처·컷 내보내기를 확인했습니다. CHANGELOG 항목을 참고하세요. 새 세션에서 Skill이 실제로
  선택되는지, 두 클라이언트 새 설치·OAuth, 다른 운영체제, 실제 유료 Previz 생성은 검증 전입니다.

- Motion-MV(0.3.0): 분석(정지·동작 구간, 스미어 창, 크로마 평탄도), 스필 제거·알파 키잉, 프레임 단위 리타임, 외곽선,
  박 위상, 가사 스냅, 순환 동작 리타임, shotkit 빌드, 플랜·모션 토큰 린트를 오프라인으로 검증합니다. 라이브 검증(macOS,
  Claude Code, 프로덕션 MCP)은 74초 2D 애니 모션그래픽 영상 1편 E2E입니다. 다른 호스트와 운영체제는 아직 검증 전입니다.

개발·배포 명령은 [CONTRIBUTING](CONTRIBUTING.md)에 있습니다.
테스트는 개발·배포 시 실행하며 사용자 프리비즈 작업마다 실행하지 않습니다.

## 로컬 개발

```sh
git clone https://github.com/Innerverz-AI/toonkit-plugins.git "$HOME/toonkit-plugins"
```

처음 로컬 marketplace를 등록할 때 위 설치 명령의 `Innerverz-AI/toonkit-plugins`를
실제 로컬 경로로 바꿉니다. 공개 버전과 로컬 버전의 marketplace 이름이 같으므로
전환할 때는 기존 marketplace 등록을 먼저 제거합니다.

## 라이선스

이 저장소의 플러그인 파일은 [MIT 라이선스](LICENSE)로 배포됩니다.
Toonkit 호스팅 서비스의 이용 조건과 크레딧 요금은 별도입니다.

## 참고

- [Codex 플러그인](https://developers.openai.com/plugins/build/plugins)
- [Claude Code 설치](https://code.claude.com/docs/en/discover-plugins)
- [Claude Code 플러그인 명세](https://code.claude.com/docs/en/plugins-reference)
