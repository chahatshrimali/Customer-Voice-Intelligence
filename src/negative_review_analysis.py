
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "electronics_reviews_cleaned.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "negative_reviews.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD CLEANED DATASET
# ==========================================

print("\nCUSTOMER VOICE INTELLIGENCE")
print("=" * 50)

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Cleaned dataset not found: {DATA_PATH}"
    )

print("Loading cleaned electronics review dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset loaded successfully: {len(df):,} reviews")


# ==========================================
# 3. VALIDATE REQUIRED COLUMNS
# ==========================================

required_columns = ["rating", "title", "text"]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# ==========================================
# 4. VALIDATE DATA
# ==========================================

df["rating"] = pd.to_numeric(
    df["rating"], errors="coerce"
)

df["text"] = df["text"].fillna("").astype(str).str.strip()
df["title"] = df["title"].fillna("").astype(str).str.strip()

# Keep valid ratings and non-empty review text
df = df[
    df["rating"].between(1, 5)
    & df["text"].ne("")
].copy()


# ==========================================
# 5. EXTRACT NEGATIVE RATING REVIEWS
# ==========================================

negative_reviews = df[
    df["rating"].isin([1, 2])
].copy()

negative_reviews = negative_reviews.rename(
    columns={
        "rating": "Rating",
        "title": "Title",
        "text": "Review_text"
    }
)


# ==========================================
# 6. RATING DISTRIBUTION
# ==========================================

rating_distribution = (
    negative_reviews["Rating"]
    .value_counts()
    .sort_index()
)


# ==========================================
# 7. SAVE OUTPUT
# ==========================================

negative_reviews.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 8. FINAL ANALYSIS SUMMARY
# ==========================================

print("\nNEGATIVE REVIEW ANALYSIS")
print("-" * 50)

print(f"Valid cleaned reviews: {len(df):,}")
print(f"Negative rating reviews: {len(negative_reviews):,}")

print("\nNEGATIVE RATING DISTRIBUTION")
print("-" * 50)

print(rating_distribution.to_string())

print("\nOUTPUT INFORMATION")
print("-" * 50)

print(f"File saved: {OUTPUT_FILE}")
print("Status: SUCCESS")

print("\nNegative review preparation completed!")
print("=" * 50)
