-- Data quality check after the cause-field fix.
-- missing_cause = completed flight that arrived 15+ min late but has no cause data.
SELECT status, missing_cause, COUNT(*) AS flights
FROM flights_db.flights
GROUP BY status, missing_cause
ORDER BY status;
