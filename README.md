# Rhythm IPS Overlay v1.0.2

## 한국어

리듬게임을 플레이하면서 초당 키 입력 수(KPS), 누적 입력 수, 평균·최대 KPS를 확인할 수 있는 Windows 오버레이입니다. 최근 30초 그래프, 키 필터, KPS 색상 전환과 효과를 지원하며 한국어와 영어 UI를 제공합니다.

### 다운로드 및 실행

1. GitHub Releases에서 `RhythmIPS-v1.0.2-source.zip`을 다운로드하고 압축을 풉니다.
2. Tcl/Tk가 포함된 Windows용 Python 3를 설치합니다.
3. `rhythm_ips_overlay.pyw`를 더블클릭해 실행합니다. 실행되지 않으면 해당 폴더에서 `py -3 rhythm_ips_overlay.pyw`를 실행하세요.

게임이 관리자 권한으로 실행 중이면 오버레이도 관리자 권한으로 실행해야 입력을 감지할 수 있습니다. 독점 전체 화면에서는 오버레이가 보이지 않을 수 있어 창 모드 또는 테두리 없는 창 모드를 권장합니다.

### 포함 글꼴

스포카 한 산스 네오 Bold(`SpoqaHanSansNeo-Bold.otf`)를 프로그램 폴더에서 불러와 사용합니다. 글꼴을 불러오지 못하면 Windows 기본 글꼴인 Segoe UI를 사용합니다. 글꼴은 SIL Open Font License 1.1에 따라 배포하며 자세한 조건은 `OFL-1.1.txt`를 확인해 주세요.

### 주요 기능

- 크기를 조절할 수 있는 항상 위 오버레이
- 현재 KPS, 누적 입력 수, 프로그램 실행 후·초기화 후 평균, 최대 KPS 표시
- 최근 30초 KPS 그래프
- 개별 키 선택 및 키 캡처, Delete 키로 선택한 키 삭제
- 한국어와 영어 UI
- KPS에 따른 색상 전환, 테두리 광택, 파란 파티클, 숫자 광택 효과
- 키 설정, 창 크기, 통계를 `rhythm_ips_data.json`에 로컬 저장

### 데이터 및 라이선스

`rhythm_ips_data.json`에는 개인 설정과 입력 통계가 저장될 수 있으므로 공개 저장소에 올리지 마세요. 프로그램 소스 코드는 `LICENSE`의 MIT 라이선스를 따르고, 포함 글꼴은 `OFL-1.1.txt`의 SIL Open Font License 1.1을 따릅니다.

이 배포본은 Python 소스 버전이며 독립 실행형 `.exe`를 포함하지 않습니다. Python과 Tkinter 외에 별도 Python 패키지는 필요하지 않습니다.

---

## English

Rhythm IPS Overlay is a Windows overlay for checking keys per second (KPS), total inputs, average KPS, and peak KPS while playing rhythm games. It includes a rolling 30-second graph, key filtering, KPS color transitions and visual effects, with both Korean and English UI.

### Download and run

1. Download `RhythmIPS-v1.0.1-source.zip` from GitHub Releases and extract it.
2. Install Python 3 for Windows with Tcl/Tk support.
3. Double-click `rhythm_ips_overlay.pyw` to run it. If it does not launch, open a terminal in the folder and run `py -3 rhythm_ips_overlay.pyw`.

If a game runs as administrator, run the overlay as administrator too. Exclusive fullscreen games may cover the overlay, so windowed or borderless mode is recommended.

### Included font

The app loads Spoqa Han Sans Neo Bold (`SpoqaHanSansNeo-Bold.otf`) from its folder. If the font cannot be loaded, it falls back to Windows Segoe UI. The font is distributed under the SIL Open Font License 1.1; see `OFL-1.1.txt` for the full terms.

### Features

- Resizable, always-on-top overlay
- Current KPS, total input count, session and since-reset averages, and peak KPS
- Rolling 30-second KPS graph
- Per-key selection and key capture; press Delete to remove selected keys
- Korean and English UI
- KPS-based color transitions, border glow, rising blue particles, and number shine
- Local storage of key settings, window size, and statistics in `rhythm_ips_data.json`

### Data and license

`rhythm_ips_data.json` may contain personal settings and input statistics. Do not upload it to a public repository. The app source code is licensed under the MIT License in `LICENSE`. The included font is separately licensed under the SIL Open Font License 1.1 in `OFL-1.1.txt`.

This is a Python source release and does not include a standalone `.exe`. No third-party Python packages are required beyond Python and Tkinter.
