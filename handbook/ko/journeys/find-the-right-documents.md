---
sources:
  ADR-repository-viewer: null
  CAP-DOCS-document-lookup: null
  CAP-DOCS-document-model: null
  CAP-DOCS-document-search: null
  CAP-DOCS-namespaces: null
  UC-find-the-right-documents: null
title: 필요한 문서 찾기
translated_from: en/journeys/find-the-right-documents.md@0ba47067dd500465
---

# 필요한 문서 찾기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

가장 구체적인 단서부터 사용합니다. 예시는 devkit 저장소의 문서를 대상으로 합니다.

| 단서 | 명령 |
| --- | --- |
| 문서 ID 또는 별칭(Alias) | `uv run devkit docs resolve CAP-DOCS-document-model` |
| 특정 규칙 | `uv run devkit docs resolve 'CAP-DOCS-document-model#archive-placement'` |
| 수정할 코드 | `uv run devkit docs list capability --file packages/devkit-docs/src/` |
| 알고 싶은 내용 | `uv run devkit docs search "archive placement" --kind capability` |

결과에서 경로와 상태를 읽습니다. 규칙을 조회하면 줄 번호도 나옵니다.
[검색](../areas/search.md)에서는 ID, 별칭, 경로 또는 파일 이름이 정확히 일치하면 먼저 표시합니다.
설계 번들은 ID나 번들 경로를 사용합니다. 공통 파일 이름인 `design.md`만으로는 하나의 설계를 특정할 수 없습니다.

## 필요한 참조 따라가기

```sh
uv run devkit docs refs CAP-DOCS-document-model
uv run devkit docs refs CAP-DOCS-document-model --direction in
uv run devkit docs refs ADR-repository-viewer --supersedes --direction in
```

첫 번째 명령은 이 문서가 참조하는 대상을, 두 번째 명령은 이 문서를 인용한 문서를 보여 줍니다.
세 번째 명령은 어떤 결정이 기존 결정을 대체했는지, 일부만 대체했다면 어느 조항이 바뀌었는지 보여 줍니다.
결과가 더 있으면 `[NEXT_CMD: ...]`를 따라갑니다. 관련 부분을 읽고 전체 ID를 인용합니다.

## 간접적인 영향 추적하기

기능 문서를 직접 인용하거나 다른 문서 하나를 거쳐 인용하는 문서를 찾으려면
`uv run devkit docs graph paths CAP-DOCS-document-model --direction in --depth 2 --limit 10`을 실행합니다.
기본적으로 그래프는 모든 네임스페이스에서 현재 문서를 대상으로 합니다.

각 `[PATH]`에는 경로를 구성하는 `[HOP]`의 번호가 나옵니다. 인용 원문을 확인하려면
`uv run devkit docs graph detail HANDLE`의 `HANDLE`을 해당 구간의 `handle` 값으로 바꿔 실행합니다.
인용이 바뀌었다면 경로를 다시 조회해 새 값을 받습니다.

유스케이스 단계와 화면 요소의 대응 관계를 보려면 `uv run devkit docs graph paths UX-ID --matrix step-element`의
`UX-ID`에 UX 문서(UX document)의 ID를 넣습니다. 가능한 동작을 확인하려면 `--matrix element-action`을 사용합니다.
두 경우 모두 `--depth`는 생략합니다.

선택 사항인 그래프 엔진은 읽기 전용 Cypher 쿼리를 직접 작성해 실행할 때만 필요합니다.
`uv run devkit docs graph schema`에서 지원하는 관계와 쿼리 예시를 확인합니다.

여러 요청을 묶을 때는 각각 `seed`를 지정합니다. 들어오는 링크와 나가는 링크를 비교하려면
`uv run devkit docs graph paths --batch '[{"seed":"CAP-DOCS-document-model","direction":"in"},{"seed":"CAP-DOCS-document-model","direction":"out"}]'`를 실행합니다.

## 다시 활용할 관찰 결과 찾기

`uv run devkit docs search "query" --kind knowledge`로 지식(Knowledge)을 검색합니다.
같은 문서 ID와 파일에 여러 항목이 있을 수 있으므로 검색 결과마다 `address`를 보관합니다.
`uv run devkit docs show <address>`로 해당 항목을 열어 출처를 확인한 뒤 활용합니다.
파일 목록을 보려면 `uv run devkit docs list knowledge`를 실행합니다.

## 필요한 경우 검색 범위 넓히기

- 등록된 패키지 안에서 `list`와 `search`는 해당 네임스페이스와 전역 문서를 포함합니다.
  다른 패키지에 미치는 영향까지 보려면 `--all-namespaces`를 사용합니다. `resolve`와 `refs`는 항상 저장소 전체를 조회합니다.
- 폐기한 문서, 대체된 결정, 완료한 명세 번들, 반환된 적응형 개발(Adaptive development) 시도와 그 밖의 종결된 기록을
  보려면 `--history`를 추가합니다. 이력 문서도 ID로 직접 조회할 수 있습니다.
- 요청을 인수한 뒤 원래 제안 ID를 조회할 수 없으면 `specs/` 아래의 `pickup.yaml` 파일에서 그 ID를 찾습니다.
  시도 사이의 반환 링크를 따라가면 현재 담당 문서를 찾을 수 있습니다. `resolve`와 `refs`는 이 기록을 따라가지 않습니다.
  링크가 빠졌거나 담당 문서가 둘 이상이면 소유 관계가 확인되지 않은 것으로 봅니다.
- `DOCS_RULE_UNRESOLVED`가 나오면 기능 ID만 조회해 현재 규칙 이름을 확인합니다.
  `DOCS_ID_UNRESOLVED`가 나오면 의도로 검색합니다. ID나 규칙이 중복되면 표시된 위치를 확인하고 중복을 해소한 뒤 대상을 선택합니다.

## 출처

- [UC-find-the-right-documents](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/documents/UC-find-the-right-documents.md) (영어 원문)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md) (영어 원문)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md) (영어 원문)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-search.md) (영어 원문)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md) (영어 원문)
- [ADR-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/direction/decisions/2026-11/20261102-repository-viewer.md) (영어 원문)
