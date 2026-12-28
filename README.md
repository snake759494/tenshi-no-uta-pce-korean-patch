# 천사의 시 (PC엔진 SUPER CD-ROM²) 비공식 한글패치

PC엔진 SUPER CD-ROM² 일본판 **天使の詩** 비공식 한국어 패치입니다. 모든 문장을 직접 번역했습니다. (v1.0.4, 2026-12-28)

**[패치 다운로드](../../releases/latest)** · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에는 패치 파일 `Tenshi_no_Uta_PCE_KO_v1.0.4.xdelta` (약 0.9MB, 무압축) 하나만 있습니다. 게임 원본과 완성 이미지는 제공하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『천사의 시』(天使の詩)는 니혼 텔레넷이 1991년 10월 25일 발매한 PC엔진 SUPER CD-ROM² 롤플레잉 게임입니다. 개발은 리옷(RIOT)이 맡았습니다.

켈트 신화를 바탕으로 한 세계에서, 로스코몬 마을의 청년 케알과 연인 클레어가 결혼을 앞두고 세례를 받으러 떠나는 여행에서 이야기가 시작됩니다. 드루이드 승려 부젠, 검사 지토, 펜잔스 마을의 소녀 엔야와 함께 에린과 브리타니아를 누비며, 부활한 마왕 루키펠에 맞섭니다.

## 적용할 원본

모든 트랙이 하나로 합쳐진 BIN(2352바이트 섹터, 트랙 33개)입니다.

| 항목 | 값 |
| --- | --- |
| 원본 BIN 크기 | 502,144,944 바이트 |
| 원본 BIN MD5 | `105018abed529992a6effddec29b2107` |
| 원본 BIN SHA-1 | `c6175f03e9ad356d51167e2cb44a12df779dd509` |
| 원본 BIN SHA-256 | `56b56fd6c50673a27dfcd3fcc1dc4b567ca469910d75f540b195879e054983bf` |
| xdelta 크기 | 900,184 바이트 |
| xdelta SHA-256 | `9f58a79261506246e8d2460710b48c419e8c230abe13828988fba369871189b4` |
| 결과 BIN 크기 | 502,144,944 바이트 (원본과 같음) |
| 결과 BIN MD5 | `23e89df459ddbd96aabb8a623e754efe` |
| 결과 BIN SHA-256 | `1acf7cb708358efe7c90ed1c1b0f75ef1a5dc6ff22f77f245906f2954afbac51` |

## 적용 방법
1. 원본을 **BIN 하나 + CUE** 로 준비합니다.
   - CHD를 갖고 있으면 `chdman`으로 풉니다.
     ```
     chdman extractcd -i "Tenshi no Uta (Japan).chd" -o "Tenshi no Uta (Japan).cue" -ob "Tenshi no Uta (Japan).bin"
     ```
   - 트랙별로 나뉜 BIN은 하나로 합친 뒤 해시가 위와 같은지 확인하세요.
     ```powershell
     Get-FileHash -Algorithm MD5 -LiteralPath '.\Tenshi no Uta (Japan).bin'
     ```
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 BIN, Output File = 새 파일명)
   ```
   xdelta3 -d -s "Tenshi no Uta (Japan).bin" Tenshi_no_Uta_PCE_KO_v1.0.4.xdelta "Tenshi no Uta (Korean).bin"
   ```
3. 원본 `.cue` 를 복사해 이름을 바꾸고, 첫 줄 `FILE "..."` 을 새 BIN 파일명으로 고칩니다.
4. 만들어진 `.cue` 를 PC엔진 CD를 지원하는 에뮬레이터에서 실행합니다. **시스템 카드 3.0(SUPER CD-ROM²)** 이 필요합니다.

원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 이어 하기는 게임 안의 저장을 쓰세요.

## 한글화 범위
- 대사·사건·메뉴·전투·상점·저장 문구 전체 직접 번역 (기계 번역 사용하지 않음)
- 도구 128종, 마법, 적과 보스 이름, 메모 43종
- 이름 뒤의 조사(은/는, 이/가, 을/를, 와/과)를 받침에 맞게 자동 선택
- 음성만 나오던 이벤트 영상에 한글 자막
- 미니게임 3종의 문구, 오프닝의 이름·성우 표기, 스태프롤
- 타이틀: 원본 로고를 가리지 않게 아래에 작은 「천사의 시」 표기
- 글꼴: 갈무리 (원래 크기 그대로 사용)

### 그대로 둔 것
- 타이틀 로고, 원본부터 영어인 표기, 음악·음성·효과음은 원본 그대로입니다.
- 영상 끝부분의 네 문장은 원본이 화면을 먼저 꺼서 자막이 없습니다. 숨은 콩트의 제목 그림도 일본어 그대로이며 자막으로 표시합니다.

## 확인 범위와 알려진 한계
- 원본 → xdelta → 결과가 바이트 단위로 같은 것을 확인했습니다. 번역문 전체와 디스크에 넣은 글자 모양도 전수 대조했습니다.
- 에뮬레이터(Mesen)에서 치트와 구역 이동을 써 가며 43개 구역, 보스전, 월드맵과 던전의 일반 전투, 전멸, 상점, 저장과 불러오기, 메모 전체, 미니게임, 영상을 확인했습니다.
- **처음부터 끝까지 정상적으로 이어서 플레이하지는 않았습니다.**
- 확인할 때 시스템 카드 대신 직접 만든 대체 프로그램을 썼습니다. **실제 시스템 카드 3.0과 PC엔진 실기에서는 확인하지 않았고, 소리도 확인하지 못했습니다.**
- 위 해시와 같은 이미지에만 적용하세요.

문제를 발견하면 Issues에 상황과 화면을 함께 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![오프닝 — 결혼을 앞둔 아침](docs/images/02_opening.png)<br>오프닝 — 결혼을 앞둔 아침 | ![동굴 탐험](docs/images/03_cave.png)<br>동굴 탐험 |
| ![마을과 메뉴](docs/images/04_menu.png)<br>마을과 메뉴 | ![일행의 상태](docs/images/05_party.png)<br>일행의 상태 |
| ![능력치](docs/images/06_status.png)<br>능력치 | ![도구](docs/images/07_item.png)<br>도구 |
| ![이야기를 적어 두는 메모](docs/images/08_memo.png)<br>이야기를 적어 두는 메모 | ![상점](docs/images/09_shop.png)<br>상점 |
| ![일반 전투](docs/images/10_battle.png)<br>일반 전투 | ![일반 전투 — 지토의 공격](docs/images/11_battle2.png)<br>일반 전투 — 지토의 공격 |
| ![보스전 — 마왕 루키펠](docs/images/12_boss.png)<br>보스전 — 마왕 루키펠 | ![미니게임 — 스네이크 박스](docs/images/13_minigame.png)<br>미니게임 — 스네이크 박스 |
| ![이벤트 영상의 한글 자막](docs/images/14_movie1.png)<br>이벤트 영상의 한글 자막 | ![이벤트 영상의 한글 자막 2](docs/images/15_movie2.png)<br>이벤트 영상의 한글 자막 2 |
| ![저장 목록](docs/images/16_save.png)<br>저장 목록 | ![체피오트 왕과의 대화](docs/images/17_king.png)<br>체피오트 왕과의 대화 |

## 재빌드
번역문(`text/ko`)과 제작 도구(`tools`)를 공개합니다. 방법은 [docs/BUILD.md](docs/BUILD.md), 글꼴은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요. 게임 원본·일본어 원문·글꼴 파일은 넣지 않았습니다.
