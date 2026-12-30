---
sources:
  ARCH-08-1-agent-output: null
  CAP-ADV-agent-advisory-protocol: null
  CAP-CMP-bounded-execution: null
title: 컴팩트 명령 출력
translated_from: en/areas/compact.md@d5982112040e6a39
---

# 컴팩트 명령 출력

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

테스트나 빌드의 출력이 길면 `devkit run`을 사용하십시오. 실행기는 전체 로그를 보관하고 에이전트에게 컴팩트 출력(Compact output)으로 결과를 보여 줍니다. 배경은 [개념](../concepts.md)을 참고하십시오.

## `devkit run`으로 명령 실행하기

```sh
devkit run -- just test
devkit run -- uv run pytest tests/unit/test_scan.py -k timeout
devkit run --format json -- npm run lint
```

실행기 옵션은 실행할 명령어 앞에 지정하며, 명령어 구분자(`--`) 이후의 모든 인자는 대상 프로그램에 그대로 전달됩니다.
대상 명령어는 현재 작업 디렉터리에서 표준 입력(stdin)이 닫힌 상태로 실행되므로, 예기치 않게 사용자 입력을 기다리느라 에이전트 세션이
무한정 멈추는(hang) 현상을 방지합니다. 여러 명령어를 연속해서 실행해야 할 때는 이를 조합한 작업 레시피를 실행기에 전달하십시오
(`devkit run -- just lint`). `devkit run`은 개별 명령 실행을 래핑할 뿐, 다중 명령의 실행 순서를 자체적으로 계획하지 않습니다.

## 결과 읽기

```text
[RUN: "just test" outcome=failed exit=1 log=/tmp/devkit-run-501/<project>/20261026-101500-just-ab12.log]
[RUN_SUMMARY: "3 failed, 412 passed in 21.4s"]
[RUN_FAILURE: "tests/unit/test_x.py::test_y" kind=failed message=-]
[RUN_WARNING: "DeprecationWarning: ..." location=tests/test_x.py:12]
[RUN_OMITTED: summaries=0 failures=0 warnings=2 advisories=0 output=0]
[RUN_OUTPUT: shown=8000 omitted=31250 filtered=840]
<excerpt>
```

- `[RUN]`은 실행 결과, 대상 명령어 자체의 종료 코드, 전체 로그 파일 경로를 표시합니다.
- `[RUN_SUMMARY]` 줄은 도구가 자체 출력한 최종 요약 내용입니다(pytest, ruff, mypy, Pyright, tsc, Jest, Vitest,
  Playwright, cargo, ESLint, Prettier, 커버리지 총계 및 `devkit rules` 요약 형식을 자동 인식합니다). 별도의 요약 형식이
  인식되지 않는 명령어가 성공적으로 완료된 경우에는 표준 출력의 마지막 줄들을 대신 표시합니다(`[RUN_LAST_LINE]`).
- 명령어가 실패한 경우에 한해, 발췌문에서 생략된 실패 테스트 항목을 `[RUN_FAILURE]`로 표시하여 해당 노드 ID로 즉시 재실행할 수 있도록
  지원합니다. 발췌문은 진행 표시나 불필요한 노이즈를 필터링한 후 출력의 시작과 끝부분만을 균형 있게 보여줍니다.
- `[RUN_OMITTED]`는 예산 초과로 화면에 표시되지 못한 항목 수를 집계합니다. 어떤 내용도 조용히 누락되지 않습니다. 발췌문 내의 모든
  생략 마커에는 해당 마커가 대체하는 로그 파일의 라인 번호 범위가 명시되므로, `sed -n 'A,Bp' <log>` 명령어로 생략된 부분을 정확하게
  확인할 수 있습니다.

실행 중인 하위 `devkit` 명령어가 출력한 어드바이저리 블록은 원형 그대로 추출되어 stderr로 전달되며, 가장 중요한 오류 블록이 맨 마지막에
위치합니다. 이를 통해 주변 로그 출력이 잘려 나가더라도 에이전트가 다음 행동을 결정하는 핵심 지시문인 `[ACTION]`을 온전히 확인할 수
있습니다([어드바이저리](advisory.md)).

