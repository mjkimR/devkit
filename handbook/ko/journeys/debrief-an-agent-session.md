---
sources:
  CAP-DLV-pilot-debrief: null
  UC-debrief-an-agent-session: null
title: 에이전트 세션 회고하기
translated_from: en/journeys/debrief-an-agent-session.md@904a8fbac7fa4d5a
---

# 에이전트 세션 회고하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

에이전트가 같은 질문을 반복하거나 도구 오류를 말없이 우회하면 `/pilot-debrief`로 이번 세션에서 원인을 찾습니다.
`uv run devkit add pilot-debrief`로 카탈로그 번들을 선택합니다. 미리 관찰 기록을 시작하지 않아도 회고할 수 있습니다.

## 작업 중에 기록하기

긴 세션에서는 `/pilot-debrief start`로 관찰을 시작하고 집중할 주제를 세 개까지 지정합니다.
특정 순간을 표시하려면 메시지 맨 앞에 `!pd`를 붙입니다. 에이전트가 짧은 관찰 기록을 어디에 남기는지 알려 줍니다.
Git이 경로를 무시하고 추적하지 않을 때만 `.devkit/transient/pilot-debrief/<run>/observations.md`를 사용합니다.
그 외에는 대화에만 기록합니다.

## 후속 조치 선택하기

`/pilot-debrief`를 실행하면 관찰이 끝납니다. 에이전트는 현재 볼 수 있는 대화, 남아 있는 관찰 기록,
작업 트리의 변경 내역과 검증 결과를 대조합니다. 지침 준수 여부, 우회와 장애물, 사용자가 바로잡은 내용,
불필요한 반복을 살펴봅니다. 대화 압축으로 확인할 수 없는 부분은 보고서에 밝힙니다. 호스트의 대화 기록 파일은 열지 않습니다.

같은 원인으로 묶인 사례를 검토합니다. 기록할 피드백을 고르거나, 이유를 남기고 항목을 제외하거나,
제안된 수정을 별도로 요청합니다. SDD 프로젝트에서 `spec-feedback`을 사용할 수 있으면 이 스킬로 선택한 피드백을
기록합니다. 그 외에는 저장할 곳을 지정하지 않으면 보고서에만 남깁니다. 관찰 기록 파일은 사용자가 지울 때까지 남습니다.

## 출처

- [UC-debrief-an-agent-session](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-debrief-an-agent-session.md) (영어 원문)
- [CAP-DLV-pilot-debrief](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-pilot-debrief.md) (영어 원문)
