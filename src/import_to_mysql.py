
import csv
import getpass
from pathlib import Path

import mysql.connector
from mysql.connector import Error

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "data" / "processed" / "electronics_sentiment_results.csv"

BATCH_SIZE = 1000

def main():
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

    print("Connecting to MySQL...")
    password = getpass.getpass("Enter your MySQL password: ")

    connection = None
    cursor = None

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=password,
            database="customer_voice_intelligence",
            port=3306
        )

        cursor = connection.cursor()
        print("MySQL connection successful!")

        # Create a fresh project table
        cursor.execute("DROP TABLE IF EXISTS customer_reviews")

        cursor.execute("""
            CREATE TABLE customer_reviews (
                rating DOUBLE,
                title TEXT,
                review_body MEDIUMTEXT,
                asin VARCHAR(50),
                parent_asin VARCHAR(50),
                timestamp BIGINT,
                helpful_vote INT,
                verified_purchase TINYINT(1),
                review_length INT,
                review_text MEDIUMTEXT,
                sentiment_score DOUBLE,
                sentiment VARCHAR(20)
            )
        """)

        insert_query = """
            INSERT INTO customer_reviews (
                rating, title, review_body, asin, parent_asin,
                timestamp, helpful_vote, verified_purchase,
                review_length, review_text, sentiment_score, sentiment
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        batch = []
        total = 0

        # utf-8-sig handles a possible BOM in the first CSV header
        with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            required_columns = {
                "rating", "title", "text", "asin", "parent_asin",
                "timestamp", "helpful_vote", "verified_purchase",
                "review_length", "review_text", "sentiment_score",
                "sentiment"
            }

            actual_columns = set(reader.fieldnames or [])
            missing = required_columns - actual_columns

            if missing:
                raise ValueError(f"Missing CSV columns: {sorted(missing)}")

            for row in reader:
                verified = str(row["verified_purchase"]).strip().lower()
                verified_value = (
                    1 if verified == "true"
                    else 0 if verified == "false"
                    else None
                )

                values = (
                    float(row["rating"]) if row["rating"].strip() else None,
                    row["title"] or None,
                    row["text"] or None,
                    row["asin"] or None,
                    row["parent_asin"] or None,
                    int(float(row["timestamp"])) if row["timestamp"].strip() else None,
                    int(row["helpful_vote"]) if row["helpful_vote"].strip() else 0,
                    verified_value,
                    int(row["review_length"]) if row["review_length"].strip() else None,
                    row["review_text"] or None,
                    float(row["sentiment_score"]) if row["sentiment_score"].strip() else None,
                    row["sentiment"] or None
                )

                batch.append(values)

                if len(batch) >= BATCH_SIZE:
                    cursor.executemany(insert_query, batch)
                    connection.commit()
                    total += len(batch)
                    batch.clear()
                    print(f"Imported {total:,} reviews...")

        if batch:
            cursor.executemany(insert_query, batch)
            connection.commit()
            total += len(batch)

        cursor.execute("SELECT COUNT(*) FROM customer_reviews")
        database_count = cursor.fetchone()[0]

        print("\nIMPORT COMPLETED")
        print(f"Rows processed: {total:,}")
        print(f"Rows in MySQL: {database_count:,}")

        if total != database_count:
            print("WARNING: Imported row count does not match table count.")
        else:
            print("SUCCESS: All rows verified!")

    except (Error, Exception) as error:
        if connection and connection.is_connected():
            connection.rollback()
        print(f"\nIMPORT ERROR: {error}")

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
            print("MySQL connection closed.")


if __name__ == "__main__":
    main()