## 종료 코드

실행기는 성공하면 `0`, 실패하면 `1`로 종료합니다. 원래 명령의 종료 코드는 `exit=`에 표시합니다. `--strict`에서는 전달된 `[WARN]` 때문에 성공한 작업도 `1`로 종료할 수 있습니다. 종료 코드 `2`는 명령 시작, 로그 쓰기 또는 인자 해석에 실패했다는 뜻입니다.

실행 중에 Ctrl-C를 누르면 실행기는 프로세스 그룹에 종료를 요청하고 남은 프로세스가 끝날 때까지 최대 5초 기다립니다. `[RUN]` 줄에 `outcome=interrupted`와 로그 경로를 표시합니다. 신호 번호가 `N`이면 종료 코드는 `128 + N`입니다. 실행기가 이미 명령의 종료 상태를 회수했다면 남은 백그라운드 프로세스에는 신호를 보내지 않습니다.

## 로그

로그는 워크트리 외부에 위치한 시스템 임시 디렉터리 내에 사용자별·프로젝트별 디렉터리(권한 `0700`)로 분리되어 안전하게 보관됩니다.
매 실행마다 단일 로그 파일이 생성되며, 프로젝트당 최신 20개까지만 보존됩니다. 전체 실행 기록이 온전히 보존되므로, 요약된 발췌 뷰만으로
원인을 파악하기 부족하다면 `rg`나 `sed` 명령어로 전체 로그를 직접 검토하십시오.

## 출력을 더 작게 만들기

명령어 실패 시 가장 많은 분량을 차지하는 것은 도구 자체의 오류 보고서이며, 이를 가장 확실하게 줄이는 방법은 도구 고유의 간소화 옵션을
활용하는 것입니다. 검증 레시피에 `pytest --tb=short`나 `ruff check --output-format=concise`와 같은 옵션을 적용하십시오
(`devkit-run` 지침에서도 이를 권장합니다). 지정한 임계값(`--slow-after`, 기본값 60초, `0` 지정 시 비활성화)보다 오래 걸리는 명령어에는
더 세부적인 타깃 실행을 권고하는 `RUN_SLOW_COMMAND` 알림이 추가됩니다.

## 에이전트 안내 방식

`devkit run`은 `devkit-agt` 패키지와 함께 배포됩니다. 자동 선택되는 `harness` 번들의 `devkit-run` 지침을 통해 에이전트가 이 실행기를
사용하고 검증 레시피에 적용하도록 안내합니다. 에이전트가 레시피 외부에서 개별 테스트나 검사 명령을 자주 실행한다면,
`devkit add harness:run`을 실행하여 선택형 프리셋을 추가하십시오. `AGENTS.md`에 실행기 사용을 권고하는 간결한 지침 한 줄이 등록됩니다.

커밋 게이트와 워크플로 검사에서도 동일한 실행기를 재사용합니다. 예를 들어 `verify-commands` 커밋 게이트는 모든 검증 명령어를 이 실행기를
통해 실행하며, 거부 메시지에는 제한된 컴팩트 뷰만 포함합니다([커밋 게이트](gate.md)). `devkit generated`도 실패한 재생성 명령을
같은 방식으로 보고합니다([생성 파일](generated.md)). Python 라이브러리 호출자는
`devkit_agt.features.compact.run_command`를 활용할 수 있으며, 이 함수는 표준 출력에 아무것도 직접 출력하지 않고
`CommandRun` 객체를 반환합니다. 이 객체의 `failure_details`가 두 곳에서 함께 쓰는 어드바이저리 상세 줄입니다.

## 출처

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md) (영어 원문)
- [CAP-ADV-agent-advisory-protocol](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md) (영어 원문)
- [CAP-CMP-bounded-execution](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/compact/CAP-CMP-bounded-execution.md) (영어 원문)
- [Compact reference](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/reference/development/reference/compact.md) (영어 원문)
