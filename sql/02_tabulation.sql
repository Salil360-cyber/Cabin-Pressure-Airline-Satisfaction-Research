-- Cabin Pressure: tabulation queries, cross-checked against the Python results.
-- Q1. Overall % satisfied and base
SELECT COUNT(*) AS base, ROUND(100.0*AVG(satisfied),1) AS pct_satisfied FROM responses;

-- Q2. Banner: % satisfied by class
SELECT class, COUNT(*) AS base, ROUND(100.0*AVG(satisfied),1) AS pct_satisfied FROM responses GROUP BY class ORDER BY pct_satisfied DESC;

-- Q3. Top-2-box per attribute (add the other 11 attributes the same way)
WITH long AS (
  SELECT 'Online Boarding' AS attribute, online_boarding AS rating FROM responses UNION ALL
  SELECT 'In-flight Wifi Service', in_flight_wifi_service FROM responses UNION ALL
  SELECT 'Seat Comfort', seat_comfort FROM responses)
SELECT attribute, COUNT(rating) AS base, ROUND(100.0*AVG(CASE WHEN rating>=4 THEN 1.0 ELSE 0 END) FILTER (WHERE rating IS NOT NULL),1) AS t2b
FROM long GROUP BY attribute ORDER BY t2b;

-- Q4. Two-way banner: travel type x class
SELECT type_of_travel, class, COUNT(*) AS base, ROUND(100.0*AVG(satisfied),1) AS pct_satisfied
FROM responses GROUP BY type_of_travel, class ORDER BY type_of_travel, pct_satisfied DESC;

-- Q5. % satisfied by arrival delay band
SELECT CASE WHEN arrival_delay = 0 THEN '1 On time' WHEN arrival_delay <= 15 THEN '2 1-15 min'
            WHEN arrival_delay <= 60 THEN '3 16-60 min' ELSE '4 60+ min' END AS delay_band,
       COUNT(*) AS base, ROUND(100.0*AVG(satisfied),1) AS pct_satisfied
FROM responses WHERE arrival_delay IS NOT NULL GROUP BY 1 ORDER BY 1;
