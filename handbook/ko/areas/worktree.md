---
sources:
  CAP-DLV-project-policy: null
  CAP-INT-mcp-services: null
  CAP-WT-task-worktrees: null
title: 워크트리
translated_from: en/areas/worktree.md@f9fb49f8c99925bf
---

# 워크트리

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

작업 워크트리(Task worktree)는 한 활동에 전용 체크아웃을 제공합니다.
계획에는 `plan-<slug>`, 개발에는 `dev-<slug>` 브랜치를 사용합니다.
예를 들어 베이스가 `/src/app`이면 다음 명령은 베이스의 HEAD를 기준으로 `/src/app-wt-dev-login`을 만듭니다.
커밋하지 않은 변경은 베이스에 남습니다.

```sh
uv run devkit worktree start dev-login
```

## 베이스 체크아웃에서 시작하기

기존 SDD 작업의 경우 검증한 작업 재개용 JSON을 `context`에 담아 `uv run devkit spec policy --task-context "$context"`를 실행하십시오.
작업의 개발 방식(Development approach)은 `[TASK_APPROACH]`에서, 프로젝트 기본값은 `[DEVELOPMENT_APPROACH]`에서 확인합니다. 직접 실행 모드에서 `worktree=required`이면
각 스펙과 제안 활동에 별도 워크트리를 사용합니다. 세션은 현재 체크아웃을 쓸 수 있습니다.
오케스트레이션 모드의 작업자는 별도 워크트리에서 실행합니다.

베이스에 `.devkit/config.local.toml`이 있으면 새 워크트리로 복사한 다음 `[worktree] setup`에 설정된 명령을 실행합니다.
설치 기록(Receipt)이 있으면 이어서 `devkit sync --locked`가 관리 파일(Managed files)을 복원합니다.
복사에 실패하면 `WORKTREE_LOCAL_CONFIG_COPY_FAILED`가 표시되고 체크아웃은 유지됩니다.
안내에 따라 파일을 복사한 뒤 해당 워크트리에서 설정과 동기화를 실행하십시오. 이후 각 파일의 변경은 서로 전파되지 않습니다.

`start`가 출력한 경로에서 작업하십시오. 기본 시작 명령은 기존 브랜치를 거부합니다.
기존 작업을 이어 가려면 [오래된 활동 브랜치 정리하기](../journeys/resolve-stale-activity-branches.md)를 참고하십시오.
정책이 허용할 때 `--no-worktree`를 쓰면 현재 체크아웃의 변경을 유지한 채 브랜치를 전환합니다.
같은 디렉터리를 사용하는 사람과 미리 조율하고 통합 전에 원래 브랜치로 돌아오십시오.

## 현황 확인과 정리

어느 체크아웃에서든 `uv run devkit worktree status`를 실행할 수 있습니다.
로컬 워크트리의 브랜치와 병합 여부, 미커밋 변경 여부, 체크아웃되지 않은 미병합 로컬 브랜치를 보여 줍니다.
Git 상태는 그대로 유지됩니다.

일반적으로 [통합](integration.md) 과정에서 반영과 정리를 함께 처리합니다.
이미 베이스에 병합된 연결 워크트리가 깨끗하고 정리만 남았다면 베이스에서 `uv run devkit worktree finish dev-login`을 실행하십시오.
기본적으로 워크트리와 병합된 로컬 브랜치를 삭제합니다. 브랜치를 유지하려면 `[worktree] delete_branch = false`를 설정하십시오.
스쿼시나 리베이스로 병합하면 원래 브랜치 끝 커밋이 베이스 이력에 없어 `WORKTREE_UNMERGED`가 표시될 수 있습니다.
결과를 확인하고 사용자가 폐기를 결정할 때까지 보존하십시오.

[격리된 명령](../journeys/execute-an-isolated-command.md)은 커밋이 고정된 분리 체크아웃을 사용합니다.
종료할 활동 브랜치가 없으므로 실행 ID로 정리하십시오.

## 출처

- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md) (영어 원문)
