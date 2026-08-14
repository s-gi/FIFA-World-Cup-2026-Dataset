-- portfolio/sql_reporting/queries/top_scorer_per_confederation.sql
SELECT
    confederation,
    player_name,
    pre_tournament_goals,
    tournament_goals,
    total_all_time_goals
FROM (
    SELECT
        t.confederation,
        p.player_name,
        p.goals AS pre_tournament_goals,
        ps.goals AS tournament_goals,
        (p.goals + ps.goals) AS total_all_time_goals,
        ROW_NUMBER() OVER (
            PARTITION BY t.confederation
            ORDER BY ps.goals DESC
        ) AS goals_rank
    FROM squads_and_players AS p
    JOIN teams AS t ON t.team_id = p.team_id
    JOIN player_stats AS ps ON ps.player_id = p.player_id
) AS ranked
WHERE goals_rank = 1;