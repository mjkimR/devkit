"""Read a Unit's task file and validate its declared execution mode."""

from pathlib import Path
from typing import Literal

from devkit_core.base.usecase import BaseUseCase

from devkit_spec.base.errors import WaveUnitUnreadableError
from devkit_spec.features.worker.services.wave_graph import wave_declarations
from devkit_spec.features.worker.services.wave_paths import check_wave_paths


class CheckWaveUseCase(BaseUseCase):
    def execute(self, root: Path, unit: Path) -> Literal["valid", "sequential"]:
        root = root.resolve()
        try:
            relative = (root / unit).resolve().relative_to(root)
        except (OSError, RuntimeError, ValueError) as exc:
            raise WaveUnitUnreadableError(f"Unit must resolve within the workspace: {unit}") from exc
        source = relative / "tasks.md"
        try:
            path = root / source
            if not path.is_file():
                raise WaveUnitUnreadableError(f"Missing or unreadable Unit task file: {source}")
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise WaveUnitUnreadableError(f"Cannot read UTF-8 task file: {source}") from exc
        declarations = wave_declarations(text)
        if declarations is None:
            return "sequential"
        check_wave_paths(root, relative, declarations)
        return "valid"
