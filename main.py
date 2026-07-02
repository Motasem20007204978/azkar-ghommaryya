"""
Buildozer entry point.

Buildozer expects main.py at the project root. The actual application lives
in app/main.py (which sets up sys.path so `core`, `data`, `domain`, and
`presentation` import as top-level packages) — this just runs it in place.
"""
import os
import runpy

_APP_MAIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "main.py")

if __name__ == "__main__":
    runpy.run_path(_APP_MAIN, run_name="__main__")
