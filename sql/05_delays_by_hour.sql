-- Objective 3: how delays build up over the day, by scheduled departure hour.
-- late_aircraft_share_pct = share of delay minutes caused by a late incoming plane.
-- Hour 24 is excluded (a single flight scheduled at "2400").
SELECT dep_hour,
       COUNT(*) AS flights,
       ROUND(100.0 * AVG(CASE WHEN arrdel15 = 0 THEN 1.0 ELSE 0 END), 1) AS on_time_pct,
       ROUND(AVG(arrdelay), 1) AS avg_arr_delay_min,
       ROUND(100.0 * SUM(lateaircraftdelay) /
             NULLIF(SUM(carrierdelay + weatherdelay + nasdelay + securitydelay + lateaircraftdelay), 0), 1) AS late_aircraft_share_pct
FROM flights_db.flights
WHERE status = 'completed' AND dep_hour < 24
GROUP BY dep_hour
ORDER BY dep_hour;
