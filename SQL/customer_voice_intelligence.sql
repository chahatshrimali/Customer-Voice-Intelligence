
USE customer_voice_intelligence;

-- 1. Aspect-wise negative sentiment analysis

SELECT
    aspects,
    COUNT(*) AS total_mentions,
    SUM(CASE
        WHEN sentiment = 'Negative' THEN 1
        ELSE 0
    END) AS negative_mentions,
    ROUND(
        SUM(CASE
            WHEN sentiment = 'Negative' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS negative_percentage
FROM customer_aspect_analysis
GROUP BY aspects
ORDER BY negative_percentage DESC;


-- 2. Most frequently mentioned customer aspects

SELECT
    aspects,
    COUNT(*) AS total_mentions,
    SUM(CASE
        WHEN sentiment = 'Negative' THEN 1
        ELSE 0
    END) AS negative_mentions
FROM customer_aspect_analysis
GROUP BY aspects
ORDER BY total_mentions DESC;


-- 3. Most helpful negative customer reviews

SELECT
    rating,
    asin,
    helpful_vote,
    sentiment,
    LEFT(review_text, 300) AS review_excerpt    
FROM customer_reviews
WHERE sentiment = 'Negative'
ORDER BY helpful_vote DESC
LIMIT 10;
