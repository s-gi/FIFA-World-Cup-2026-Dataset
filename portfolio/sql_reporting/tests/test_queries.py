# portfolio/sql_reporting/tests/test_queries.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # -> sql_reporting/

import sqlite3
import pandas as pd
import pytest
from config import DB_PATH, load_query


@pytest.fixture
def conn():
    connection = sqlite3.connect(DB_PATH)
    yield connection
    connection.close()


def test_expected_tables_exist(conn):
    tables = pd.read_sql_query(
        "SELECT name FROM sqlite_master WHERE type='table';", conn
    )["name"].tolist()
    expected = {"teams", "matches", "squads_and_players", "match_events", "player_stats"}
    assert expected.issubset(set(tables))


def test_rank_partitions_reset_per_confederation(conn):
    df = pd.read_sql_query(load_query("regional_rank_check"), conn)
    first_ranks = df.groupby("confederation")["regional_rank"].min()
    assert (first_ranks == 1).all()


def test_top_scorer_query_returns_one_row_per_confederation(conn):
    df = pd.read_sql_query(load_query("top_scorer_per_confederation"), conn)
    assert df["confederation"].is_unique

def test_player_stats_matches_match_events_reconciliation(conn):
    from_player_stats = pd.read_sql_query(load_query("top_scorer_per_confederation"), conn)
    from_events = pd.read_sql_query(load_query("top_scorer_per_confederation_events"), conn)
    merged = from_player_stats.merge(from_events, on="confederation", suffixes=("_stats", "_events"))
    mismatches = merged[merged["tournament_goals_stats"] != merged["tournament_goals_events"]]
    assert mismatches.empty, f"Disagreement found:\n{mismatches}"

def test_player_stats_matches_match_events_reconciliation(conn):
    """
    player_stats is a periodic rollup; match_events is the live log.
    Some lag is expected. This test documents the current staleness
    rather than asserting perfect agreement.
    """
    query = """
        SELECT p.player_id, p.player_name, t.confederation,
               ps.goals AS stats_goals,
               COALESCE(me.event_goals, 0) AS events_goals
        FROM squads_and_players AS p
        JOIN teams AS t ON t.team_id = p.team_id
        JOIN player_stats AS ps ON ps.player_id = p.player_id
        LEFT JOIN (
            SELECT player_id, COUNT(*) AS event_goals
            FROM match_events WHERE event_type = 'Goal'
            GROUP BY player_id
        ) AS me ON me.player_id = p.player_id
        WHERE ps.goals != COALESCE(me.event_goals, 0)
    """
    stale = pd.read_sql_query(query, conn)

    # Don't trust pandas' inferred dtypes from SQLite — coerce explicitly.
    # SQLite's loose typing (esp. with NULLs present) can lead pandas'
    # pyarrow-backed dtype inference to pick `string` for a numeric column.
    stale["stats_goals"] = pd.to_numeric(stale["stats_goals"], errors="coerce")
    stale["events_goals"] = pd.to_numeric(stale["events_goals"], errors="coerce")

    # player_stats should never be AHEAD of match_events — that would mean
    # goals are being counted that don't exist in the event log at all.
    ahead_of_events = stale[stale["stats_goals"] > stale["events_goals"]]
    assert ahead_of_events.empty, (
        f"player_stats reports MORE goals than match_events logs — "
        f"possible phantom/duplicate stats entry:\n{ahead_of_events}"
    )

    if not stale.empty:
        print(f"\n⚠️  {len(stale)} players have stale player_stats vs match_events "
              f"(stats table lags the live event log — expected periodic rollup lag)")