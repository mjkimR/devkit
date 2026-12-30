---
sources:
  CAP-DOCS-contract-evidence: null
  CAP-DOCS-docs-bundle: null
  CAP-DOCS-document-lookup: null
  CAP-DOCS-document-model: null
  CAP-DOCS-document-search: null
  CAP-DOCS-documentation-ownership: null
  CAP-DOCS-invariant-models: null
  CAP-DOCS-namespaces: null
  CAP-DOCS-volatile-remarks: null
title: 문서
translated_from: en/areas/documents.md@9c4ae5b342deefdc
---

# 문서

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

코드를 바꾸기 전에 [필요한 문서 찾기](../journeys/find-the-right-documents.md)에서 계약을 확인합니다.
문서를 쓸 때는 `uv run devkit get-context docs`부터 실행합니다. 자동으로 선택되는 `docs:core` 번들은
작성 지침, 템플릿, 문서 규칙과 `doc-writer` 역할을 제공합니다. 명세 주도 개발과 별개로 쓸 수 있습니다.
선택 사항인 `docs:docs-skeleton` 프리셋(Preset)은 없는 파일만 만들며, 이후에는 프로젝트가 파일을 관리합니다.

## 내용에 맞는 문서 고르기

| 독자의 질문 | 답을 적을 곳 |
| --- | --- |
| 어떤 동작을 기대할 수 있나요? | 관찰 가능한 동작은 기능 문서에, 정확한 구문은 레퍼런스에 씁니다. |
| 사람이나 에이전트가 어떤 목표를 이루나요? | 과정은 유스케이스에, 화면 요소는 각각의 UX 문서(UX document)에 씁니다. |
| 왜 이렇게 결정했나요? | 결정 기록에 남깁니다. |
| 내부에서 어떻게 동작하나요? | 작동 방식과 저장 데이터는 설계 문서에, 개념과 관계는 도메인 문서에 씁니다. |
| 이런 상황에서는 어떻게 해야 하나요? | 운영 가이드에서 해당 절차를 관리하는 문서로 안내합니다. |

독립적으로 관리할 세부 문서에는 별도 ID를 부여합니다. 지원 파일은 상위 문서와 함께 둡니다.
`docs/reference/background/glossary.md` 같은 배경 문서(Background document)에서 용어를 확인합니다.
프로젝트의 가치와 목표는 `docs/direction/steering/`에서 찾습니다. 같은 선택을 다시 묻기 전에
`docs/direction/intents/`에 의도 기록(Intent record)이 있는지 확인합니다.

UX 문서에서 특정 항목과 동작을 연결하려면 Content 목록 항목 끝에 ` {#item:files}`를,
Interactions 표의 Trigger 셀 끝에 ` {item:files}`를 붙입니다.
문서 안에서 이 키를 가진 항목이 하나일 때만 그래프가 동작을 해당 항목에 연결합니다.

## 문서를 변경해도 ID 유지하기

인덱스는 `docs/`와 `specs/` 아래에서 프런트매터에 유효한 `id`가 있는 마크다운 파일을 찾습니다.
조정 기록은 `reconcile_id`를 사용합니다. README, 템플릿, 점으로 시작하는 디렉터리, 심볼릭 링크와 메모 저장소는 제외합니다.
파일 형식에 문제가 있으면 `DOCS_DOCUMENT_INVALID` 경고를 내고 다른 문서는 계속 제공합니다.
읽을 수는 있지만 기록이 서로 충돌하는 백로그 요청이나 적응형 작업 공간(Adaptive workspace)에도 같은 경고가 나올 수 있습니다.
이런 문서는 찾아서 고칠 수 있도록 인덱스에 남겨 둡니다.

관계 필드나 인라인 코드 하나에 전체 ID를 적습니다. ID를 바꿀 때는 접두사가 같은 기존 ID를 `aliases`에
별칭(Alias)으로 남깁니다. ID와 별칭은 저장소 전체에서 고유해야 합니다. 모노레포에서는
`[[tool.docs.namespaces]]`에 패키지 소스 경로를 등록하고 문서는 `docs/packages/<name>/` 아래에 둡니다.

## 현재 동작과 계획 구분하기

