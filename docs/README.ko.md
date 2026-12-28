# Quota

[English](../README.md) · **한국어** · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

Quota는 Codex, Claude Code, Antigravity의 **5시간 한도와 주간 한도가 얼마나 남았는지** 한눈에 보여 주는 Windows 위젯입니다.

[**Windows 64비트용 다운로드**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [릴리스 노트](https://github.com/do-hyng/Quota/releases)

![한국어판 Quota의 잔여 한도 예시](../assets/preview-ko.png)

왼쪽은 5시간, 오른쪽은 주간 잔량입니다. **82%라면 아직 82%를 더 쓸 수 있습니다.** 각 숫자 위에 마우스를 올리면 한도가 초기화될 때까지 남은 시간이 표시됩니다.

## 처음 사용하기

1. 다운로드한 ZIP 파일을 우클릭해 **모두 압축 풀기**를 선택하세요. `Quota` 폴더에서 `Quota.exe`를 실행하세요. `_internal` 폴더는 실행 파일 옆에 그대로 두세요. Python을 따로 설치할 필요는 없습니다.
2. 오른쪽 톱니바퀴를 누르고 **Language → 한국어**를 선택하세요. 바로 적용되며 다음에 실행할 때도 유지됩니다.
3. 이미 로그인한 서비스는 잠시 기다리면 잔량이 표시됩니다. 처음 쓰는 서비스는 아래 링크에서 프로그램을 설치한 뒤 Windows 터미널에서 해당 명령을 실행하세요.

| 설치 안내 | 로그인 명령 | 사용할 계정 |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT 계정 |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Claude 구독 계정 |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google 계정 |

로그인 후 **↻**를 누르세요. 웹사이트나 채팅 앱에만 로그인한 경우에는 연결되지 않을 수 있습니다. Antigravity는 `agy usage`로도 잔량을 확인할 수 있습니다.

## 사용법

- **설정 → 표시할 서비스**에서 사용할 서비스의 스위치를 켜세요. 최소 하나는 켜 두어야 합니다. 선택한 행에 맞춰 창 높이가 바뀌고, 숨긴 서비스는 자동·수동 새로고침에서 제외됩니다. 다음에 실행해도 선택이 유지됩니다.
- 왼쪽 서비스 이름을 끌어 위젯을 옮기세요. 핀을 누르면 항상 위에 표시됩니다. **설정**에서 크기와 투명도를 조절할 수 있습니다.
- 5분마다 자동으로 갱신됩니다. **↻** 또는 **F5**로 직접 새로고침할 수도 있습니다. 같은 서비스는 최소 30초 뒤에 다시 조회하며 서비스에 따라 더 기다려야 할 수 있습니다.
- `—`는 해당 구간의 한도가 없거나 아직 수치를 받지 못했다는 뜻입니다. `!` 옆의 흐린 숫자는 마지막으로 확인한 값입니다. 해당 서비스의 로그인 상태와 구독을 확인하세요.
- 우클릭하면 사용 설명서를 열 수 있습니다. **×**로 닫거나 `Quota.exe`를 다시 실행해 위젯을 재시작하세요.

## 로그인 정보와 업데이트

Quota는 비공식 위젯입니다. 사용할 서비스의 공식 Windows CLI를 설치하고 터미널에서 실행할 수 있도록 PATH에 추가하세요. 로그인과 인증 갱신은 각 CLI가 담당합니다. Quota는 대화나 작업을 보내지 않으며 상태 표시줄 설정을 바꾸지 않습니다.

Codex는 ChatGPT 계정과 `codex app-server --stdio` 지원이 필요합니다. Claude Code는 `claude auth status --json`으로 구독 로그인을 확인합니다. 2.1.358 이상 중 `/usage`가 로컬에서 실행된다고 검증된 버전만 사용합니다. 현재는 2.1.358이며 모델 호출 징후가 있으면 재시작 후에도 해당 버전의 조회를 중단합니다. Antigravity CLI 1.5.22 이상에서는 `agy usage --json`의 Gemini 한도만 표시합니다.

시작할 때 각 서비스를 동시에 조회합니다. 숫자에 마우스를 올리면 PC 기준 초기화 시각도 보입니다. 한도가 만료되면 `—`가 표시됩니다. 시각이 불분명하면 잔량만 표시합니다. 일시적 오류가 발생하면 같은 계정으로 확인된 미만료 값만 잠시 유지합니다. 흐린 숫자에 마우스를 올리면 마지막 조회 시각이 보입니다. 갱신 중 계정 변경이나 로그아웃이 확인되면 이전 값을 지웁니다.

잔량은 메모리에만 두고 예전 캐시는 읽지 않습니다. 설정, 재시도 시각, 실행 상태와 차단된 버전은 `%LOCALAPPDATA%\Quota`에 저장합니다. 업데이트할 때는 위젯을 닫고 새 폴더에 압축을 푼 뒤 바로가기를 변경하세요. 삭제하려면 위젯을 닫고 설치 폴더를 지우세요.
