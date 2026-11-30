# Rhythm IPS Overlay v1.0

Windows용 항상 위 KPS 오버레이입니다. 현재 KPS, 누적 입력, 평균·최대 KPS, 최근 30초 그래프와 키 필터, 한국어/영어 UI, KPS 효과를 제공합니다.

## 실행

1. Windows용 Python 3와 Tkinter를 설치합니다.
2. `rhythm_ips_overlay.pyw`를 더블클릭합니다.
3. 연결되지 않는 경우 폴더에서 터미널을 열고 `py -3 rhythm_ips_overlay.pyw`를 실행합니다.

게임이 관리자 권한으로 실행 중이면 오버레이도 관리자 권한으로 실행해야 전역 키 입력을 감지할 수 있습니다. 독점 전체 화면에서는 오버레이가 보이지 않을 수 있습니다.

## 글꼴

`KoPubWorld Dotum Bold.ttf`가 스크립트 옆에 있으면 사용하고, 없으면 Windows 기본 Segoe UI를 사용합니다. 공개 소스 ZIP에는 글꼴 파일을 넣지 않았습니다. 글꼴 파일을 재배포하거나 프로그램에 동봉하기 전에는 [한국출판인회의의 최신 사용 조건](https://www.kopus.org/biz-electronic-font2/)을 확인해 주세요.

## 데이터

설정과 통계는 실행 후 같은 폴더의 `rhythm_ips_data.json`에 저장됩니다. 개인 설정과 입력 통계가 포함될 수 있으므로 GitHub 저장소에는 올리지 않습니다.

## 라이선스

프로그램 소스 코드는 `LICENSE`의 MIT 라이선스를 따릅니다. 선택 글꼴 KoPubWorld에는 이 라이선스가 적용되지 않습니다.

## 배포 형태

이 v1.0은 Python 소스 배포본이며 독립 실행형 `.exe`는 포함하지 않습니다. Python과 Tkinter 외에 별도 Python 패키지는 필요하지 않습니다.
