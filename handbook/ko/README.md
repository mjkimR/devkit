---
sources:
  ARCH-01-introduction-and-goals: null
  ARCH-03-context: null
  ARCH-05-1-containers: null
  CAP-DIST-content-packages: null
  CAP-DIST-sync-and-transactions: null
  CAP-DLV-adaptive-development: null
  CAP-DLV-delivery-workflows: null
  CAP-DLV-release-handbook: null
  CAP-DLV-sdd-baseline-adoption: null
title: devkit 핸드북
translated_from: en/README.md@c2abf8f95cab10d8
---

# devkit 핸드북

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

devkit을 쓰면 Codex, Claude Code, Antigravity 같은 코딩 에이전트가 같은 지침과 검사 기준에 따라 작업합니다.
사용자는 저장소에 필요한 도구와 승인이 필요한 작업을 정합니다. 에이전트는 작업 공간에서 `devkit` CLI를 실행하고
결과를 바탕으로 다음 행동을 정합니다.

## 시작하기

- **저장소를 설정할 때**는 [기존 저장소에 devkit 도입하기](journeys/adopt-in-an-existing-repository.md)부터 읽으세요.
  패키지와 번들(bundle) 선택 기준은 [배포 가이드](areas/distribution.md)에 있습니다.
- **프로젝트에 합류했다면** `uv run devkit config show`로 기본 개발 방식(development approach)과 그 설정의 출처를 확인하세요.
  [개념](concepts.md)에서 에이전트가 보고할 때 쓰는 용어를 살펴볼 수 있습니다.
- **릴리스를 검토할 때**는 [변경 사항](changes.md), [결정](decisions.md), [용어집](glossary.md)을 참고하세요.
  각 페이지의 출처 링크에서 근거가 되는 명세를 확인할 수 있습니다.

## 프로젝트의 동작 방식

`devkit-dist`는 CLI를 제공하며 단독으로도 에이전트 자산을 배포할 수 있습니다.
선택한 휠을 설치한 뒤 `uv run devkit sync`를 실행하면 프로젝트의 번들이 배포됩니다.
`devkit-agt`의 하네스는 검사, 워크플로(workflow), Git 훅과 워크트리를 제공합니다.
`devkit-docs`가 있으면 에이전트가 `docs/` 아래의 Living Spec을 조회할 수 있습니다.

