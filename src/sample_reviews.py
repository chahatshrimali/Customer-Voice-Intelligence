
import gzip
import json
import csv
import random
from pathlib import Path

# 1. Define file locations
input_file = Path("data/raw/Electronics.jsonl.gz")
output_folder = Path("data/processed")

output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "electronics_reviews_30000.csv"

# 2. Sampling settings
SAMPLE_SIZE = 30000
MAX_REVIEWS_TO_SCAN = 100000

random.seed(42)

reviews = []
total_reviews = 0

print("Starting Amazon Electronics data processing...")

# 3. Read compressed JSONL file
with gzip.open(input_file, "rt", encoding="utf-8") as file:

    for line in file:

        if total_reviews >= MAX_REVIEWS_TO_SCAN:
            break

        try:
            review = json.loads(line)

            record = {
                "rating": review.get("rating"),
                "title": review.get("title"),
                "text": review.get("text"),
                "asin": review.get("asin"),
                "parent_asin": review.get("parent_asin"),
                "timestamp": review.get("timestamp"),
                "helpful_vote": review.get("helpful_vote"),
                "verified_purchase": review.get("verified_purchase")
            }

            total_reviews += 1

            # 4. Reservoir sampling
            if len(reviews) < SAMPLE_SIZE:
                reviews.append(record)

            else:
                position = random.randrange(total_reviews)

                if position < SAMPLE_SIZE:
                    reviews[position] = record

            if total_reviews % 10000 == 0:
                print(f"Reviews processed: {total_reviews:,}")

        except json.JSONDecodeError:
            print("Skipping an invalid JSON line.")

# 5. Save selected reviews as CSV
if not reviews:
    raise ValueError("No reviews were extracted. Check the dataset file.")

with open(output_file, "w", newline="", encoding="utf-8-sig") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=reviews[0].keys()
    )

    writer.writeheader()
    writer.writerows(reviews)

print("\nPROCESSING COMPLETED!")
print("Reviews scanned:", total_reviews)
print("Reviews saved:", len(reviews))
print("Output file:", output_file)
