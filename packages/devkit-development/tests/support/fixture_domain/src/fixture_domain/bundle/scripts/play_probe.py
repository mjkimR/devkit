"""Stub domain check `play_probe`: print the DEVKIT_ADAPTIVE_* environment and the arguments, then succeed."""

import os
import sys

for key in sorted(name for name in os.environ if name.startswith("DEVKIT_ADAPTIVE_")):
    print(f"{key}={os.environ[key]}")
print(f"play_probe args={sys.argv[1:]}")
