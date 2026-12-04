-- Cancellations by month and reason, kept separate from delay metrics.
-- BTS cancellation codes: A = airline, B = weather, C = air traffic system, D = security
SELECT month,
       COUNT(*) AS cancelled_flights,
       SUM(CASE WHEN cancellationcode = 'A' THEN 1 ELSE 0 END) AS airline,
       SUM(CASE WHEN cancellationcode = 'B' THEN 1 ELSE 0 END) AS weather,
       SUM(CASE WHEN cancellationcode = 'C' THEN 1 ELSE 0 END) AS air_traffic_system,
       SUM(CASE WHEN cancellationcode = 'D' THEN 1 ELSE 0 END) AS security
FROM flights_db.flights
WHERE status = 'cancelled'
GROUP BY month
ORDER BY CAST(month AS integer);
