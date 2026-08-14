# portfolio/sql_reporting/config.py
from pathlib import Path

# This file always lives directly inside portfolio/sql_reporting/ — the one
# fixed point every other script (regardless of its own depth) can rely on.
SQL_REPORTING_DIR = Path(__file__).resolve().parent
REPO_ROOT = SQL_REPORTING_DIR.parent.parent
DB_PATH = REPO_ROOT / "sqlite_fifa_world_cup_2026.db"
QUERIES_DIR = SQL_REPORTING_DIR / "queries"


def load_query(name: str) -> str:
    """Read a .sql file from queries/ by name, no extension."""
    path = QUERIES_DIR / f"{name}.sql"
    if not path.exists():
        raise FileNotFoundError(f"No query file at {path}")
    return path.read_text()