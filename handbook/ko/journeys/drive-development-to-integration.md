---
sources:
  CAP-DLV-delivery-workflows: null
  CAP-DLV-project-policy: null
  CAP-DLV-workflow-envelopes: null
  CAP-INT-mcp-services: null
  UC-drive-development-to-integration: null
title: 개발에서 통합까지 진행하기
translated_from: en/journeys/drive-development-to-integration.md@5578557bd03a34eb
---

# 개발에서 통합까지 진행하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

반영된 커밋에서 프로젝트 검사를 통과해야 변경이 완료됩니다.
브랜치 검사 결과와 Git 작업 결과, 최종 검증 결과를 구분해 기록하면 남은 작업을 알 수 있습니다.

## 1. 소스 워크플로 따르기

활동 브랜치에서 스펙 디렉터리를 지정해 `uv run devkit workflow next --unit <dir>`을 실행합니다.
워크플로(Workflow)를 진행할 작업 강도와 이유를 밝히고, 구현 전에 스펙과 계획, 작업 범위를 작성합니다.
결함을 수정할 때는 기존 동작을 확인하고 실패를 재현한 뒤 수정 결과를 검증합니다.

수정 코드를 작성하기 전에 실행 결과를 근거로 결함의 원인을 확인하고, 확실하지 않은 부분은 보고합니다.
애초에 생기면 안 되는 상태가 원인이라면 방어 코드를 덧붙이지 않고 그 상태를 만드는 곳을 고칩니다.
그 위치가 작업 범위 밖이면 허용된 인접 파일만으로 충분하고 앞서 확인한 범위와 계약이 그대로일 때 범위 확장을 기록합니다.
범위가 바뀌면 `characterize` 단계(Stage)로 돌아가고, 그 외에는 Host에게 문제로 보고합니다.
근거로 반증된 가설 때문에 바꾼 내용은 모두 되돌립니다.
같은 결함이 다른 곳에도 있는지 찾아 작업 범위 안의 항목은 고치고 나머지는 보고합니다.

작업 목록에 작업 묶음(Task wave)이 있으면 쓰기 범위가 겹치지 않도록 배정하고,
결과를 합친 상태에서 검사한 뒤 후속 작업을 시작합니다.
마지막 묶음 전까지는 허용 요건을 충족한 테스트 실패만 다음 묶음으로 넘길 수 있습니다.
마지막 묶음에는 현재 상태를 검증한 `green` 인계 기록이 필요합니다.
예상 밖의 변경은 보존하고 차이를 해소할 때까지 후속 작업을 보류합니다.

## 2. 리뷰와 보고

`medium`에서는 독립 리뷰어가 변경 전체를 확인합니다. 지적 사항을 수정하고 검증한 뒤 Living Spec을 갱신하고
`reconcile.md`의 항목을 해결합니다. 영향받는 모든 계약이 변경과 일치하고 구성 요소 간 영향이나 해석상의 쟁점이 남지 않은 경우에만
근거를 기록한 자체 검사로 첫 조정 리뷰를 대신할 수 있습니다.
`high`에서는 정해진 횟수 안에서 독립 리뷰를 반복합니다. `low`에서는 대체로 자체 리뷰로 충분하지만
호스트의 통제를 에뮬레이션한 환경에서 동시에 편집했다면 독립 코드 리뷰가 필요합니다.

작업 강도와 관계없이 리뷰어는 한도를 높이거나 테스트를 건너뛰는 등 검사를 느슨하게 만든 변경의 이유를 검증하고
리뷰 결과에 해당 변경을 명시합니다. 이유를 검증할 수 없으면 지적 사항으로 보고합니다.

리뷰를 관점별로 나눴다면 모든 리뷰어가 같은 리비전 범위를 검토해야 한 차례의 리뷰가 끝납니다.
`needs_input`이 나오면 리뷰를 보류합니다. 범위가 바뀌면 모든 리뷰어가 작업을 종료한 뒤 새 범위에서 전체 리뷰를 다시 시작합니다.

피드백 수집이 켜져 있으면 수행하고 변경 보고서를 작성합니다. Host는 브랜치의 실행 환경에서 커밋된 소스의 테스트,
린트, 타입, 규칙과 워크플로 보류 상태를 확인합니다. 통합 전에 [미해결 질문과 문제](handle-delivery-problems-and-exceptions.md)를 처리하십시오.
세션 작업은 유닛(Unit) 기록 대신 대화나 PR 본문에 보고합니다.

## 3. 승인과 반영

첫 병합 전에 대상 SHA를 저장합니다. [통합](../areas/integration.md) 절차에 따라 준비된 범위를 검토하고 선택한 경로의 승인을 받습니다.
`landed_sha`와 남은 정리 작업을 확인합니다. PR이 검사를 기다리고 있다면 아직 변경이 반영되지 않은 상태입니다.

## 4. 반영된 HEAD 검증하기

1. 반영된 의존성을 동기화합니다. 새 프로세스에서 자산을 동기화하고 `uv run devkit generated check`를 실행합니다.
   오래된 추적 파일은 다시 생성하고 커밋합니다.
2. 그 결과로 나온 HEAD에서 프로젝트 필수 검사를 실행합니다. 저장한 병합 전 SHA를 기준으로 영향받는 테스트를 선택합니다.
   전체 테스트로 전환하는 조건과 필수 프런트엔드 검사를 유지합니다.
3. 검사한 HEAD와 명령, 결과를 보고합니다. HEAD가 바뀌었다면 추가된 변경을 확인하고 검사를 갱신합니다.

오케스트레이션 모드에서 작업자는 배정된 검사를 동기적으로 실행합니다.
Host는 선택한 병합과 수정을 마친 뒤 전체 결과를 한 번에 검사할 수 있습니다.
필수 E2E 테스트를 독립적으로 실행할 수 있으면 다른 작업을 진행하면서 [격리 실행](execute-an-isolated-command.md)할 수 있습니다.
각 검사 그룹은 현재 HEAD에서 통과하거나 전체 대상 구간에서 선택된 테스트가 없음을 명시적으로 확인해야 합니다.
그때까지 반영된 유닛은 모두 검증 대기 상태입니다. 이전 통과 결과는 당시 검사한 커밋에만 적용됩니다.

## 출처

- [UC-drive-development-to-integration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-drive-development-to-integration.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md) (영어 원문)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md) (영어 원문)
