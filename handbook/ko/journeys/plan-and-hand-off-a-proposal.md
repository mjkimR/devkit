---
sources:
  CAP-DLV-delivery-workflows: null
  CAP-DLV-proposal-acceptance: null
  CAP-DLV-proposal-authoring: null
  CAP-DLV-proposal-handoff: null
  CAP-DLV-proposal-planning: null
  CAP-DLV-spec-bundles: null
  UC-plan-and-hand-off-a-proposal: null
title: 제안 계획 후 넘기기
translated_from: en/journeys/plan-and-hand-off-a-proposal.md@2245083dadab296c
---

# 제안 계획 후 넘기기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

방향을 정해야 할 때는 제안 계획(Proposal Planning)을 진행합니다. 방향 수락, 개발 시작, 결과 통합은 각각 별도의 결정입니다.
기존 SDD 작업에서는 검증한 작업 재개용 JSON을 `context`에 담습니다.
`uv run devkit spec policy --task-context "$context"`로 정책을 확인하고 인계까지 같은 작업 ID를 유지합니다.
아래 예시에서는 이 값을 사용합니다.

## 초안부터 리뷰까지

1. Host가 `uv run devkit spec proposal new <slug> --task-context "$context"`를 실행하고 `docs/work/proposals/PROP-<slug>/`에 만든 초안을 기준 브랜치에 커밋합니다.
   대기 중인 초안을 골라도 됩니다.
   [중립 요청(Neutral request)](route-development-intent.md#나중에-할-작업-등록하기)을 인수할 때는 Host가 작업 종류를 지정합니다.
   예를 들어 `uv run devkit spec proposal new <slug> --from-queue --task-kind feature --task-context "$context"`를 실행합니다.
   이 명령은 커밋된 요청을 같은 위치에서 정식 초안으로 바꾸고 본문과 부속 파일을 유지합니다.
   Host는 계획을 시작하기 전에 이 초안을 게시합니다.
2. 에이전트는 대안을 구상하기 전에 활성 스티어링 문서(Steering document)를 모두 읽습니다.
   `plan-<slug>`에서 대안을 조사하고 예비 결정을 PADR로 기록합니다. 블루프린트에 대상 문서를 적고
   개발 단계에 반영할 기능 문서와 불변 조건 문서(Invariant document)의 규칙 초안을 작성합니다.
3. 남은 질문에 한 번에 답합니다. 에이전트는 제안을 갱신하고 PADR와 실행 기록(Run record)을 포함해 최종 커밋을 검토합니다.
   요약은 `uv run devkit spec proposal report <slug>`로 읽을 수 있습니다.

## 방향 수락하기

예를 들어 검토한 방향만 명시적으로 수락하면 Host는 기준 체크아웃에서 다음 명령을 실행합니다.

```sh
uv run devkit spec proposal accept-plan <slug> --by user --mode accept_only --task-context "$context"
```

이 명령은 `plan-accept`를 기록하고 수락 내용을 커밋한 뒤 계획 브랜치를 통합합니다.
`auto` 정책이 적용되면 Host가 수락 근거를 정책으로 표시합니다.
`verification=pending`은 Host가 통합된 환경을 동기화하고 저장해 둔 기준 리비전과 비교해 최종 검사를 진행해야 한다는 뜻입니다.
`--mode accept_and_handoff`와 `--effort`를 함께 사용해도 검사를 마칠 때까지 개발 시작을 보류합니다.

## 개발 시작하기

검사를 통과하고 `proposal-handoff` 권한을 확보하면 Host가 변경 사항이 없는 기준 체크아웃에서 별도 명령을 실행합니다.
예를 들어 투입 수준이 중간이면 `uv run devkit spec proposal handoff <slug> --effort medium --task-context "$context"`을 실행합니다.
이 명령은 `dev-<slug>` 워크트리를 만들고 인계 결과를 커밋합니다. 스펙이 제안을 대체하고 PADR는 수락한 ADR가 됩니다.
미해결 피드백과 수락 기록도 스펙으로 옮깁니다. 참조 정의나 코드 블록 예시에서 보고된 링크는 인계 명령이 수정하지 않으므로 직접 확인하십시오.
Host는 다시 작성된 링크를 확인한 뒤 [개발을 이어 갑니다](drive-development-to-integration.md).

선행 조건이 충족되지 않으면 안내된 조치를 따릅니다. `status=needs_recovery`이면 남아 있는 워크트리와 완료된 단계부터 확인합니다.
`SPEC_HANDOFF_COMMIT_REFUSED`라면 원인을 해결하고 `dev-<slug>`에서 스테이징된 변경을 커밋합니다.
이 상태에서 인계 명령을 다시 실행하면 미커밋 변경에 걸립니다.

## 초안을 고를 때의 다른 선택지

- **직접 수락(Direct acceptance)**. 이미 방향이 정해진 초안이 요건을 충족하면 기준 체크아웃에서 명시적으로 수락할 수 있습니다.
  Host가 `uv run devkit spec proposal accept <slug> --by user --direct --check --note "<reason>" --task-context "$context"`으로 자격을 확인하고
  피드백 점검 후 `--check`를 빼고 수락을 기록합니다. 개발 시작에는 별도 권한이 필요합니다.
- **세션 재분류(Session reclassification)**. PADR가 없는 대기 초안을 세션 작업으로 전환할 수 있습니다.
  Host가 미해결 피드백을 보존하고 기준 브랜치에서 초안 삭제를 커밋한 뒤 새 슬러그로 시작합니다.
- **작업 분할**. `needs_decompose` 표시가 있는 초안은 백로그로 돌려보내 분할합니다.
  하나의 마이그레이션이라면 추정 규모가 `XL`이어도 계획을 진행할 수 있습니다.

## 출처

- [UC-plan-and-hand-off-a-proposal](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md) (영어 원문)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md) (영어 원문)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md) (영어 원문)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-acceptance.md) (영어 원문)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md) (영어 원문)
