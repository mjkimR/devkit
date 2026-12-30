---
sources:
  ARCH-05-3-command-plugins: null
  ARCH-08-1-agent-output: null
  CAP-ADV-agent-advisory-protocol: null
  CAP-CLI-agent-cli-toolkit: null
title: 에이전트 우선 CLI 도구 키트
translated_from: en/areas/cli.md@53e354c0e51cf90d
---

# 에이전트 우선 CLI 도구 키트

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

Click 도구에 `devkit-cli`를 적용하면 에이전트가 일정한 형식으로 결과를 읽을 수 있습니다. 오류 코드와 복구 지침은 [어드바이저리](advisory.md)에서 설명합니다.

## 명령 감싸기

Click 데코레이터 아래에 `@boundary`를 둡니다. 이 예제는 호출자가 지정한 경로의 개수를 반환합니다.

```python
import click
from devkit_cli import Boundary, FORMAT_OPTION, echo_json, is_json

boundary = Boundary("mytool")


@click.command()
@click.argument("paths", nargs=-1)
@FORMAT_OPTION
@boundary
def count(paths: tuple[str, ...], output_format: str) -> None:
    if is_json(output_format):
        echo_json({"count": len(paths)})
    else:
        click.echo(f"[COUNT: paths={len(paths)}]")
```

텍스트 모드에서는 결과를 stdout으로, 에이전트 어드바이저리(Agent advisory)를 stderr로 보냅니다. `--format json`을 지정하면 어드바이저리까지 포함한 객체 하나를 stdout으로 보냅니다. JSON만 출력하는 명령에는 `@boundary(json_only=True)`를 쓰고 `@FORMAT_OPTION`을 생략합니다.

## 명령 경계 테스트하기

`devkit_cli.testing.invoke`로 종료 코드를 확인합니다. 구조화된 결과는 `Outcome.json()`으로, 어드바이저리 코드는 `Outcome.codes()`로 확인합니다.

- 종료 코드 `0`은 성공입니다. `1`은 검사에 문제가 있거나 `--strict`가 경고를 실패로 처리했다는 뜻입니다. `2`는 명령을 실행할 수 없었다는 뜻입니다.
- 플래그가 환경 변수보다 우선합니다. `MYTOOL_QUIET`, `MYTOOL_VERBOSE`, `MYTOOL_STRICT`는 값이 `1`일 때만 켜집니다. `-q`와 `-v`를 함께 지정하면 `ARGUMENT_INVALID`가 발생합니다.
- 인자 조합이 잘못되면 `devkit.advisory.ArgumentError`를 발생시킵니다. 명령 내부의 버그는 `UNEXPECTED_ERROR`로 보고합니다. stdout을 읽던 쪽이 연결을 닫으면 메시지 없이 `2`로 종료합니다.

## 플러그인 추가와 구조 검사

패키지에서 `devkit.commands`에 Click 명령을 등록할 수 있습니다. 실행 파일은 자신과 같은 환경에 설치된 플러그인을 찾습니다. 내장 명령 이름이 우선합니다. 같은 플러그인 이름에 서로 다른 대상이 등록되면 해당 명령에 `COMMAND_PLUGIN_INVALID`가 발생합니다. 최상위 도움말도 플러그인 명령을 불러오므로 무거운 모듈은 사용 시점에 가져오십시오.

직접 만드는 도구에는 `uv run devkit add cli-tool`로 `devkit-catalog`의 번들을 선택합니다. 기본 프리셋(Preset)은 기능별 구조, 계층 간 의존성, 명령 경계, 라이브러리 출력, 무거운 모듈 임포트를 검사합니다. 지침만 필요하면 `cli-tool:guide`를 선택하십시오.

## 출처

- [ARCH-05-3-command-plugins](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-05-3-command-plugins.md) (영어 원문)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md) (영어 원문)
- [CAP-ADV-agent-advisory-protocol](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md) (영어 원문)
- [CAP-CLI-agent-cli-toolkit](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/cli/CAP-CLI-agent-cli-toolkit.md) (영어 원문)
