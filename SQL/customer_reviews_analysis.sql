USE customer_voice_intelligence;

SELECT COUNT(*) AS total_reviews
FROM customer_reviews;

SELECT
    sentiment,
    COUNT(*) AS total_reviews,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customer_reviews),
        2
    ) AS percentage
FROM customer_reviews
GROUP BY sentiment
ORDER BY total_reviews DESC;

SELECT
    rating,
    COUNT(*) AS total_reviews,
    SUM(CASE WHEN sentiment = 'Positive' THEN 1 ELSE 0 END) AS positive_reviews,
    SUM(CASE WHEN sentiment = 'Negative' THEN 1 ELSE 0 END) AS negative_reviews,
    SUM(CASE WHEN sentiment = 'Neutral' THEN 1 ELSE 0 END) AS neutral_reviews,
    ROUND(AVG(sentiment_score), 3) AS avg_sentiment_score
FROM customer_reviews
GROUP BY rating
ORDER BY rating;

SELECT
    asin,
    COUNT(*) AS total_reviews,
    SUM(CASE
        WHEN sentiment = 'Negative' THEN 1
        ELSE 0
    END) AS negative_reviews,
    ROUND(AVG(rating), 2) AS avg_rating,
    ROUND(
        SUM(CASE
            WHEN sentiment = 'Negative' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS negative_percentage
FROM customer_reviews
GROUP BY asin
HAVING COUNT(*) >= 20
ORDER BY negative_percentage DESC
LIMIT 15;

SELECT
    verified_purchase,
    COUNT(*) AS total_reviews,

    SUM(CASE
        WHEN sentiment = 'Positive' THEN 1
        ELSE 0
    END) AS positive_reviews,

    SUM(CASE
        WHEN sentiment = 'Negative' THEN 1
        ELSE 0
    END) AS negative_reviews,

    ROUND(
        SUM(CASE
            WHEN sentiment = 'Negative' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS negative_percentage

FROM customer_reviews
GROUP BY verified_purchase
ORDER BY total_reviews DESC;

-- Top-rated products with at least 20 reviews

SELECT
    asin,
    COUNT(*) AS total_reviews,
    ROUND(AVG(rating), 2) AS average_rating,
    SUM(CASE
        WHEN sentiment = 'Positive' THEN 1
        ELSE 0
    END) AS positive_reviews,
    SUM(CASE
    WHEN sentiment = 'Negative' THEN 1
    ELSE 0
END) AS negative_reviews
FROM customer_reviews
GROUP BY asin
HAVING COUNT(*) >= 20
ORDER BY average_rating DESC, total_reviews DESC
LIMIT 15;