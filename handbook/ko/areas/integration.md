---
sources:
  CAP-DLV-delivery-workflows: null
  CAP-DLV-project-policy: null
  CAP-INT-mcp-services: null
  CAP-WT-task-worktrees: null
title: 통합
translated_from: en/areas/integration.md@118d1b2e8fc4de86
---

# 통합

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

범위 지정 CLI 통합(Scoped CLI integration)은 지정한 브랜치를 반영하고 관련 Git 리소스를 정리합니다.
Host는 승인을 요청하기 전에 소스 브랜치의 실행 환경에서 워크플로(Workflow) 보류 여부와 변경 내용을 확인합니다.
베이스 체크아웃과 그 실행 환경은 삭제할 워크트리 바깥에 두십시오.

## 반영과 정리 범위 확인하기

베이스 체크아웃에서 `uv run devkit integration prepare dev-login --route local`을 실행하십시오.
결과에서 소스 SHA(Source SHA)와 대상 SHA, 경로, 정책, 병합 방식, 정리할 워크트리와 브랜치를 확인합니다.
이 단계에서는 대상과 워크트리를 그대로 둡니다.

`dev-integration=ask`이면 Host가 해당 범위와 검증 보고서를 보여 주고 사용자의 결정을 받습니다.
승인을 받은 뒤 준비 단계에서 나온 다이제스트를 사용하십시오.

```sh
uv run devkit integration integrate dev-login --route local --expected-digest <digest>
```

다이제스트는 범위가 달라졌는지 검사합니다. 승인은 대화에서 받으며, 로컬 통합에서는 공유 베이스의
`dev-integration=auto` 정책으로도 승인할 수 있습니다. 소스 쪽에서만 정책을 바꿔 자신의 병합을 승인할 수는 없습니다.

## 경로 선택하기

| 경로 | 요건과 동작 |
| --- | --- |
| `local` | 베이스 체크아웃 밖에서 결과를 만들고 베이스를 그 커밋으로 fast-forward합니다. 기본값 `no-ff`에서는 베이스가 이동했어도 변경이 충돌하지 않으면 병합할 수 있습니다. `ff-only`에서는 소스가 대상을 조상으로 포함해야 합니다. fetch, push, 원격 브랜치 삭제는 수행하지 않습니다. |
| `pull-request` | 명시적 승인과 인증된 `gh`가 필요하고 소스가 대상을 조상으로 포함해야 합니다. 브랜치를 게시하고 PR을 열거나 기존 PR을 사용합니다. 승인된 소스 SHA를 고정해 병합한 뒤 반영을 확인하고, 원격 브랜치를 lease로 보호해 삭제한 다음 로컬을 정리합니다. |

`[worktree] pull_request = "required"`이면 두 명령 모두 `--route pull-request`를 사용하십시오.
`INTEGRATION_CHECKS_PENDING`이 표시되면 PR은 열린 채로 남습니다. 필수 검사와 리뷰를 통과한 뒤 PR을 확인하고
범위를 다시 준비해 새 결정을 받으십시오. 병합 큐와 보호 정책 우회는 지원하지 않습니다.

## 결과 해석하기

`landed_sha`는 반영이 확인된 커밋을 가리킵니다. 반영 확인 전에는 `verification=not_started`로 표시됩니다.
반영 확인 후 `status=completed`여도 Host의 [반영 결과 검증](../journeys/drive-development-to-integration.md)이 남아 있어
`verification=pending`으로 표시됩니다. 종료 코드가 0이어도 정리 관련 안내를 확인하십시오.

| 결과 | 다음 행동 |
| --- | --- |
| `INTEGRATION_AUTHORITY_REQUIRED`, `INTEGRATION_REQUEST_STALE`, `INTEGRATION_TARGET_MOVED` | 현재 범위를 다시 준비하고 그 범위에 대한 권한을 새로 확인합니다. |
| `INTEGRATION_GENERATED_SEEDED` | 의존성과 자산을 동기화한 뒤 `uv run devkit generated regen <ids>`로 표시된 파일을 다시 생성하고 최종 검사 전에 커밋합니다. |
| `INTEGRATION_CLEANUP_INCOMPLETE` | `uv run devkit worktree status`와 대상 브랜치를 확인합니다. 이미 병합되어 등록 표시가 남은 워크트리에는 `uv run devkit worktree finish dev-login`을 실행합니다. 확장만 실패했다면 해당 확장의 복구 명령을 실행합니다. |

원격 작업 결과가 불확실하면 다시 쓰기 전에 PR과 원격 참조를 확인하십시오.
원격 정리가 확인될 때까지 로컬 복구 정보를 유지하십시오. 이미 병합한 내용을 다시 병합하지 않도록 남은 작업만 준비합니다.

## 출처

- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
