---
sources:
  CAP-DOCS-document-lookup: null
  CAP-VIEW-repository-viewer: null
  UC-read-area-status: null
title: 영역별 상태 읽기
translated_from: en/journeys/read-area-status.md@7e7b1b984276176e
---

# 영역별 상태 읽기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

`devkit-viewer[docs]`를 설치한 [뷰어](../areas/viewer.md)에서 저장소를 선택합니다.
릴리스 배포본을 사용한다면 `viewer-docs`를 선택합니다.

1. **Areas**를 열고 영역을 선택합니다. 요약은 이 워크트리의 모든 네임스페이스를 포함합니다.
2. 안내 사항부터 읽습니다. 기능마다 전체 규칙 수를 계획된 규칙(Planned rule) 수와 부분 구현 규칙 수에 비춰 봅니다.
   다른 문서, 추적 건수가 표시된 관련 결정, 운영 가이드를 차례로 확인합니다.
3. 문서 ID를 선택하면 **Files**에서 열립니다. **Back to area**를 누르면 같은 영역을 다시 불러옵니다.

집계에는 뷰어에 설치된 `devkit-docs` 버전을 사용합니다. 저장소에서 다른 버전을 지정했다면 집계가 달라질 수 있습니다.
이 화면에서는 테스트를 수집하지 않으며 진행 중인 작업과 차단 요인도 표시하지 않습니다.
테스트 연결은 [규칙과 테스트 근거](../areas/documents.md)에서 확인합니다.

목록이 비어 있다면 인덱스에 등록된 영역이 없습니다. 선택한 영역이 사라지면 **Refresh**를 누르고 다시 선택합니다.
상태를 불러올 수 없으면 탭에 표시된 원인을 확인합니다. 다른 탭은 계속 사용할 수 있습니다.

## 출처

- [UC-read-area-status](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/viewer/UC-read-area-status.md) (영어 원문)
- [CAP-VIEW-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md) (영어 원문)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md) (영어 원문)
