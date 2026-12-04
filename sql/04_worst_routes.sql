-- Objective 1: worst routes by on-time arrival rate (completed flights only, routes with 1,000+ flights)
SELECT route,
       COUNT(*) AS flights,
       ROUND(100.0 * AVG(CASE WHEN arrdel15 = 0 THEN 1.0 ELSE 0 END), 1) AS on_time_pct,
       ROUND(AVG(arrdelay), 1) AS avg_arr_delay_min
FROM flights_db.flights
WHERE status = 'completed'
GROUP BY route
HAVING COUNT(*) >= 1000
ORDER BY on_time_pct
LIMIT 15;
