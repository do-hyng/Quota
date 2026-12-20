# Quota

Codex·Claude Code·Antigravity의 5시간·주간 잔여 한도를 한눈에 보여주는 Windows 위젯입니다.

[**Windows 64비트용 다운로드**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [버전별 변경 사항](https://github.com/do-hyng/Quota/releases) · [사용 설명서](./사용법.txt)

![Quota에서 서비스별로 5시간과 주간 잔여 한도를 표시하는 예시](assets/preview.png)

수치는 **남은 비율**입니다. 예를 들어 82%라면 82%를 더 쓸 수 있습니다. 각 숫자에 마우스를 올리면 초기화까지 남은 시간이 표시됩니다. 위 이미지는 예시입니다.

## 처음 사용하기

**v1.0.0에서 업데이트하려면** 기존 위젯을 닫고 최신 ZIP을 새 폴더에 풀어 `Quota.exe`를 실행하세요. 위치와 화면 설정은 유지됩니다. 바로가기를 쓰고 있다면 새 실행 파일에 연결하세요.

1. 위 다운로드 링크에서 `Quota-Windows-x64.zip`을 받고, 파일을 우클릭해 **모두 압축 풀기**를 선택하세요.
2. `Quota` 폴더에서 **Quota.exe**를 더블클릭하세요. Python을 따로 설치할 필요가 없습니다. `_internal` 폴더는 실행 파일 옆에 두세요.
3. 이미 아래 프로그램에 로그인했다면 잠시 기다리세요. 처음 사용하는 서비스는 아래 표에서 설치 안내를 열고 설치한 후, Windows 시작 메뉴에서 **터미널**을 열어 해당 명령을 입력하세요. 쓰는 서비스만 연결하면 됩니다.

| 서비스 | 설치 안내 | 로그인 명령 | 사용할 계정 |
| --- | --- | --- | --- |
| Codex | [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | ChatGPT 계정 |
| Claude Code | [Claude Code 설치 방법](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Claude 구독 계정 |
| Antigravity | [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Google 계정 |

로그인을 마치면 위젯의 **↻**를 누르세요. 웹이나 일반 채팅 앱에만 로그인한 경우에는 연결되지 않을 수 있습니다. Antigravity의 잔여 한도는 [최신 Antigravity CLI](https://antigravity.google/docs/changelog/)에서 `agy usage`로도 확인할 수 있습니다.

## 사용법

- 왼쪽 이름을 끌어 이동합니다. **고정**은 항상 위에 표시하고, **설정**은 크기와 투명도를 조절합니다.
- 5분마다 자동 조회합니다. ↻ 또는 F5로 직접 조회할 수 있습니다. 요청 간격은 최소 30초이며 서비스의 재시도 제한을 따릅니다.
- 우클릭하면 **사용 설명서**를 열 수 있습니다. ×로 종료하고, 실행 중에 Quota.exe를 다시 열면 설정을 저장한 후 재시작합니다.

**숫자가 안 보이나요?** `—`는 해당 구간이 없거나 아직 값을 받지 못했다는 뜻입니다. `!` 옆의 흐린 값은 이전 조회 결과입니다. 해당 서비스의 로그인과 구독 상태를 확인하세요. 다른 서비스는 계속 동작합니다.

## 로그인 정보와 저장 위치

Quota는 비공식 Windows 앱입니다. 모델에 대화 메시지를 보내지 않으며 계정별 한도를 각 서비스에 직접 요청합니다. 서비스의 내부 API, 구독 조건이나 로그인 저장 방식이 바뀌면 조회가 중단될 수 있습니다. 사용 전 각 서비스의 이용 조건과 조직 정책을 확인하세요.

- **Codex** 한도를 조회할 때는 `auth.json`에 저장된 ChatGPT 로그인 정보를 읽습니다. API 키 결제액은 표시하지 않습니다.
- **Claude Code** 한도를 조회할 때는 기존 `.credentials.json`을 읽고, 인증 갱신이 필요하면 해당 파일을 업데이트합니다. [Claude Code 인증 관련 안내](https://code.claude.com/docs/en/legal-and-compliance)를 참고하세요.
- **Antigravity**는 통합 로그인과 기존 로그인을 모두 지원합니다. Quota는 10초마다 Windows에 저장된 로그인 정보의 변경 시각을 확인합니다. 변경을 감지하면 이전 계정의 잔량을 지우고 Antigravity 한도만 다시 조회합니다.
  - Google에서 프로젝트 정보를 제공하지 않거나 인증 갱신이 필요할 때는 기본 경로의 `agy.exe usage --json`을 창 없이 실행합니다. 일반 한도 조회 간격은 5분입니다.
- 위치, 설정, 마지막 조회 결과와 재시도 시각은 `%LOCALAPPDATA%\Quota`에 남습니다. Quota의 캐시에 인증 토큰을 저장하지 않습니다. 인증 파일이나 토큰을 GitHub에 올리지 마세요.

삭제할 때는 위젯을 닫고 압축을 푼 폴더를 삭제하세요. 설정도 지우려면 `%LOCALAPPDATA%\Quota` 폴더를 삭제하세요.

<details>
<summary>소스 실행과 빌드</summary>

Windows x64, Python 3.13에서 PowerShell로 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest
.\.venv\Scripts\python.exe check_qt_widget_ui.py
.\.venv\Scripts\pythonw.exe widget.pyw --restart
```

`python build.py`를 같은 가상 환경에서 실행하면 `dist`에 ZIP과 SHA-256 체크섬이 생성됩니다. 배포본은 코드 서명되지 않았습니다. 포함한 외부 라이브러리의 출처와 라이선스는 [고지 파일](licenses/NOTICE.txt)과 ZIP의 `licenses` 폴더에서 볼 수 있습니다.

</details>
