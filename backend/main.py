from pathlib import Path

import uvicorn
from alembic import command
from alembic.config import Config


def main() -> None:
    backend_dir = Path(__file__).resolve().parent
    alembic_config = Config(str(backend_dir / "alembic.ini"))
    alembic_config.set_main_option(
        "script_location",
        str(backend_dir / "migrations"),
    )
    command.upgrade(alembic_config, "head")
    uvicorn.run(
        "app.main:app",
        app_dir=str(backend_dir),
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    main()
