SELECT t.confederation, 
       SUM(m.home_score + m.away_score) AS total_regional_match_goals,
       (1.0 * SUM(m.home_score + m.away_score)) / SUM(SUM(m.home_score + m.away_score)) OVER() AS perc_global_goals
FROM matches AS m
JOIN teams AS t ON m.home_team_id = t.team_id
GROUP BY t.confederation
ORDER BY total_regional_match_goals DESC;