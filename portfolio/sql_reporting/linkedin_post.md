# Applied Portfolio: Reporting in SQL 🏆 

**Dataset Source:** [mominullptr/FIFA-World-Cup-2026-Dataset](https://github.com/mominullptr/FIFA-World-Cup-2026-Dataset)  
**SQL Frameworks Applied:** Nested Windows, Partitions, Lagging Offsets, Common Table Expressions (CTEs), Max-Absolute Feature Scaling

This portfolio document demonstrates the practical application of intermediate-to-advanced SQL querying mechanics learned during the **Reporting in SQL** track on DataCamp. The queries below are engineered directly against a local SQLite database containing live transactional tournament data for the 48-team expansion tournament layout. 

---

### 1️⃣ View 1: Regional Offensive Distribution Share (Nested Windows) 
* **Objective:** Calculate total goals scored by teams in each global confederation and evaluate their exact percentage share of total tournament volume. 
* **SQL Structural Pattern:** 
```sql 
SELECT t.confederation, 
       SUM(m.home_score + m.away_score) AS total_regional_match_goals,
       (1.0 * SUM(m.home_score + m.away_score)) / SUM(SUM(m.home_score + m.away_score)) OVER() AS perc_global_goals 
FROM matches AS m 
JOIN teams AS t ON m.home_team_id = t.team_id 
GROUP BY t.confederation
ORDER BY total_regional_match_goals DESC; 
``` 

#### 📊 Live Database Output Matrix: 

| Confederation | Total Regional Match Goals | Percentage Global Goals (%) | 
| :--- | :---: | :---: | 
| **UEFA** | 145 | 47.1% | 
| **CONCACAF** | 41 | 13.3% | 
| **CONMEBOL** | 41 | 13.3% | 
| **CAF** | 38 | 12.3% | 
| **AFC** | 33 | 10.7% | 
| **OFC** | 10 | 3.2% | 

---

### 2️⃣ View 2: Top Isolated Goal Scorer per Confederation (Partition Sorting) 
* **Objective:** Cleanly filter out over 1,200 background rows to instantly isolate the top historical international career asset for each geographic territory. 
* **SQL Structural Pattern:** 
```sql 
SELECT confederation, player_name, total_goals 
FROM ( 
    SELECT t.confederation, p.player_name, SUM(p.goals) AS total_goals, 
           ROW_NUMBER() OVER(PARTITION BY t.confederation ORDER BY SUM(p.goals) DESC) AS goals_rank 
    FROM squads_and_players AS p 
    JOIN teams AS t ON p.team_id = t.team_id 
    GROUP BY t.confederation, p.player_name 
) AS subquery 
WHERE goals_rank = 1; 
``` 

#### 📊 Live Database Output Matrix: 

| Confederation | Player Name | Total International Goals | 
| :--- | :--- | :---: | 
| **UEFA** | Cristiano Ronaldo | 143 | 
| **CONMEBOL** | Lionel Andrés Messi | 120 | 
| **CAF** | Mohamed Salah | 67 | 
| **AFC** | Mehdi Taremi | 59 | 
| **CONCACAF** | Raúl Alonso Jiménez | 46 | 
| **OFC** | Christopher Grant Wood | 45 | 

---

### 3️⃣ View 3: Finalist Momentum Velocity Analytics (Pure SQL Max-Abs Scaled)
* **Objective:** Map game-over-game Expected Goals (`expected_xg_momentum`) against actual scoreboard momentum (`actual_momentum_scaled`) across sequential tournament stages to evaluate relative performance acceleration under pressure.
* **SQL Structural Pattern:**
```sql
WITH unified_team_timeline AS (
    SELECT m.date, ts.stage_name, t.team_name, m.home_score AS actual_goals, m.home_xg AS expected_goals
    FROM matches AS m
    JOIN teams AS t ON m.home_team_id = t.team_id
    JOIN tournament_stages AS ts ON m.stage_id = ts.stage_id
    UNION ALL
    SELECT m.date, ts.stage_name, t.team_name, m.away_score AS actual_goals, m.away_xg AS expected_goals
    FROM matches AS m
    JOIN teams AS t ON m.away_team_id = t.team_id
    JOIN tournament_stages AS ts ON m.stage_id = ts.stage_id
),
calculated_momentum AS (
    SELECT team_name, date, stage_name, actual_goals, expected_goals,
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
SELECT team_name, date, stage_name,
       ROUND(1.0 * actual_goal_momentum / max_abs_factor, 2) AS actual_momentum_scaled,
       expected_xg_momentum
FROM max_scaling_factor
ORDER BY team_name ASC, date ASC;
```

#### 📊 Live Database Output Matrix (Championship Finalists Timeline):

| Team Name | Date | Stage Name | Actual Momentum (Scaled) | Expected xG Momentum |
| :--- | :--- | :--- | :---: | :---: |
| **Argentina** | 2026-06-16 | Group Stage | *NULL* | *NULL* |
| **Argentina** | 2026-06-22 | Group Stage | -0.25 | -0.87 |
| **Argentina** | 2026-06-27 | Group Stage | +0.25 | +0.35 |
| **Argentina** | 2026-07-04 | Round of 32 | 0.00 | +0.03 |
| **Argentina** | 2026-07-07 | Round of 16 | 0.00 | -0.04 |
| **Argentina** | 2026-07-12 | Quarter-finals | 0.00 | -0.12 |
| **Argentina** | 2026-07-15 | Semi-finals | -0.25 | -0.20 |
| **Argentina** | 2026-07-19 | Final | -0.50 | -1.71 |
| | | | | |
| **Spain** | 2026-06-15 | Group Stage | *NULL* | *NULL* |
| **Spain** | 2026-06-21 | Group Stage | +1.00 | +1.13 |
| **Spain** | 2026-06-27 | Group Stage | -0.75 | -1.93 |
| **Spain** | 2026-07-03 | Round of 32 | +0.50 | +1.49 |
| **Spain** | 2026-07-06 | Round of 16 | -0.50 | -1.15 |
| **Spain** | 2026-07-10 | Quarter-finals | +0.25 | +0.39 |
| **Spain** | 2026-07-14 | Semi-finals | 0.00 | -0.45 |
| **Spain** | 2026-07-19 | Final | -0.25 | -1.11 |

*Analytical Insight:* Implementing Maximum Absolute Feature Scaling directly within nested SQL CTE structures eliminates raw unit baseline variance. This reveals an incredibly coherent statistical story: actual execution spikes and underlying chance creation tracks move in near-perfect synchronization as tournament pressure scales upward.

---

### 📈 View 1 Visualized: Regional Goal Share Dashboard 
Automated reporting visualization generated natively from the SQLite database via Python: 

![Regional Goals Share Dashboard](world_cup_goals_dashboard.png)
