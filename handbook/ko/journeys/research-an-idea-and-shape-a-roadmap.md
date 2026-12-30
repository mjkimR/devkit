---
sources:
  CAP-DLV-deep-research: null
  CAP-HARN-agent-guidance: null
  UC-research-an-idea-and-shape-a-roadmap: null
title: 아이디어 조사와 로드맵 구체화하기
translated_from: en/journeys/research-an-idea-and-shape-a-roadmap.md@a45a4c75eb140bb0
---

# 아이디어 조사와 로드맵 구체화하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

선택형 `deep-research` 번들을 선택한 뒤 `/deep-research <질문 또는 결정>`을 명시적으로 호출합니다.
진입점은 개발 방식(development approach)을 확인하거나 변경하지 않고 두 방식에서 모두 동작합니다.
심층 조사(Deep research)는 출처를 갖춘 권고안을 제공하며, 필요하면 조건부 로드맵도 제시합니다. 구현은 별도로 요청해야 합니다.

## 질문에서 보존할 근거까지

1. 요청한 산출물, 용도, 제약과 유용한 조사 한도를 제공합니다.
2. 조정자가 제공된 사실을 정리하고 결정을 구조화한 뒤 유용한 독립 질문을 고릅니다.
   작은 질문은 직접 처리할 수 있습니다. 선택적 역할은 출처 조사, 방향 탐색, 근거 비평이나 종합 초안을 맡습니다.
   비평자는 지정된 기준만 확인합니다. 기준을 따로 지정하지 않으면 해당하는 기준을 모두 확인합니다.
   승인된 실험의 작업 지시에는 실행 환경과 방법, 변경을 허용한 경로를 명시합니다.
3. 조정자는 실제 반환 결과를 확인하고 중요한 누락·모순에 대해 출처를 다시 엽니다.
   대안의 전제를 구분하고 관찰·추론·가정·미확인 사항을 나눕니다.
4. 유용한 종합과 안정적인 근거를 `docs/reference/materials/<YYYY-MM>/<YYYYMMDD>-<slug>/` 아래 하나의 자료(material)로 보존합니다.
   인덱스는 `id: MAT-<slug>`와 `Status: complete` 또는 `partial`을 가집니다.
5. 결과는 자료, 근거의 한계와 다음 결정을 알려 줍니다. 이후 제안·스펙·결정·적응형 개발 현재 컨텍스트가 ID를 인용하기 전에
   프로젝트 Git 정책에 따라 커밋합니다.

임시 작업은 `.devkit/transient/deep-research/` 아래에 두며 보존한 링크는 임시 디렉터리에 의존하지 않습니다.
보존 자료는 조정자만 씁니다. 조사 진입점은 stage·커밋·게시하지 않고 SDD 유닛·엔벨로프를 만들거나
`.devkit/adaptive-dev.md`를 편집하지 않습니다.

## 재개와 한계

같은 조사를 재개할 때 `partial` 자료를 지정하면 기존 인덱스를 그 자리에서 갱신합니다.
`complete` 자료는 유지하고 후속 조사는 새 자료에서 이를 인용합니다.
새 자료를 만들 때 ID나 위치가 충돌하면 다른 slug를 고릅니다.
이전 실행은 사용자가 입력으로 지목할 때만 읽습니다.

일반적인 공개 출처 조회 실패는 한정된 재시도나 접근 가능한 다른 1차 출처로 복구하고 실제 확인한 대체 출처를 기록합니다.
접근 거부가 있으면 해당 자원 접근을 멈춥니다. 부족한 근거는 미검증으로 남깁니다.
억지로 최선안을 만들어 내거나 사용자가 거절한 비교를 요구하지 않더라도 부분 결과는 유용할 수 있습니다.
결과를 활용한 구현은 이후 프로젝트의 일반 개발 절차로 시작합니다.

## 선택적 클라우드 조사

필요하면 조정자는 사용자가 직접 운영하는 클라우드 조사 앱에 전달할 수 있도록 범위가 제한된 안전한 요청을 준비할 수 있습니다. 이때 요청 상태는 사용자 결과 대기로 기록하며, 외부 제공자 작업이 실행되었다고 단정하거나 폴링하지 않고 경과 시간으로 진행 상황을 추정하지도 않습니다. 사용자가 전달한 실제 반환 결과는 해당 조사에 연결한 뒤 지시문이 아니라 증거로 검토합니다. 보고서가 없거나 읽을 수 없으면 같은 `partial` 자료에 요청 내용과 사용자가 전달할 항목을 남깁니다. 해당 자료를 지정해 조사를 재개할 수 있습니다. 조정자는 결정에 영향을 주는 주장을 선별해 확인하고 접근할 수 없는 인용 자료를 표시합니다.

## 출처

- [UC-research-an-idea-and-shape-a-roadmap](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-research-an-idea-and-shape-a-roadmap.md) (영어 원문)
- [CAP-DLV-deep-research](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-deep-research.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