`active`인 기능 문서는 현재 동작을 설명합니다. `[partial]` 규칙은 명시된 범위에서만 적용됩니다.
`[planned]` 표시를 붙인 계획된 규칙(Planned rule)이나 `status: planned`인 문서는 앞으로 구현할 방향을 나타냅니다.
이 표시만으로 작업을 배정하지는 않습니다. `approach: unassigned`와 `status: queued`가 있는 제안은
아직 개발 방식을 정하지 않은 [백로그](delivery.md) 요청입니다.

목록과 검색에서는 완료된 명세 번들과 반환된 적응형 개발 시도를 제외합니다. 여기에 남은 미해결 피드백은 계속 표시합니다.
지난 작업까지 보려면 `devkit docs list`나 `devkit docs search`에 `--history`를 추가합니다.

Living Spec 문서를 폐기할 때는 상태를 `retired`로 바꾸면서 해당 문서 루트 보관소(Docs-root archive)인
`_archive/` 아래로 옮깁니다. 나머지 경로와 ID, 별칭은 유지합니다. 지원 파일도 상위 문서와 함께 옮기고 링크를 고칩니다.
예를 들어 완료한 마일스톤은 `docs/_archive/work/roadmap/`에 둡니다. 소유 범위를 판별하는 논리 경로(Logical path)에서는
`_archive/`를 빼고, 조회 결과에는 실제 파일 위치를 표시합니다.

## 규칙과 테스트 근거 확인하기

```sh
uv run devkit docs show 'CAP-DOCS-document-model#archive-placement'
uv run devkit docs evidence CAP-DOCS-document-model --status unlinked
```

`show`로 규칙과 그 규칙이 인용한 결정, 진입점, 진행 중인 작업을 확인합니다. 규칙을 조회하면 테스트 근거도 수집합니다.
문서 ID만 넘기면 수집을 건너뜁니다. pytest에서는 `@pytest.mark.contract("CAP-DOCS-document-model#archive-placement")`
같은 계약 마커(Contract marker)로 테스트가 확인하는 규칙을 지정합니다.

규칙 상태(Rule status)는 테스트 수와 함께 봅니다. `linked`는 집계 대상 테스트가 규칙을 가리킨다는 의미입니다.
테스트 통과 여부는 따로 확인합니다. `unlinked`는 규칙을 가리키는 집계 대상 테스트가 없다는 뜻입니다.
`planned`와 `partial`이 두 상태보다 우선합니다. 누락된 근거 출처에 따라 `unlinked` 판정이 달라질 수 있으면
`status=-`로 표시해 판단을 보류합니다.

## 여러 기능에 걸친 규칙 확인하기

공통 규칙은 `docs/direction/invariants/`의 불변 조건 문서(Invariant document) 한 곳에서 관리합니다.
규칙 ID를 넣어 `uv run devkit docs show INV-ID#slug`를 실행합니다. 모델이 있으면
`uv run devkit docs model check INV-ID`로 각 구성을 검사합니다. 전체 실행 결과가 예상과 일치하면
모델 실행 기록(Model run record) `record.json`을 씁니다. `--only`를 쓰면 기록을 그대로 둡니다.
기록은 모델 입력에 대한 근거이므로 구현은 따로 확인합니다.

## 일시적인 상황 기록하기

임시 메모(Volatile remark)에는 후속 조치가 없는 주의 사항, 진단 단서, 검증하지 않은 환경이나 제약을 기록합니다.
조치가 필요하면 피드백에 남깁니다. `uv run devkit docs remarks list --signal drifted`로 기준 파일이 바뀌거나 사라진 메모를 찾습니다.
내용이 여전히 유효한지 확인한 뒤 `uv run devkit docs remarks renew <remark-id>`를 실행합니다.
해결한 메모는 작성자가 `remarks/<area>/` 아래의 해당 파일을 직접 삭제합니다. 신호가 떠도 자동으로 지워지지 않습니다.

## 출처

- [CAP-DOCS-docs-bundle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md) (영어 원문)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md) (영어 원문)
- [CAP-DOCS-documentation-ownership](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md) (영어 원문)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md) (영어 원문)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-search.md) (영어 원문)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md) (영어 원문)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md) (영어 원문)
- [CAP-DOCS-volatile-remarks](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-volatile-remarks.md) (영어 원문)
- [CAP-DOCS-invariant-models](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-invariant-models.md) (영어 원문)
