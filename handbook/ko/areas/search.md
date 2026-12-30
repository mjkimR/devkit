---
sources:
  CAP-DIST-context-and-playbooks: null
  CAP-DOCS-document-search: null
  CAP-SRCH-document-search: null
title: 검색
translated_from: en/areas/search.md@636e5598c850ef1d
---

# 검색

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

찾을 대상에 따라 명령을 선택합니다.

```sh
uv run devkit docs search "link integrity between documents" --kind capability
uv run devkit playbook search "review open feedback" --limit 3
```

문서 검색은 ID와 영어 요약을 기준으로 순위를 매깁니다. 어휘 검색에는 언어와 관계없이 제목, 영역과 본문도 반영합니다.
특정 문서를 찾을 때는 [ID나 경로](../journeys/find-the-right-documents.md)로 시작합니다.
플레이북 검색에는 동기화된 이름과 설명만 반영합니다. 검색어는 라틴 문자로 쓴 영어로 입력하며 UTF-8 기준 512바이트까지 허용합니다.
검색만으로 플레이북을 실행하지는 않습니다.

플레이북 ID를 알면 `uv run devkit playbook get <bundle>/<id>`로 바로 조회합니다.
조회에 실패하면 ID와 선택한 번들을 확인합니다. 검색 결과에서 이름이 비슷한 플레이북은 절차가 다를 수 있습니다.

## 검색 순위 해석하기

결과에 실제로 사용한 모드가 표시됩니다. 두 명령의 기본값은 `--mode auto`입니다. 검색 의존성과 모델이 설치되어 있으면
`hybrid`를 쓰고, 없으면 `lexical`을 씁니다.

| 모드 | 순위 기준 |
| --- | --- |
| `lexical` | 대소문자와 라틴 문자 악센트를 정규화한 뒤 BM25로 단어를 대조합니다. 문장 부호와 밑줄은 단어를 나눕니다. |
| `dense` | 로컬 영어 모델이 검색어와 메타데이터의 코사인 유사도를 비교합니다. |
| `hybrid` | 두 결과의 순위를 Reciprocal Rank Fusion 방식으로 결합합니다. |

`dense`와 `hybrid`의 기본 유사도 하한은 `0.35`입니다. 프로젝트의 기존 의존성에 `search` extra를 추가합니다.
문서 검색이라면 `devkit-docs[search]`나 `devkit-development[search]`를 사용합니다.
모델이 필요한 모드를 직접 지정하면 의존성이 없을 때 실패합니다. 모델이 잘못되면 `auto`에서도 `SEARCH_MODEL_INVALID`가 발생합니다.
모델을 불러오지 않고 검색하려면 `--mode lexical`을 지정합니다.

## 프로젝트 용어로 찾기

문서 검색은 `docs/reference/background/glossary.yaml`의 동의어를 먼저 반영한 뒤 선택한 패키지의
`docs/packages/<name>/reference/background/glossary.yaml`을 네임스페이스 이름 순으로 읽습니다.
이렇게 등록한 현지어 용어로 영어 요약을 찾을 수 있습니다. 선택하지 않은 네임스페이스의 파일은 영향을 주지 않습니다.

## 출처

- [CAP-SRCH-document-search](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/search/CAP-SRCH-document-search.md) (영어 원문)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-search.md) (영어 원문)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-context-and-playbooks.md) (영어 원문)
