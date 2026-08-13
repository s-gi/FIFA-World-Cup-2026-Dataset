import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))  # -> sql_reporting/, for `import config`
# once conftest.py exists at sql_reporting/, this manual insert can be removed too

import pandas as pd
import matplotlib.pyplot as plt
from config import DB_PATH, SQL_REPORTING_DIR, load_query
import sqlite3

conn = sqlite3.connect(DB_PATH)

OUTPUT_PATH = SQL_REPORTING_DIR / "world_cup_goals_dashboard.png"

try:
    print("=" * 65)
    print("🚀 EXECUTING COMPLETE DATACAMP PORTFOLIO DATA PIPELINE")
    print("=" * 65)

    # -----------------------------------------------------------------
    # VIEW 1: Regional Offensive Distribution Share
    # -----------------------------------------------------------------
    df_view_1 = pd.read_sql_query(load_query("regional_goal_share"), conn)
    print("\n📊 [VIEW 1] Regional Offensive Distribution Share:")
    print("-" * 55)
    df_view_1_styled = df_view_1.copy()
    df_view_1_styled['perc_global_goals'] = df_view_1_styled['perc_global_goals'].map(lambda x: f"{x*100:.1f}%")
    print(df_view_1_styled.to_string(index=False))

    # -----------------------------------------------------------------
    # VIEW 2: Top Scorer per Confederation (event-log-based, most current)
    # -----------------------------------------------------------------
    # Using the match_events-derived query, not player_stats, because we
    # confirmed player_stats lags the live event log by 1-2 goals for
    # ~10 players (see tests/test_queries.py::test_player_stats_matches_match_events_reconciliation)
    df_view_2 = pd.read_sql_query(load_query("top_scorer_per_confederation_events"), conn)
    print("\n🏆 [VIEW 2] Top Isolated Goal Scorer per Confederation:")
    print("-" * 55)
    print(df_view_2.to_string(index=False))

    # -----------------------------------------------------------------
    # VIEW 3: Performance Volatility and Momentum
    # -----------------------------------------------------------------
    df_view_3 = pd.read_sql_query(load_query("momentum_vs_xg"), conn)
    print("\n📈 [VIEW 3] Performance Volatility and Momentum:")
    print("-" * 75)
    print(df_view_3.to_string(index=False))

    conn.close()

    # -----------------------------------------------------------------
    # DASHBOARD ASSET (FROM VIEW 1)
    # -----------------------------------------------------------------
    df_view_1['percentage_clean'] = df_view_1['perc_global_goals'] * 100

    try:
        plt.style.use('seaborn-v0_8-darkgrid')
    except Exception:
        plt.style.use('default')

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(df_view_1['confederation'], df_view_1['percentage_clean'],
                    color='#1f77b4', edgecolor='none', height=0.6)

    ax.invert_yaxis()
    ax.set_title("FIFA World Cup 2026: Regional Share of Global Match Goals", fontsize=14, pad=20, weight='bold')
    ax.set_xlabel("Percentage of Total Tournament Goals (%)", fontsize=11, labelpad=10)
    ax.set_xlim(0, 50)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.8, bar.get_y() + bar.get_height()/2, f'{width:.1f}%',
                va='center', ha='left', fontsize=10, weight='bold', color='#333333')

    plt.tight_layout()
    plt.savefig(OUTPUT_PATH, dpi=300)
    print("\n" + "=" * 65)
    print(f"🎯 Dashboard chart saved to {OUTPUT_PATH}")
    print("=" * 65 + "\n")

except Exception as e:
    print(f"\n❌ Pipeline execution failed: {e}")
    if 'conn' in locals():
        conn.close()