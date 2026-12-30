---
sources:
  CAP-DLV-adaptive-development: null
  CAP-DLV-adaptive-kernel: null
  UC-extend-adaptive-development: null
title: 도메인 번들로 적응형 개발 확장하기
translated_from: en/journeys/extend-adaptive-development.md@f420a9b0366307ef
---

# 도메인 번들로 적응형 개발 확장하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

게임 프로젝트에서는 엔진 변경을 반영하기 전에 플레이 테스트가 필요할 수 있습니다. 이 검토를 적응형 확장(Adaptive extension)에
담으면 여러 프로젝트가 `development`와 도메인 번들을 함께 선택해 재사용할 수 있습니다. 번들을 시험하고 사용하는
환경에 `devkit-development`를 설치합니다.

## 동기화 전에 번들 검사하기

1. `adaptive/extension.toml`을 `document` 자산으로 제공합니다. 예를 들어 번들 안의 서브에이전트에
   `play-critic` 역할을 부여하고 `playtest` 게이트(Gate)에 등록합니다. 커널의 `implementer` 역할에 더 좁은 권한을
   적용하려면 고유한 ID로 이 역할을 확장하고 역할 파일을 제공합니다.
2. 작업 단위 검사(Task tier)와 일괄 검사(Batch tier)를 각각 어떤 경로에 적용할지 선언합니다.
   조정자가 시작할 때 읽을 문서와 Host 전용 경로, 다음 세션에 넘길 항목의 제목도 추가합니다.
3. 번들 소스에서 `devkit adaptive extensions check --bundle <dir> --resolve-commands`를 실행합니다.
   번들 테스트에 예상 계획을 고정합니다. 게임 예시에서는
   `devkit adaptive plan --bundle <dir> --tier gate:playtest --paths src/engine/`을 실행해 봅니다.
   `task`와 `batch`로도 반복합니다. 프로젝트의 기본 개발 방식과 관계없이 계획을 확인할 수 있습니다.
   적응형 작업을 진행할 때 조정자가 계획에 나온 검사를 실행하고 역할을 배정합니다.

## 번들을 사용하는 프로젝트 확인하기

적응형 개발(Adaptive development)을 쓰는 프로젝트에서 번들을 선택하고 동기화합니다.
`.devkit/config.toml`의 `[tool.devkit-adaptive]` 아래에 프로젝트 전체 검증을 일괄 검사로 추가합니다.
`devkit adaptive extensions show`로 합쳐진 역할과 검사, 경로별 지침을 확인합니다.
`ADAPTIVE_EXTENSION_CONFLICT`가 두 출처를 가리키면 충돌한 항목의 이름을 바꾸거나 프로젝트에서 번들 항목을 끕니다.

조정자가 각 작업의 범위를 점검하고 해당 검사를 실행합니다. 지침에서 요구하거나 조정자가 필요하다고 판단하면
플레이 테스트 게이트를 실행합니다. 반영 전에는 합친 결과를 검증하고 갱신할 문서를 검토합니다.
`.devkit/adaptive-dev.md`에 필수 제목을 갖추고 `Source:` 줄에 작업 커밋의 16진수 ID를 적은 뒤
`devkit adaptive context check`를 실행합니다.

## 출처

- [UC-extend-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-extend-adaptive-development.md) (영어 원문)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md) (영어 원문)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md) (영어 원문)
