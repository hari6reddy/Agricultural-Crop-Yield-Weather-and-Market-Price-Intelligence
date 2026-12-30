-- name: yield_by_crop_year
SELECT crop, year, ROUND(AVG(yield_t_ha), 2) AS avg_yield, COUNT(*) AS records
FROM farms GROUP BY crop, year ORDER BY crop, year;

-- name: top_districts
SELECT crop, district, ROUND(AVG(yield_t_ha), 2) AS avg_yield,
       RANK() OVER (PARTITION BY crop ORDER BY AVG(yield_t_ha) DESC) AS yield_rank
FROM farms GROUP BY crop, district ORDER BY crop, yield_rank;

-- name: soil_performance
SELECT crop, soil_type, ROUND(AVG(yield_t_ha), 2) AS avg_yield
FROM farms GROUP BY crop, soil_type ORDER BY crop, avg_yield DESC;

-- name: price_trend
SELECT crop, year, ROUND(AVG(modal_price), 0) AS avg_price,
       ROUND(SUM(arrivals_tonnes), 0) AS total_arrivals
FROM prices GROUP BY crop, year ORDER BY crop, year;
