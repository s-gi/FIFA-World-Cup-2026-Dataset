import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# 1. Establish clean local database configuration constants
DB_PATH = "sqlite_fifa_world_cup_2026.db"
conn = sqlite3.connect(DB_PATH)

# =====================================================================
# DEFINING THE 3 APPLIED PORTFOLIO QUERIES
# =====================================================================

# Query 1: Regional Offensive Distribution Share (Nested Windows)
query_view_1 = """
SELECT t.confederation, 
       SUM(m.home_score + m.away_score) AS total_regional_match_goals,
       (1.0 * SUM(m.home_score + m.away_score)) / SUM(SUM(m.home_score + m.away_score)) OVER() AS perc_global_goals
FROM matches AS m
JOIN teams AS t ON m.home_team_id = t.team_id
GROUP BY t.confederation
ORDER BY total_regional_match_goals DESC;
"""

# Query 2: Top Isolated Goal Scorer per Confederation (Partition Sorting)
query_view_2 = """
SELECT confederation, player_name, total_goals 
FROM ( 
    SELECT t.confederation, p.player_name, SUM(p.goals) AS total_goals, 
           ROW_NUMBER() OVER(PARTITION BY t.confederation ORDER BY SUM(p.goals) DESC) AS goals_rank 
    FROM squads_and_players AS p 
    JOIN teams AS t ON p.team_id = t.team_id 
    GROUP BY t.confederation, p.player_name 
) AS subquery 
WHERE goals_rank = 1; 
"""

# Query 3: Performance Volatility and Momentum (Pure SQL Max-Abs Scaled Range)
query_view_3 = """
WITH unified_team_timeline AS (
    SELECT 
        m.date, ts.stage_name, t.team_name,
        m.home_score AS actual_goals, m.home_xg AS expected_goals
    FROM matches AS m
    JOIN teams AS t ON m.home_team_id = t.team_id
    JOIN tournament_stages AS ts ON m.stage_id = ts.stage_id
    
    UNION ALL
    
    SELECT 
        m.date, ts.stage_name, t.team_name,
        m.away_score AS actual_goals, m.away_xg AS expected_goals
    FROM matches AS m
    JOIN teams AS t ON m.away_team_id = t.team_id
    JOIN tournament_stages AS ts ON m.stage_id = ts.stage_id
),
calculated_momentum AS (
    SELECT 
        team_name, date, stage_name, actual_goals, expected_goals,
        (actual_goals - LAG(actual_goals, 1) OVER(PARTITION BY team_name ORDER BY date ASC)) AS actual_goal_momentum,
        ROUND(expected_goals - LAG(expected_goals, 1) OVER(PARTITION BY team_name ORDER BY date ASC), 2) AS expected_xg_momentum
    FROM unified_team_timeline
    WHERE team_name IN ('Spain', 'Argentina')
),
max_scaling_factor AS (
    SELECT *,
        MAX(ABS(actual_goal_momentum)) OVER() AS max_abs_factor
    FROM calculated_momentum
)
SELECT 
    team_name,
    date,
    stage_name,
    ROUND(1.0 * actual_goal_momentum / max_abs_factor, 2) AS actual_momentum_scaled,
    expected_xg_momentum
FROM max_scaling_factor
ORDER BY team_name ASC, date ASC;
"""

try:
    print("=" * 65)
    print("🚀 EXECUTING COMPLETE DATACAMP PORTFOLIO DATA PIPELINE")
    print("=" * 65)

    # -----------------------------------------------------------------
    # EXECUTE & PRINT VIEW 1
    # -----------------------------------------------------------------
    df_view_1 = pd.read_sql_query(query_view_1, conn)
    print("\n📊 [VIEW 1] Regional Offensive Distribution Share:")
    print("-" * 55)
    df_view_1_styled = df_view_1.copy()
    df_view_1_styled['perc_global_goals'] = df_view_1_styled['perc_global_goals'].map(lambda x: f"{x*100:.1f}%")
    print(df_view_1_styled.to_string(index=False))

    # -----------------------------------------------------------------
    # EXECUTE & PRINT VIEW 2
    # -----------------------------------------------------------------
    df_view_2 = pd.read_sql_query(query_view_2, conn)
    print("\n🏆 [VIEW 2] Top Isolated Goal Scorer per Confederation:")
    print("-" * 55)
    print(df_view_2.to_string(index=False))

    # -----------------------------------------------------------------
    # EXECUTE & PRINT VIEW 3
    # -----------------------------------------------------------------
    df_view_3 = pd.read_sql_query(query_view_3, conn)
    print("\n📈 [VIEW 3] Performance Volatility and Momentum:")
    print("-" * 75)
    print(df_view_3.to_string(index=False))

    # Close Connection safely before rendering plot asset
    conn.close()

    # -----------------------------------------------------------------
    # GENERATE VISUAL DASHBOARD ASSET (FROM VIEW 1 DATA)
    # -----------------------------------------------------------------
    df_view_1['percentage_clean'] = df_view_1['perc_global_goals'] * 100

    try:
        plt.style.use('seaborn-v0_8-darkgrid')
    except:
        plt.style.use('default')

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(df_view_1['confederation'], df_view_1['percentage_clean'], color='#1f77b4', edgecolor='none', height=0.6)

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
    plt.savefig("world_cup_goals_dashboard.png", dpi=300)
    print("\n" + "=" * 65)
    print("🎯 Executive dashboard chart generated and saved successfully!")
    print("=" * 65 + "\n")

except Exception as e:
    print(f"\n❌ Pipeline execution failed: {e}")
    if 'conn' in locals():
        conn.close()
