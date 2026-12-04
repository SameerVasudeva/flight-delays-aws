-- Objective 2: share of total delay minutes by cause (flights that arrived 15+ minutes late)
SELECT ROUND(100.0 * SUM(carrierdelay)      / SUM(carrierdelay + weatherdelay + nasdelay + securitydelay + lateaircraftdelay), 1) AS airline_pct,
       ROUND(100.0 * SUM(weatherdelay)      / SUM(carrierdelay + weatherdelay + nasdelay + securitydelay + lateaircraftdelay), 1) AS weather_pct,
       ROUND(100.0 * SUM(nasdelay)          / SUM(carrierdelay + weatherdelay + nasdelay + securitydelay + lateaircraftdelay), 1) AS air_traffic_system_pct,
       ROUND(100.0 * SUM(securitydelay)     / SUM(carrierdelay + weatherdelay + nasdelay + securitydelay + lateaircraftdelay), 1) AS security_pct,
       ROUND(100.0 * SUM(lateaircraftdelay) / SUM(carrierdelay + weatherdelay + nasdelay + securitydelay + lateaircraftdelay), 1) AS late_aircraft_pct
FROM flights_db.flights
WHERE status = 'completed' AND arrdel15 = 1;
