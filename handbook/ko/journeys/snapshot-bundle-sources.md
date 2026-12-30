---
sources:
  CAP-DIST-content-packages: null
  CAP-DIST-in-repo-bundles: null
  CAP-DIST-sync-and-transactions: null
  CAP-DIST-workspace-ownership: null
  UC-snapshot-bundle-sources: null
title: 번들 소스를 로컬로 도입하고 갱신하기
translated_from: en/journeys/snapshot-bundle-sources.md@bb00afa952763131
---

# 번들 소스를 로컬로 도입하고 갱신하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

번들 소스 스냅샷(Bundle source snapshot)을 만들면 빌드와 실행에 필요한 의존성을 준비한 새 복제본에서 원본 제공처에 접속하지 않고도 비공개 콘텐츠를 사용할 수 있습니다. 접근 권한이 있는 콘텐츠 전용 패키지의 로컬 체크아웃을 준비합니다. `devkit-catalog`처럼 런타임 의존성이 있는 패키지는 대상에서 제외됩니다.

## 제공 패키지 도입하기

`SOURCE`를 체크아웃 경로로 바꿉니다. 소비자 저장소 안의 사용하지 않는 디렉터리와 원본과 다른 패키지 이름을 선택합니다.

```sh
uv run devkit bundle snapshot SOURCE --to tools/local-content --package local-content
```

복사된 번들 전체와 라이선스 파일, `snapshot.json`을 확인합니다. 명령이 안내하는 후속 작업은 직접 수행합니다.

1. 원본 패키지가 속한 의존성 그룹에서 원본을 편집 가능한 로컬 패키지로 교체합니다. 직접 의존성이 없다면 원본에 대한 간접 의존성을 확인하고 해소합니다.
2. `uv run devkit sync`를 실행합니다. 복사한 소스를 재현할 수 있도록 프로젝트별 수정 사항은 프로젝트 오버라이드(Project override)에 둡니다.
3. 로컬 소스, 출처 정보와 설치 변경 사항을 함께 커밋합니다.

## 업스트림 변경 검토하기

```sh
uv run devkit bundle refresh tools/local-content --source SOURCE
uv run devkit bundle refresh tools/local-content --source SOURCE --expect CURRENT --candidate REVIEWED
```

첫 명령은 파일을 쓰지 않고 변경 사항을 미리 보여 줍니다. 검토한 뒤 두 번째 명령의 `CURRENT`와 `REVIEWED`에 각각 `current_digest`와 `candidate_digest` 값을 넣습니다. `BUNDLE_SNAPSHOT_CONFLICT`가 발생하면 로컬 수정 사항을 보존하고 미리보기를 다시 검토합니다. 패키지 메타데이터가 바뀌었다면 재설치하고 사라진 번들은 명시적으로 선택 해제한 뒤 다시 동기화합니다.

## 출처

- [UC-snapshot-bundle-sources](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/distribution/UC-snapshot-bundle-sources.md) (영어 원문)
- [CAP-DIST-in-repo-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-in-repo-bundles.md) (영어 원문)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md) (영어 원문)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
