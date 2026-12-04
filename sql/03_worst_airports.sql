-- Objective 1: worst departure airports (completed flights only, airports with 5,000+ flights)
SELECT origin,
       COUNT(*) AS flights,
       ROUND(100.0 * AVG(CASE WHEN depdel15 = 0 THEN 1.0 ELSE 0 END), 1) AS on_time_departure_pct,
       ROUND(100.0 * AVG(CASE WHEN arrdel15 = 0 THEN 1.0 ELSE 0 END), 1) AS on_time_arrival_pct,
       ROUND(AVG(depdelay), 1) AS avg_dep_delay_min
FROM flights_db.flights
WHERE status = 'completed'
GROUP BY origin
HAVING COUNT(*) >= 5000
ORDER BY on_time_departure_pct
LIMIT 15;
