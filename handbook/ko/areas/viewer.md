---
sources:
  CAP-VIEW-repository-viewer: null
title: 뷰어
translated_from: en/areas/viewer.md@70b20d61f7b41a62
---

# 뷰어

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

devkit 프로젝트에서 로컬 뷰어를 실행합니다. `[VIEWER: ...]` 줄의 URL을 열고, 서버를 종료할 때는 Ctrl-C를 누릅니다.

```sh
uv run devkit viewer serve
uv run devkit viewer serve --repo ../api --repo ../web --port 0
uv run devkit viewer serve --scan repos/
```

`--repo`에는 Git 워크트리 루트를 하나씩 지정합니다. `--scan`은 바로 아래 디렉터리 중 `.devkit/config.toml`이 있는
Git 루트를 추가합니다. 디렉터리 이름으로 저장소를 구분하므로 서로 다른 이름을 선택합니다.
서버의 기본 주소는 `127.0.0.1`이며 기본 포트는 `8765`입니다. 빈 포트를 쓰려면 `--port 0`을 지정합니다.

## 읽고 있는 저장소 확인하기

먼저 저장소 선택기와 브랜치 이름을 확인합니다. 뷰어는 해당 워크트리에 저장한 파일을 읽습니다.
커밋하지 않은 파일과 Git이 추적하지 않는 파일도 포함합니다. 다른 워크트리에서 작성 중인 제안을 보려면 그 워크트리를 등록합니다.
뷰어는 읽기 전용입니다. 심볼릭 링크와 `.git`은 건너뛰며 브랜치를 전환하거나 원격 변경을 가져오지 않습니다.

## 탭 선택하기

- **Dashboard**는 마일스톤, 제안, 열린 피드백을 각각 불러옵니다. 제안 카드를 선택하면 해당 제안이 열립니다.
- **Read**는 `handbook/manifest.json`이 있으면 릴리스 핸드북을 엽니다. 핸드북 태그와 현재 체크아웃의 버전을 비교합니다.
  언어를 바꿔도 읽던 페이지를 유지합니다.
- **Proposals**와 **Specs**에서는 번들, 필터와 작업 진행 상황을 확인합니다.
- **Roadmap**은 전역과 패키지 디렉터리의 마일스톤을 진행 중, 계획됨 순으로 보여 줍니다.
  이력을 켜면 완료하거나 중단한 마일스톤도 보입니다. 두 상태 모두 숨겨져 있어도 선행 조건을 충족합니다.
  알 수 없는 선행 조건은 미충족 상태로 남습니다.
- **Areas**에서는 `devkit-viewer[docs]`가 설치되어 있으면 [영역별 상태](../journeys/read-area-status.md)를 확인합니다.
- **Files**에서는 [정식 문서를 읽거나](../journeys/read-formal-document.md) 워크트리를 탐색합니다.

## 화면 새로 고치기

Dashboard는 열 때마다 표시 대상 카드를 모두 읽습니다. 일부 파일을 읽지 못해도 해당 경로는 집계에 포함하고 나머지 카드를 보여 줍니다.
**Refresh**를 누르면 해당 출처의 캐시를 비우고 다시 읽습니다. 같은 출처와 브랜치에서는 문서 인덱스와 로드맵을
30초 동안 재사용할 수 있습니다. 뷰어는 파일 변경을 자동으로 감지하지 않습니다.

## 출처

- [CAP-VIEW-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md) (영어 원문)
