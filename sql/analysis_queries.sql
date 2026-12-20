-- Average monthly fee by state, only responses without open issues
SELECT s.state,
       COUNT(*)                       AS visits,
       ROUND(AVG(f.monthly_fee), 0)   AS avg_monthly_fee
FROM fact_visit f
JOIN dim_school s USING (school_key)
WHERE f.open_issues = 0 AND f.monthly_fee IS NOT NULL
GROUP BY s.state
ORDER BY avg_monthly_fee DESC;

-- Share of responses with at least one open issue, by visitor (who needs feedback?)
SELECT v.visitor_id,
       COUNT(*)                                              AS responses,
       ROUND(100.0 * SUM(f.open_issues > 0) / COUNT(*), 1)   AS pct_with_issues
FROM fact_visit f
JOIN dim_visitor v USING (visitor_key)
GROUP BY v.visitor_id
ORDER BY pct_with_issues DESC
LIMIT 5;

-- Tour rate and average rating by teaching system
SELECT t.teaching_system,
       COUNT(*)                               AS visits,
       ROUND(100.0 * AVG(f.had_tour), 1)      AS pct_with_tour,
       ROUND(AVG(f.tour_rating), 2)           AS avg_tour_rating
FROM fact_visit f
JOIN dim_teaching_system t USING (system_key)
GROUP BY t.teaching_system
ORDER BY visits DESC;
