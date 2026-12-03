-- Sanity check: flights by status.
-- Should match the Glue job output (6,879,484 completed, 102,876 cancelled, 19,258 diverted).
SELECT status, COUNT(*) AS flights
FROM flights_db.flights
GROUP BY status;
