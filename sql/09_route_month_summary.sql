-- Analytical data model: summary table at route x airline x month grain.
-- flights = detail table (one row per flight)
-- route_month_summary = aggregated table used for reporting and the DynamoDB scorecard.
-- Run once. If re-running, delete s3://mis467-flights-ab-sv/curated/route_month_summary/ first
-- and DROP TABLE flights_db.route_month_summary.
CREATE TABLE flights_db.route_month_summary
WITH (format = 'PARQUET',
      external_location = 's3://mis467-flights-ab-sv/curated/route_month_summary/')
AS
SELECT route, origin, dest, reporting_airline, month,
       COUNT(*) AS total_flights,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_flights,
       ROUND(100.0 * SUM(CASE WHEN status = 'completed' AND arrdel15 = 0 THEN 1 ELSE 0 END)
             / NULLIF(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0), 1) AS on_time_pct,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_pct,
       ROUND(AVG(CASE WHEN status = 'completed' THEN arrdelay END), 1) AS avg_arr_delay_min,
       SUM(COALESCE(carrierdelay, 0))      AS airline_delay_min,
       SUM(COALESCE(weatherdelay, 0))      AS weather_delay_min,
       SUM(COALESCE(nasdelay, 0))          AS air_traffic_delay_min,
       SUM(COALESCE(lateaircraftdelay, 0)) AS late_aircraft_delay_min
FROM flights_db.flights
GROUP BY route, origin, dest, reporting_airline, month;
