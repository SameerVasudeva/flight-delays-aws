-- On-time, cancellation, and diversion rates by airline.
-- On-time rate uses completed flights only.
-- Cancellation and diversion rates use all flights.
SELECT reporting_airline,
       COUNT(*) AS total_flights,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_pct,
       ROUND(100.0 * SUM(CASE WHEN status = 'diverted'  THEN 1 ELSE 0 END) / COUNT(*), 2) AS divert_pct,
       ROUND(100.0 * SUM(CASE WHEN status = 'completed' AND arrdel15 = 0 THEN 1 ELSE 0 END)
             / SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 1) AS on_time_pct
FROM flights_db.flights
GROUP BY reporting_airline
ORDER BY on_time_pct;
