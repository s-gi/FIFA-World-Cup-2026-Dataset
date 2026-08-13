-- portfolio/sql_reporting/queries/regional_rank_check.sql
SELECT 
    team_name,
    confederation,
    RANK() OVER (PARTITION BY confederation ORDER BY team_name ASC) AS regional_rank
FROM teams;