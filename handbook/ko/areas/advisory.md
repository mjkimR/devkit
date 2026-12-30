---
sources:
  ARCH-08-1-agent-output: null
  CAP-ADV-agent-advisory-protocol: null
title: 어드바이저리
translated_from: en/areas/advisory.md@5227628906f3d447
---

# 어드바이저리

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

에이전트 어드바이저리(Agent advisory)는 작업 결과와 다음 행동을 알려 줍니다. 호출자는 첫 줄의 코드로 상황을 구분합니다. 설명 문구는 바뀔 수 있습니다.

## 결과 읽기

| 첫 줄 | 의미 | 대응 |
| --- | --- | --- |
| `[ERROR]` | 검사가 실패했거나 작업을 실행할 수 없음 | `[ACTION]`의 모드에 따릅니다 |
| `[WARN]` | 경고와 함께 작업 성공 | `CONTINUE`에 따라 사용자에게 알립니다. `--strict`에서는 경고가 종료 코드 `0`을 `1`로 바꿀 수 있습니다 |
| `[NOTICE]` | 공유할 정보와 함께 작업 성공 | `NOTE`에 따릅니다. 수정 방법이 없는 짧은 알림은 지시문을 생략할 수 있습니다 |

`[TARGET]`은 대상 입력을, `[FIX]`는 해결 방법을, `[REPORT]`는 사용자에게 알릴 내용을 가리킵니다. `-q`는 텍스트 모드에서 알림을 숨깁니다. 진단 로그는 `-v`로 확인합니다.

## 다음 행동 정하기

| 오류 모드 | 다음 행동 |
| --- | --- |
| `INPUT_ERROR` | 입력을 고친 뒤 다시 실행합니다. 커밋 검사에서 테스트가 실패한 경우도 여기에 해당합니다 |
| `AUTO` | 제시된 수정을 한 번 실행하고 원래 작업을 한 번 재시도한 뒤 멈춥니다 |
| `BLOCKED` | 정책상 거부된 사실을 보고하고 멈춥니다 |
| `INTERACTION` | 제안된 수정을 적용하기 전에 사용자에게 묻습니다 |
| `MAINTENANCE` | 도구의 결함을 별도로 고칠 수 있도록 보고합니다 |
| `HALT` | 남은 상태를 보고하고 수동 복구 없이 멈춥니다 |
| `DEFER` | 작업을 실행하지 못한 이유와 다시 시도할 시점을 알립니다 |

예를 들어 수정한 코드가 검사에 실패하면 해당 코드를 고칩니다. 보호 브랜치에서 거부되면 정책에 대한 결정이 필요합니다. `[FIX]`가 표시됐다는 이유만으로 실행 권한이 생기지는 않습니다.

## 직접 만드는 도구에서 사용하기

[CLI 도구 키트](cli.md)는 JSON 모드에서 실패를 `{"error": {...}}`로 출력합니다. 고정된 `code`와 내부의 `advisory`를 읽으십시오. 성공 결과의 `notices`에는 경고와 알림이 들어갈 수 있습니다.

Python에서는 `devkit.advisory`의 오류를 발생시키고 경고와 알림을 결과와 함께 반환합니다. 라이브러리가 오류 필드에서 모드를 도출합니다. `advisory:python` 프리셋(Preset)은 Python 지침과 함께 서로 무관한 예외 클래스가 같은 코드를 쓰는지 검사하는 `RULE-advisory-unique-code`를 추가합니다.

## 출처

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md) (영어 원문)
- [CAP-ADV-agent-advisory-protocol](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md) (영어 원문)
- [Advisory reference](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/reference/development/reference/advisory.md) (영어 원문)
