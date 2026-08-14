from dataclasses import dataclass
from pathlib import Path
import sqlite3
import pandas as pd

QUERY_DIR = Path(__file__).parent / "queries"

@dataclass(frozen=True)
class TournamentReport:
    connection: sqlite3.Connection

    def _run(self, query_name: str) -> pd.DataFrame:
        sql = (QUERY_DIR / f"{query_name}.sql").read_text()
        return pd.read_sql_query(sql, self.connection)

    def regional_goal_share(self) -> pd.DataFrame:
        return self._run("regional_goal_share")

    def top_scorer_per_confederation(self) -> pd.DataFrame:
        return self._run("top_scorer_per_confederation")

    def momentum_vs_xg(self, teams: list[str]) -> pd.DataFrame:
        # parameterize instead of hardcoding Spain/Argentina in the .sql file
        df = self._run("momentum_vs_xg")
        return df[df["team_name"].isin(teams)]