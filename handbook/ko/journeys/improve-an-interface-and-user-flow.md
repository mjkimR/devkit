---
sources:
  CAP-DLV-uiux-improvement: null
  UC-improve-an-interface-and-user-flow: null
title: 인터페이스와 사용 흐름 개선하기
translated_from: en/journeys/improve-an-interface-and-user-flow.md@0315dee95fb82efe
---

# 인터페이스와 사용 흐름 개선하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

인터페이스, 대표 작업과 제약을 제시하고 `/app-uiux-improve <goal>`을 명시적으로 호출합니다. 디자인만 요청하면 디자인을 전달하는 것으로 작업이 끝납니다.

리뷰만 요청했다면 호스트와 명령이 감사 결과 저장을 포함한 모든 쓰기를 차단할 때만 선택한 Impeccable 감사(audit)를 실행합니다. 그 외에는 조정자가 인터페이스를 직접 검토하고 수행하지 못한 검사를 알립니다.

구현 전, 안내된 워크플로 외 절차와 소비자 워크플로 중 하나를 선택합니다. 소비자 워크플로의 필수 단계와 리뷰는 유지되며 양쪽 경로 모두 제품 제약, 호스트 권한과 관련 검사를 따릅니다. 경로 선택만으로 별도 Git 권한이 생기지는 않습니다.

1. 편집 전 실제 대상과 실행 가능한 로컬 브랜치를 확인합니다. 구조나 흐름이 바뀌면 프로젝트의 용어집, 객체 목록과 UX 문서(UX document)에서 관련 객체, 관계와 동작을 파악합니다. 문서가 없으면 대화에서 정리합니다. 시각 감지기의 부정 결과만으로 UI가 없다고 판단하지 않습니다.
2. 유용한 디자인 관점을 선택하고 방향을 종합합니다. 지정한 초점(focus)은 작업 순서를 정할 뿐이며 명시적 제약이나 연기만 비목표가 됩니다.
3. 승인된 목표를 구현하고 같은 대표 작업·데이터와 재실행 가능한 캡처 방식으로 브랜치를 검증합니다. 모의(mock) 검증과 누락된 실제 환경 검증을 구분합니다. 색상 변경은 주요 쌍과 상태의 유효 색상 대비율을 계산해 보고합니다.
4. 수락한 변경, 검사, 한계, 오래된 문서의 해당 구절과 별도 후속 작업, 권한이 필요한 남은 Git 작업을 보고합니다.

## 선택적 Impeccable 세션

Impeccable 사용 여부를 정하지 않았다면 에이전트는 처음 질문할 때 설치 여부를 확인한 결과를 알리고 사용 의사를 묻습니다. 답을 받기 전에는 선택하지 않습니다.

사용자가 Impeccable 세션을 선택하면 세션에 제한된 설명을 전달하고 조정자는 제품 편집을 멈춥니다. 질의응답이 없는 개선은 네이티브 스킬 로드가 되는 새 하위 에이전트에서 실행할 수 있습니다. 대화 중계는 실제 네이티브 로드와 동일한 하위 에이전트 내 연속 실행이 확인되어야 하며, `shape`와 `critique`는 중첩 역할도 필요합니다. 첫 단계는 쓰기 없이 대상을 읽고 전체 질문 묶음을 준비합니다. 저장소 출처가 있는 추천 답변까지 모든 답변은 사용자가 확인한 뒤 동일한 하위 에이전트가 편집을 수행합니다. 필요한 기능이 없거나 연속 실행이 끊기거나 필수 자율성 확인(autonomy probe)을 사용할 수 없는 경우, 관련 작업을 멈추고 사용자가 직접 운영하는 세션이나 승인된 인라인 경로로 이어가며 자율성 확인을 실행했다고 주장하지 않습니다.

명시된 변경 목록 중 승인된 목표 안의 변경만 수락하며, 그 외 변경은 임의로 되돌리거나 삭제하지 않고 보고합니다. 로컬 전용 컨텍스트는 절대 경로로 읽으며 복사·커밋·제거 권한을 임의로 추정하지 않습니다. `PRODUCT.md`와 `DESIGN.md` 편집은 해당 파일과 작업에 대한 명시적 권한이 필요합니다. 지원되는 상위 도구(Impeccable) 기능에 감사 결과 저장 작업이 없으면 보고서로 지적을 반환하고 저장이 불가능함을 알립니다.

## 컨텍스트 링크

이전 경로의 파일 때문에 설정 중 `LINK_SOURCE_INVALID`가 표시되면 기존 작업을 덮어쓰지 않도록 해당 파일을 `docs/reference/materials/impeccable`로 옮깁니다.

요청된 설정에서 `sh <installed-skill>/scripts/link-impeccable-context.sh`로 루트 컨텍스트를 현재 워크트리의 `docs/reference/materials/impeccable`에 연결합니다. 로컬 Git 제외 항목 `/PRODUCT.md`, `/DESIGN.md`, `/.impeccable`을 추가하기 전에 해당 줄을 보여 줍니다. `--check`는 쓰기 없이 차이를 확인합니다. 추적 중인 루트, 기존 항목과 교체된 항목을 보존하며 내용이 다르면 사용자 지시에 따라 병합합니다.

## 출처

- [UC-improve-an-interface-and-user-flow](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-improve-an-interface-and-user-flow.md) (영어 원문)
- [CAP-DLV-uiux-improvement](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-uiux-improvement.md) (영어 원문)
