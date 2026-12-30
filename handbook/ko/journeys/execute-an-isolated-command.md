---
sources:
  CAP-HARN-isolated-execution: null
  UC-execute-an-isolated-command: null
title: 격리된 명령 실행하기
translated_from: en/journeys/execute-an-isolated-command.md@8d720e71187544bb
---

# 격리된 명령 실행하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

macOS나 Linux에서 다른 작업을 이어 가면서 로컬 커밋을 검사하려면 `devkit exec`를 사용합니다. 검사할 변경 사항을 먼저 커밋합니다. 체크아웃은 분리되지만 환경 설정 과정과 명령은 공유 서비스에 접근할 수 있습니다. 실행 전에 일회용 데이터와 격리된 포트를 준비합니다.

## 시작하고 상태 확인하기

```sh
uv run devkit exec start --ref HEAD -- just lint-check
uv run devkit exec list
uv run devkit exec status <run-id> --format json
uv run devkit exec wait <run-id> --clean
```

`just lint-check`를 프로젝트 명령으로 바꿉니다. 마지막 두 명령에는 `start`가 반환한 ID를 넣습니다. 시작에 성공하면 실행은 대기 상태입니다. 환경 설정이 성공해야 명령이 실행되며 설치 기록(Receipt)이 있는 프로젝트는 잠금 동기화도 통과해야 합니다. 전체 출력은 상태 조회나 대기 결과의 `log`가 가리키는 파일에서 읽습니다.

## 결과 해석하기

- 시간 초과나 대기 중단은 관찰만 멈춥니다. 결과를 받으려면 `uv run devkit exec wait <run-id>`를 다시 실행합니다. 실행을 멈추려면 `uv run devkit exec cancel <run-id>`를 사용합니다. 취소해도 체크아웃은 남습니다.
- 통과 결과는 기록된 커밋과 검사 범위에만 적용합니다. `unknown`은 통과 근거로 쓸 수 없습니다.
- 부모보다 자식 프로세스가 더 오래 실행될 수 있습니다. 감독 프로세스는 그룹 종료를 확인할 때까지 추적합니다. 이후 같은 PID를 받은 프로세스는 관리 대상에 속하는지 별도로 확인합니다.
- 체크아웃 안의 산출물이 필요하면 `--clean`을 생략합니다. 산출물을 수집한 뒤 `uv run devkit exec clean <run-id>`로 정리를 요청합니다. 최종 결과가 있고 프로세스 종료와 체크아웃 소유권이 확인되며 작업 내용이 깨끗해야 정리됩니다. 정리가 거부되면 체크아웃과 원래 결과가 보존됩니다. 정리에 성공해도 로그와 검증 근거는 공용 Git 디렉터리에 남습니다.

## 출처

- [UC-execute-an-isolated-command](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/harness/UC-execute-an-isolated-command.md) (영어 원문)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-isolated-execution.md) (영어 원문)
