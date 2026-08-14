-- portfolio/sql_reporting/queries/top_scorer_per_confederation_events.sql
WITH live_tournament_goals AS (
    -- Count actual goal events logged during the 2026 matches
    SELECT
        player_id,
        COUNT(*) AS tournament_goals
    FROM match_events
    WHERE event_type = 'Goal'
    GROUP BY player_id
),
blended_player_metrics AS (
    -- Combine pre-tournament baselines with live transactional totals
    SELECT 
        t.confederation,
        p.player_name,
        p.goals AS pre_tournament_goals,
        COALESCE(g.tournament_goals, 0) AS tournament_goals,
        (p.goals + COALESCE(g.tournament_goals, 0)) AS total_all_time_goals,
        ROW_NUMBER() OVER(
            PARTITION BY t.confederation 
            ORDER BY (p.goals + COALESCE(g.tournament_goals, 0)) DESC
        ) AS goals_rank
    FROM squads_and_players AS p
    JOIN teams AS t ON p.team_id = t.team_id
    LEFT JOIN live_tournament_goals AS g ON p.player_id = g.player_id
)
SELECT 
    confederation,
    player_name,
    pre_tournament_goals,
    tournament_goals,
    total_all_time_goals
FROM blended_player_metrics
WHERE goals_rank = 1;