---
sources:
  CAP-GOV-evaluation-lifecycle: null
  CAP-WT-task-worktrees: null
  UC-resolve-stale-activity-branches: null
title: 오래된 활동 브랜치 정리하기
translated_from: en/journeys/resolve-stale-activity-branches.md@829a1bf7188d7477
---

# 오래된 활동 브랜치 정리하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

작업이 멈춘 활동 브랜치는 사용자가 처리 방법을 결정할 때까지 유지됩니다.
베이스 체크아웃에서 다른 곳에서 만든 브랜치를 먼저 가져온 뒤 `uv run devkit worktree status --stale`을 실행하십시오.
전체 작업 공간에서 실행하는 `uv run devkit rules check --phase hygiene`에도 같은 보고서가 포함됩니다.

## 근거 확인하기

`gh`에 로그인하면 로컬과 이미 가져온 원격 추적 `plan-*`, `dev-*` 브랜치를 검사합니다.
마지막 커밋 시각과 풀 리퀘스트의 마지막 갱신 시각 중 더 늦은 쪽을 기준으로 삼습니다.
`[worktree] stale_after`(기본값 `14d`)보다 오래 멈춘 브랜치를 오래된 순서로 표시합니다.

- `WORKTREE_STALE_SKIPPED`는 검사를 실행하지 못했다는 뜻입니다. `gh auth status`를 확인한 뒤 다시 시도하십시오.
- PR 상태가 `unknown`이면 조회에 실패해 커밋 시각만 사용한 것입니다. 결정 전에 PR을 확인하십시오.

## 브랜치별로 결정하기

- **재개.** 보고서가 안내한 명령을 사용하십시오. `unit=-`이면 브랜치 끝 커밋에서 제안 또는 스펙 디렉터리를 찾습니다.
  예를 들어 `uv run devkit worktree start plan-login --existing-branch origin/plan-login --unit docs/work/proposals/PROP-login`은
  가져온 브랜치에 워크트리를 연결합니다. `WORKTREE_BRANCH_OUT_OF_SYNC`가 표시되면 양쪽 이력을 확인하고 동기화한 뒤 다시 시도하십시오.
- **유지.** 브랜치를 그대로 둡니다. 다음 검사에도 경고가 표시될 수 있습니다.
- **폐기.** 삭제할 브랜치와 원격 복사본을 확인합니다. 개발 중인 제안이 베이스에 수락된 상태로 남았다면 먼저 대체 또는 포기 결정을 베이스에 기록합니다.
  이 브랜치에만 남은 결정 중 앞으로도 적용할 내용은 베이스의 의도 기록(Intent record)에 먼저 보존합니다.
  보존할 수 없다면 브랜치를 유지합니다. 보존한 뒤 열린 PR을 닫고 허가받은 원격 복사본은 별도로 삭제합니다. 로컬 브랜치가 남아 있으면 베이스에서
  `uv run devkit worktree finish plan-login --discard`를 실행합니다. 병합하지 않은 작업도 삭제됩니다.

`WORKTREE_DIRTY`가 표시되면 먼저 변경을 보존할 방법을 결정하십시오.
`WORKTREE_LOCKED`가 표시되면 잠금 해제 허가를 받으십시오.
`WORKTREE_BASE_ON_BRANCH`가 표시되면 기록된 베이스 브랜치로 돌아가십시오.
로컬 폐기에 성공하면 `merged=no discarded=yes`가 표시됩니다.

## 출처

- [UC-resolve-stale-activity-branches](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-resolve-stale-activity-branches.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
- [CAP-GOV-evaluation-lifecycle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-evaluation-lifecycle.md) (영어 원문)
