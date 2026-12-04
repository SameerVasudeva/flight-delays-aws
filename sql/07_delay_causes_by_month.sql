-- Objective 2: how delay causes change through the year (flights that arrived 15+ minutes late)
SELECT month,
       COUNT(*) AS late_flights,
       ROUND(AVG(carrierdelay), 1)      AS avg_airline_min,
       ROUND(AVG(weatherdelay), 1)      AS avg_weather_min,
       ROUND(AVG(nasdelay), 1)          AS avg_air_traffic_min,
       ROUND(AVG(lateaircraftdelay), 1) AS avg_late_aircraft_min
FROM flights_db.flights
WHERE status = 'completed' AND arrdel15 = 1
GROUP BY month
ORDER BY CAST(month AS integer);
