USE customer_voice_intelligence;

-- Check available tables
SHOW TABLES;

-- Check customer reviews table structure
DESCRIBE customer_reviews;

-- Check aspect analysis table structure
DESCRIBE customer_aspect_analysis;

-- Verify customer review records
SELECT COUNT(*) AS total_reviews
FROM customer_reviews;

-- Verify aspect analysis records
SELECT COUNT(*) AS total_aspect_mentions
FROM customer_aspect_analysis;