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