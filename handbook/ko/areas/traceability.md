---
sources:
  CAP-DOCS-contract-evidence: null
  CAP-DOCS-document-lookup: null
  CAP-DOCS-document-model: null
  CAP-TRACE-code-entrypoints: null
title: 추적성
translated_from: en/areas/traceability.md@c5ab2d0cde7ba37b
---

# 추적성

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

기능 문서, 유스케이스 또는 설계 번들의 `design.md`에서 먼저 읽을 코드를 `entrypoints`로 지정합니다.
도메인 문서와 운영 문서에는 이 필드를 쓰지 않습니다.

```yaml
entrypoints:
  - src/example/engine.py
  - src/example/cli/
```

패키지 네임스페이스에서도 워크스페이스 루트를 기준으로 상대 경로를 씁니다. `/`로 구분한 경로 요소 전체를 대조합니다.
선언과 조회 모두 글로브, 절대 경로와 `..`를 제외합니다.

## 바뀐 경로와 연결된 문서 찾기

```sh
uv run devkit docs list --file src/example/engine.py --all-namespaces
```

프런트매터에서 입력한 경로와 일치하는 항목, 그 경로의 상위 디렉터리와 조회한 디렉터리 아래의 항목을 찾습니다.
이미 삭제한 경로도 조회할 수 있습니다. 개별 규칙 본문의 `Entrypoints:`에는 파일만 지정합니다.
이 목록은 `uv run devkit docs show 'CAP-DOCS-document-model#logical-path'`로 확인합니다.

## 스테이지에 올린 인용 변경 확인하기

문서를 옮기거나 규칙 이름을 바꾼 뒤 변경 사항을 스테이지에 올리고 `uv run devkit docs graph changes --staged`를 실행합니다.
이 명령은 HEAD와 Git 인덱스를 비교합니다. 결과 첫 부분에서 대상 문서나 규칙을 더 이상 찾을 수 없는 인용을 확인합니다.
위치만 바뀐 인용은 마지막에 나옵니다. 비교가 성공해도 끊어진 참조가 있을 수 있습니다.

## 끊어진 경로 고치기

`RULE-code-entrypoints`는 선언 형식과 대상이 워크스페이스 안에 존재하는지 검사합니다.
스냅샷 실행(Snapshot run)에서는 수정하지 않은 현행 문서가 가리키는 경로의 삭제도 감지합니다.
계획 단계의 문서에는 앞으로 만들 경로를 적을 수 있습니다. 폐기한 문서의 진입점은 여전히 유효해야 합니다.
과거 위치를 기록하려면 본문에 당시 소스 커밋과 함께 적습니다.

누락된 코드를 복원하거나, 이동한 경로로 선언을 고치거나, 더 이상 쓰지 않는 항목을 제거합니다.
명세 번들에서 경로 후보를 찾으려면 먼저 미리 봅니다.

```sh
uv run devkit spec entrypoints derive --spec specs/2026-12/20261208-test-sweep
```

미리보기는 작업 범위와 조정 기록에 명시한 문서를 짝짓고 관리 대상 산출물을 제외합니다.
문구만 수정한 문서에도 후보가 생길 수 있습니다. 문서가 다루는 동작이나 원리를 설명하는 경로를 고릅니다.
검토한 쌍은 문서별로 `--target`, `--code`와 `--apply`를 지정해 반영합니다.
갱신에 실패하면 다시 시도하기 전에 이미 기록된 파일을 확인합니다.

## 출처

- [CAP-TRACE-code-entrypoints](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md) (영어 원문)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md) (영어 원문)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md) (영어 원문)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md) (영어 원문)
