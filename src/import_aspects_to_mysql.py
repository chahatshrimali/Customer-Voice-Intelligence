
import csv
import getpass
from pathlib import Path

import mysql.connector

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "data" / "processed" / "customer_aspect_analysis.csv"

BATCH_SIZE = 1000

def main():
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

    password = getpass.getpass("Enter your MySQL password: ")

    connection = None
    cursor = None

    try:
        print("Connecting to MySQL...")

        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=password,
            database="customer_voice_intelligence",
            port=3306
        )

        cursor = connection.cursor()
        print("MySQL connection successful!")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer_aspect_analysis (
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
                sentiment VARCHAR(20),
                review_id VARCHAR(100),
                aspects TEXT
            )
        """)

        # Clear only this aspect-analysis table before reimporting.
        cursor.execute("TRUNCATE TABLE customer_aspect_analysis")

        insert_query = """
            INSERT INTO customer_aspect_analysis (
                rating, title, review_body, asin, parent_asin,
                timestamp, helpful_vote, verified_purchase,
                review_length, review_text, sentiment_score,
                sentiment, review_id, aspects
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s
            )
        """

        batch = []
        total_rows = 0

        with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                verified = row["verified_purchase"].strip().lower()

                verified_value = (
                    1 if verified in ("true", "1", "yes") else 0
                )

                values = (
                    float(row["rating"]) if row["rating"] else None,
                    row["title"] or None,
                    row["text"] or None,
                    row["asin"] or None,
                    row["parent_asin"] or None,
                    int(row["timestamp"]) if row["timestamp"] else None,
                    int(row["helpful_vote"]) if row["helpful_vote"] else 0,
                    verified_value,
                    int(row["review_length"]) if row["review_length"] else None,
                    row["review_text"] or None,
                    float(row["sentiment_score"]) if row["sentiment_score"] else None,
                    row["sentiment"] or None,
                    row["review_id"] or None,
                    row["aspects"] or None
                )

                batch.append(values)

                if len(batch) >= BATCH_SIZE:
                    cursor.executemany(insert_query, batch)
                    total_rows += len(batch)
                    connection.commit()
                    batch.clear()
                    print(f"Imported {total_rows:,} rows...")

        if batch:
            cursor.executemany(insert_query, batch)
            total_rows += len(batch)
            connection.commit()

        cursor.execute("SELECT COUNT(*) FROM customer_aspect_analysis")
        imported_rows = cursor.fetchone()[0]

        print("\nIMPORT COMPLETED")
        print(f"Rows processed: {total_rows:,}")
        print(f"Rows in MySQL: {imported_rows:,}")

        if total_rows == imported_rows:
            print("SUCCESS: All rows verified!")
        else:
            print("WARNING: Row counts do not match.")

    except Exception as error:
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
