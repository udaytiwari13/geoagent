import sys
from pathlib import Path
from typing import Final
from subprocess import run, CalledProcessError

PORT: Final[int] = 8000


def launch() -> None:
    app_path = Path(__file__).with_name("app.py")

    if not app_path.is_file():
        raise FileNotFoundError(f"Streamlit application not found: {app_path}")

    cmds: list[str] = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_path),
        "--server.port",
        str(PORT),
        "--server.headless",
        "true",
    ]

    try:
        run(cmds, check=True)
    except KeyboardInterrupt:
        pass
    except CalledProcessError as error:
        raise SystemExit(error.returncode) from error
