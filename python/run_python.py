import runpy
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("用法: python run_python.py <script.py> [args...]")

    script_path = Path(sys.argv[1]).resolve()
    if not script_path.exists():
        raise SystemExit(f"脚本不存在: {script_path}")

    sys.argv = [str(script_path), *sys.argv[2:]]
    runpy.run_path(str(script_path), run_name="__main__")


if __name__ == "__main__":
    main()
