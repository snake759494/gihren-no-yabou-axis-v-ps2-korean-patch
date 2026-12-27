# 기동전사 건담 기렌의 야망 액시즈의 위협 V PS2 한글패치

PS2 일본판 **機動戦士ガンダム ギレンの野望 アクシズの脅威V (SLPS-25914)**용 비공식 한국어 패치입니다. 대사·메뉴·인물과 병기 도감·플랜 설명·튜토리얼·엔딩을 한국어로 바꿨고, 직접 만든 **16:9 와이드 패치**를 함께 제공합니다. 현재 배포판은 **v1.0 (2026-12-27)**입니다.

[패치 다운로드](https://github.com/snake759494/gihren-no-yabou-axis-v-ps2-korean-patch/releases/latest) · [16:9 와이드 패치](#169-와이드-패치-pcsx2) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Gihren_no_Yabou_Axis_no_Kyoui_V_PS2_KO_v1.0.xdelta**와 와이드 패치 **SLPS-25914_0265B5C3.pnach**(한글판용), **SLPS-25914_E16AF6EF.pnach**(일본 원본용)입니다. 원본 및 완성 이미지, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

반다이남코게임스가 2009년 2월 12일에 일본에서 낸 전략 시뮬레이션입니다. 한 군의 총수가 되어 자금과 자원을 나누고, 기술을 연구해 새 모빌슈트를 개발하고, 부대를 움직여 우주와 지구의 거점을 빼앗습니다. 1년전쟁부터 그리프스 전역, 제1차 네오 지온 항쟁을 지나 「역습의 샤아」 시대까지 다루며, 특별 플랜과 선택지에 따라 원작과 다른 역사가 펼쳐집니다. PSP판에 새 시나리오와 기체, 인물을 더하고 균형을 손본 작품입니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Kidou Senshi Gundam - Gihren no Yabou - Axis no Kyoui V (Japan).iso` |
| 원본 크기 | 1,843,331,072 바이트 |
| xdelta 크기 | 679,497,798 바이트 |
| 결과 크기 | 1,843,331,072 바이트 |
| 원본 ISO MD5 | `cdff4537b7245bfa42b0bb77896539cf` |
| 원본 ISO SHA-256 | `ca48ceb49e560551405c776083d8134e7d3e8da355dd23fbdbd31637d4ac976e` |
| xdelta SHA-256 | `07f1ae5ed451e286b59f69e6d31983899449e4e3b3a2eaae60582d229f8493b4` |
| 완성 ISO MD5 | `4fd49d813c070dda7143787735fa7ffe` |
| 완성 ISO SHA-256 | `c262b5c8547945d6dd5082e5932024fab681980afc8e0916616c8752853ddb03` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 이미지에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD·CSO 등으로 압축한 이미지에는 적용되지 않으니 ISO로 풀어서 준비해야 합니다.

## 패치 적용 방법

1. 릴리즈에서 `Gihren_no_Yabou_Axis_no_Kyoui_V_PS2_KO_v1.0.xdelta`를 받습니다(약 679MB).
2. xdeltaUI의 **Apply Patch** 탭에서 **Patch**에 xdelta 파일, **Source File**에 원본 ISO, **Output File**에 새 이름(예: `기렌의 야망 액시즈의 위협 V (한글).iso`)을 지정하고 **Patch**를 누릅니다.
3. 결과 ISO의 해시를 위 표와 비교한 뒤 PCSX2에서 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Kidou Senshi Gundam - Gihren no Yabou - Axis no Kyoui V (Japan).iso' '.\Gihren_no_Yabou_Axis_no_Kyoui_V_PS2_KO_v1.0.xdelta' '.\기렌의 야망 액시즈의 위협 V (한글).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Kidou Senshi Gundam - Gihren no Yabou - Axis no Kyoui V (Japan).iso' --patch '.\Gihren_no_Yabou_Axis_no_Kyoui_V_PS2_KO_v1.0.xdelta' --output '.\기렌의 야망 액시즈의 위협 V (한글).iso'
```

패치판은 실행 파일이 달라 원본판 세이브 스테이트를 쓸 수 없습니다. 이어 하기는 게임 안 메모리 카드 저장으로 하세요.

## 16:9 와이드 패치 (PCSX2)

이 게임에는 와이드 화면 설정이 없고 공개된 패치도 찾지 못해 직접 만들었습니다. **배경과 지도는 화면을 가득 채우고, 창·글자·인물은 16:9에서도 원래 비율로** 나옵니다. 쓰지 않아도 한글패치는 그대로 작동합니다.

1. 자기 게임에 맞는 파일을 PCSX2의 `patches` 폴더에 넣습니다. 한글판은 `SLPS-25914_0265B5C3.pnach`, 일본 원본은 `SLPS-25914_E16AF6EF.pnach`입니다. 파일 이름은 바꾸지 마세요. 폴더는 PCSX2 메뉴 **도구 → 데이터 폴더 열기**로 찾을 수 있고, 설치판은 보통 `문서\PCSX2\patches`, 포터블판은 PCSX2 폴더 안의 `patches`입니다.
2. PCSX2 게임 목록에서 게임을 오른쪽 클릭 → **속성 → 패치**에서 **Widescreen 16:9**를 켭니다.
3. 게임을 완전히 종료한 뒤 다시 실행합니다. 화면 비율은 패치가 자동으로 16:9로 바꿉니다.

- 배경 그림과 지도, 동영상, 그림 한 장으로 된 튜토리얼 화면은 가로로 늘려 화면을 채웁니다. 보이는 범위가 넓어지지는 않습니다.
- 전술 화면의 맵과 부대 말도 자리를 맞추려고 함께 늘립니다.
- 세력 선택 화면의 위쪽 테두리에는 작은 단차가 보입니다. 글자나 그림을 가리지는 않습니다.
- 글자 폭이 줄어드는 만큼 PCSX2 **내부 해상도를 2배 이상**으로 두세요.
- **패치 탭에 항목이 없을 때:** 게임 속성의 CRC가 `0265B5C3`(한글판) 또는 `E16AF6EF`(일본 원본)인지, 파일이 `patches` 폴더 바로 아래에 있는지 확인하세요.

| 원래 화면 (4:3) | 와이드 패치 (16:9) |
| --- | --- |
| ![4:3](docs/images/04_strategy.jpg) | ![전략 화면 (16:9)](docs/images/13_strategy_wide.jpg) |
| ![4:3](docs/images/05_dialog.jpg) | ![대사 (16:9)](docs/images/14_dialog_wide.jpg) |
| ![4:3](docs/images/07_battle.jpg) | ![전술 화면 (16:9)](docs/images/15_battle_wide.jpg) |

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 대사·글 | 대사, 보고, 선택지, 도감 해설 등 약 6,700구간 |
| 플랜·병기 | 개발 플랜, 특별 플랜, 병기·인물·지역 이름과 설명 |
| 안내 | 튜토리얼, HELP, 화면 위 안내문 |
| 엔딩 | 세력별 엔딩 43종, 제작진 명단의 등장인물 이름 |
| 그림 글자 | 메뉴·창·페이즈 표시 등 글자가 든 그림 약 8,500개 파일 |
| 로고 | 원본 그대로 두고 작은 한글 제목 추가 |
| 와이드 | PCSX2용 16:9 패치 |
| 번역하지 않은 것 | 로고 원본, 원작의 영어 표기, 제작진·성우 인명 가운데 명단에 원문으로 나오는 것. 동영상에는 글자와 음성이 없음 |

모든 문장을 기계 번역 없이 직접 번역했습니다.

## 스크린샷

| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.jpg) | ![세력 선택](docs/images/03_faction.jpg) |
| ![전략 화면](docs/images/04_strategy.jpg) | ![대사](docs/images/05_dialog.jpg) |
| ![개발 플랜](docs/images/06_plan.jpg) | ![전술 화면](docs/images/07_battle.jpg) |
| ![병기 개조](docs/images/08_unit.jpg) | ![인물 도감](docs/images/09_chara.jpg) |
| ![병기 도감](docs/images/10_mech.jpg) | ![튜토리얼](docs/images/11_tutorial.jpg) |
| ![엔딩](docs/images/12_ending.jpg) | |

## 검증 범위와 제한

- ISO를 되읽어 파일 10,803개의 색인과 압축, 바꾸지 않은 파일이 원본과 같은지를 검사했습니다.
- PCSX2에서 치트를 써 가며 14개 세력의 시작과 몇 턴 진행, 특별 플랜, 개발, 전투, 도감, 튜토리얼, 저장과 불러오기를 확인했습니다.
- 엔딩 43종과 제작진 명단은 메모리 값을 바꿔 차례로 띄워 확인했습니다.
- 원본 ISO → xdelta → 결과 ISO의 해시가 맞는지 확인했습니다.

**치트로 건너뛰며 본 것이라 처음부터 엔딩까지 정상적으로 이어서 플레이하지는 않았고, PS2 실기에서는 확인하지 못했습니다.** 오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 이미지나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `translation/`: 한국어 번역(일본어 원문은 뺌)
- `tools/`: 제작 도구와 패치 적용(`apply_release.py`)
- `patches/`: PCSX2용 16:9 와이드 패치
- `docs/`, `validation/`, `LICENSES/`: 문서, 해시 기록, 글꼴 라이선스

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