선택해서 설치하는 `devkit-development` 휠은 두 가지 개발 방식을 함께 제공합니다.
설치한 뒤 `uv run devkit add development`를 실행하면 두 방식이 모두 들어 있는 번들이 배포됩니다.
새 작업의 기본 개발 방식은 `.devkit/config.toml`의 공유 설정 `[development]`에서 정합니다.
휠을 설치하거나 번들을 선택해도 기본값은 유지됩니다.
[한 작업에만](concepts.md#작업에-적용되는-개발-방식) 다른 방식을 적용하려면 요청을 `/spec`이나 `/adaptive-dev`로 시작하세요.

- **스펙 주도 개발**(spec-driven development, 기본값 `sdd`)에서는 에이전트가 요청에 맞는 워크플로를 따릅니다.
  [개발 요청에 맞는 워크플로 선택하기](journeys/route-development-intent.md)부터 읽으세요.
- **적응형 개발**(adaptive development, `adaptive-dev`)에서는 에이전트가 제품 목표를 하나씩 달성하고
  작업을 이어 가는 데 필요한 정보를 남깁니다.
  [아이디어 발전시키기](journeys/advance-an-idea.md)부터 읽으세요. 이 방식을 계속 쓰거나 제품을 검증한 뒤
  [SDD를 도입](journeys/adopt-sdd-from-adaptive-development.md)할 수 있습니다.

## 여정

### 시작과 설정

- [기존 저장소에 devkit 도입하기](journeys/adopt-in-an-existing-repository.md)
- [번들 소스를 저장소에 복사하고 갱신하기](journeys/snapshot-bundle-sources.md)
- [필요한 문서 찾기](journeys/find-the-right-documents.md)

### 아이디어 탐색

- [아이디어를 발굴하고 구체화하기](journeys/discover-and-refine-an-idea.md)
- [아이디어를 조사하고 로드맵 만들기](journeys/research-an-idea-and-shape-a-roadmap.md)
- [설계 문제 탐색하기](journeys/explore-a-design-problem.md)
- [인터페이스와 사용자 흐름 개선하기](journeys/improve-an-interface-and-user-flow.md)
- [명령 진입점 정하기](journeys/design-command-entrypoints.md)

### 적응형 개발

- [아이디어를 발전시키고 이어서 작업할 수 있게 기록하기](journeys/advance-an-idea.md)
- [도메인 번들로 적응형 개발 확장하기](journeys/extend-adaptive-development.md)
- [적응형 개발에서 SDD 도입하기](journeys/adopt-sdd-from-adaptive-development.md)

### 스펙 주도 개발

- [개발 요청에 맞는 워크플로 선택하기](journeys/route-development-intent.md)
- [제안 계획을 세우고 개발로 넘기기](journeys/plan-and-hand-off-a-proposal.md)
- [개발부터 통합까지 진행하기](journeys/drive-development-to-integration.md)
- [문제와 예외 처리하기](journeys/handle-delivery-problems-and-exceptions.md)

### 브랜치와 병렬 작업

- [안전하게 병렬 작업하기](journeys/run-parallel-work-safely.md)
- [격리된 환경에서 명령 실행하기](journeys/execute-an-isolated-command.md)
- [오래된 활동 브랜치 정리하기](journeys/resolve-stale-activity-branches.md)

### 검토와 유지보수

- [기능 영역의 상태 확인하기](journeys/read-area-status.md)
- [정식 문서와 보조 자료 읽기](journeys/read-formal-document.md)
- [Living Spec의 일관성 유지하기](journeys/keep-the-living-spec-consistent.md)
- [유지보수 점검하기](journeys/run-a-maintenance-sweep.md)
- [에이전트 세션 회고하기](journeys/debrief-an-agent-session.md)

## 영역

| 영역 | 다루는 내용 |
| --- | --- |
| [advisory](areas/advisory.md) | 코드와 조치가 있는 오류, 경고, 알림 |
| [cli](areas/cli.md) | Click 도구의 출력 규약 |
| [collaboration](areas/collaboration.md) | 작업 범위가 겹치는 지점 확인 |
| [compact](areas/compact.md) | 명령 결과 요약과 전체 로그 |
| [delivery](areas/delivery.md) | 개발 방식, 워크플로, 제안과 검토 |
| [distribution](areas/distribution.md) | 번들 선택, 동기화와 자산 소유권 |
| [documents](areas/documents.md) | 문서 식별, 검색과 규칙별 근거 |
| [gate](areas/gate.md) | Git 훅과 커밋 정책 |
| [generated](areas/generated.md) | 자동 생성 파일 추적 |
| [governance](areas/governance.md) | 저장소 규칙 실행과 작성 |
| [harness](areas/harness.md) | 에이전트 지침, 명령 설계와 격리 실행 |
| [host](areas/host.md) | 에이전트 수명 주기 이벤트와 네이티브 훅 |
| [integration](areas/integration.md) | 병합 준비, 승인과 검증 |
| [search](areas/search.md) | 어휘 검색, 밀집 벡터 검색과 하이브리드 검색 |
| [traceability](areas/traceability.md) | 문서에서 관련 코드로 이동 |
| [viewer](areas/viewer.md) | 로컬 읽기 전용 뷰어로 저장소 탐색 |
| [worktree](areas/worktree.md) | 활동 브랜치와 격리된 체크아웃 |

## 출처

- [ARCH-01-introduction-and-goals](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-01-introduction-and-goals.md) (영어 원문)
- [ARCH-03-context](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-03-context.md) (영어 원문)
- [ARCH-05-1-containers](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-05-1-containers.md) (영어 원문)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-release-handbook.md) (영어 원문)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md) (영어 원문)
