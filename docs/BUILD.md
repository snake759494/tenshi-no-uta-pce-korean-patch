# 직접 빌드하기

## 준비물
- 원본 BIN(README의 해시와 일치)을 `work/orig.bin`, 큐시트를 `work/orig.cue` 로 둡니다. 모든 명령은 `tools` 폴더의 바깥(작업 폴더)에서 `PYTHONUTF8=1` 로 실행합니다.
- `work/data.iso` — 원본 데이터 트랙(00:47:65부터)의 섹터에서 2048바이트씩만 모은 파일
- `work/text.json`, `work/k80.bin` — 원본에서 뽑은 대사 위치 자료와 커널. 일본어 원문이 들어 있어 넣지 않았습니다. `scn.py`, `script.py`, `dump.py` 로 만듭니다.
- Python 3.12 이상, `pip install pillow numpy`
- 글꼴: `FONT_CREDITS.md` 참고
- xdelta3, chdman

## 번역문
`text/ko` 의 파일을 `tr/` 에 둡니다. `00~09` 는 `번호|대사`, `kern` 은 메뉴와 전투 문구(`섹터:오프셋|문구`), `extra` 는 추출에서 빠졌던 대사(`구역:오프셋|대사`), `memo` 메모, `place` 지명, `mini` 미니게임, `staff` 스태프롤, `sub`·`cue` 영상 자막입니다. `/` 는 줄바꿈, `|` 는 쪽 넘김, `{은}` 처럼 중괄호로 묶은 것은 자동 조사입니다.

## 순서
1. `build.py` — 번역문·글꼴·코드를 넣은 데이터 트랙 `work/new.iso`
2. `verify.py`, `kdiff.py` — 넣은 문구를 다시 읽어 번역문과 대조 (불일치 0이어야 함)
3. `pack.py` — BIN/CUE/CHD와 xdelta 작성, 바뀐 섹터의 오류 정정 값 재계산

## 검수 도구
- `run.py`, `hle.lua`, `play.lua`, `p.sh` — Mesen을 창 없이 띄워 키 입력·구역 이동·메모리 접근·화면 저장. `hle.lua` 는 시스템 카드의 기능을 흉내 낸 대체 프로그램입니다.

도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요할 수 있습니다.
