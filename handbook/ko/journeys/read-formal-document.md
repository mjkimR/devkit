---
sources:
  CAP-VIEW-repository-viewer: null
  UC-read-formal-document: null
title: 정식 문서 읽기
translated_from: en/journeys/read-formal-document.md@086568df3dc563b6
---

# 정식 문서 읽기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

1. [뷰어](../areas/viewer.md)의 **Files**에서 설계 문서, 도메인 문서, 운영 문서 또는 불변 조건 문서(Invariant document)를 엽니다.
   제안이나 명세를 읽으려면 **Proposals** 또는 **Specs**에서 번들을 선택합니다. 목록이 비어 있으면 필터를 해제합니다.
2. 본문 위의 정식 ID, 상태와 출처를 확인합니다. 폐기한 문서는 과거 맥락을 파악할 때 참고합니다.
3. 이 문서를 인용한 문서나 이 문서가 인용한 문서를 따라갑니다. 작성 배경은 현재 참조와 구분해 표시합니다.
   누락되거나 모호한 ID는 링크 없이 보여 줍니다.
4. 독립 문서는 ID로 열고, 지원 파일은 상위 문서의 목록에서 선택합니다. **Back**으로 읽던 위치에 돌아갑니다.

참조 인덱스가 불완전해도 본문과 불러온 행을 읽을 수 있습니다. 다시 불러와 재시도합니다.
**Files**에서 폴더를 열지 못하면 오류를 표시하고 이전 폴더 목록을 지웁니다. 지원 파일을 열지 못하면 해당 항목 옆에 오류를 표시합니다.
파일이 없거나 형식을 지원하지 않으면 경로와 출처를 확인합니다. 원본 보기나 다운로드 기능이 제공되면 이용할 수 있습니다.
저장소를 바꾸면 진행 중인 읽기 작업을 취소합니다.

## 출처

- [UC-read-formal-document](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/viewer/UC-read-formal-document.md) (영어 원문)
- [CAP-VIEW-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md) (영어 원문)
