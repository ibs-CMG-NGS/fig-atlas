# 0010. 패키지 이름은 Figrism이다

- 상태: 채택
- 날짜: 2026-12-17

## 배경

0.4.x까지 이 패키지의 이름은 fig-atlas였다. atlas는 찾아보려고 모아 둔 자료를 뜻하고, 비슷한 이름의
저장소는 대부분 실제로 그림을 구경하는 갤러리다. 이 패키지는 그림을 만들고, 검사하고, 어떻게
만들었는지 기록한다. 이름은 그 점을 전혀 말해 주지 않았다.

이름은 다른 사람이 기대기 전에 바꾸는 것이 가장 싸다. PyPI 패키지와 DOI는 아직 없었지만, 이미 있는
프로젝트 저장소들이 `fig_atlas`를 import하고, `fa`를 실행하고, `.fig-atlas` 표식을 갖고 있었다.
그 그림들은 그대로 계속 빌드되어야 했다.

## 결정

1. **이름은 Figrism이다**("피그리즘"): FIGures Reproducible In Scientific Manuscripts. 글에서는
   Figrism으로 쓰고, 배포 이름·import 이름·저장소·명령은 `figrism`, 오믹스 팩은
   `figrism_omics`다.
2. **새 이름의 첫 릴리스는 0.5.0이다.** 0.4.x까지의 릴리스는 옛 이름을 유지한다.
3. **명령은 `figrism`이다.** 문서는 이 이름만 쓴다. `fa`는 옛 이름의 약자였다.
4. **옛 이름은 1.0까지 동작한다**: 명령 `fa`, `fig_atlas`와 `fig_atlas_omics` import, 그
   entry-point 그룹, `.fig-atlas` 표식, MCP 도구 이름 `fa_*`, 환경 변수 `FA_*`, 표시
   `# fa: allow-literal`과 `fa-allow:`. 명령과 import는 대신 무엇을 쓸지 알려 준다. 옛 모듈 이름은 새 이름과 똑같은 모듈 객체를 준다.
5. **파일 안의 식별자는 바꾸지 않는다**: 기록 형식 `fig-atlas/provenance@1`,
   `fig-atlas/provenance-index@1`, `fig-atlas/storyline-revision@2`, 그리고 SVG id의 salt. 이들은
   형식의 이름이고, 바꾸면 옛 기록을 읽을 수 없게 되고 모든 SVG가 달라진다.
6. **기록은 당시의 이름을 유지한다**: 지난 변경 기록, 계획, 태그.

## 결과

- fig-atlas로 만든 프로젝트 저장소는 고치지 않아도 0.5로 그림을 빌드한다.
  [fig-atlas에서 옮겨 오기](../howto/move_from_fig_atlas.md)에 무엇을 언제 바꾸면 좋은지 있다.
- 모듈 이름을 글자로 비교하는 코드(`name.startswith("fig_atlas")`)는 옛 이름 지원으로 해결되지
  않으므로 고쳐야 한다. 이것을 경고해 줄 수 있는 것은 없다.
- 두 배포판 모두 `fig_atlas` 폴더와 `fa` 명령을 갖고 있다. 그래서 옛것을 먼저 지우거나 새 환경을
  만든다.
- `tests/test_old_names.py`가 여기서 약속한 옛 이름을 지키고, `tests/test_package_name.py`는 옛
  이름이 다른 곳에 나타나면 실패한다.
