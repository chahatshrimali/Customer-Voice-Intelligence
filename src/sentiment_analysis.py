
import pandas as pd
import re
import html
from pathlib import Path
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "electronics_reviews_cleaned.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "electronics_sentiment_results.csv"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD CLEANED DATASET
# ==========================================

print("\nCUSTOMER VOICE INTELLIGENCE")
print("=" * 55)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

print(f"Total reviews loaded: {len(df):,}")


# ==========================================
# 3. VALIDATE REQUIRED COLUMNS
# ==========================================

required_columns = ["rating", "title", "text"]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# ==========================================
# 4. CLEAN REVIEW TEXT
# ==========================================

def clean_review_text(text):

    if pd.isna(text):
        return ""

    text = str(text)

    # Decode HTML entities
    text = html.unescape(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Remove URLs
    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text,
        flags=re.IGNORECASE
    )

    # Normalize unnecessary whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==========================================
# 5. COMBINE TITLE AND REVIEW TEXT
# ==========================================

df["title"] = df["title"].fillna("").astype(str)
df["text"] = df["text"].fillna("").astype(str)

df["review_text"] = (
    df["title"] + " " + df["text"]
).apply(clean_review_text)

# Remove rows without usable combined text
df = df[
    df["review_text"].str.strip().ne("")
].copy()

print(f"Reviews with usable text: {len(df):,}")


# ==========================================
# 6. INITIALIZE VADER
# ==========================================

analyzer = SentimentIntensityAnalyzer()


# ==========================================
# 7. CALCULATE SENTIMENT SCORES
# ==========================================

def analyze_sentiment(text):

    return analyzer.polarity_scores(text)["compound"]


df["sentiment_score"] = df["review_text"].apply(
    analyze_sentiment
)


# ==========================================
# 8. CLASSIFY SENTIMENT
# ==========================================

def classify_sentiment(score):

    if score >= 0.05:
        return "Positive"

    elif score <= -0.05:
        return "Negative"

    else:
        return "Neutral"


df["sentiment"] = df["sentiment_score"].apply(
    classify_sentiment
)


# ==========================================
# 9. SENTIMENT DISTRIBUTION
# ==========================================

print("\nSENTIMENT DISTRIBUTION")
print("-" * 55)

sentiment_counts = (
    df["sentiment"]
    .value_counts()
    .reindex(
        ["Positive", "Negative", "Neutral"],
        fill_value=0
    )
)

print(sentiment_counts.to_string())

print("\nSENTIMENT PERCENTAGES")

sentiment_percentages = (
    df["sentiment"]
    .value_counts(normalize=True)
    .reindex(
        ["Positive", "Negative", "Neutral"],
        fill_value=0
    ) * 100
).round(2)

print(sentiment_percentages.to_string())


# ==========================================
# 10. RATING VS SENTIMENT COMPARISON
# ==========================================

print("\nRATING VS SENTIMENT COMPARISON")
print("-" * 55)

comparison = pd.crosstab(
    df["rating"],
    df["sentiment"]
).reindex(
    columns=["Positive", "Negative", "Neutral"],
    fill_value=0
)

print(comparison.to_string())

low_rating_negative_text = df[
    df["rating"].isin([1, 2])
    & df["sentiment"].eq("Negative")
]

low_rating_positive_text = df[
    df["rating"].isin([1, 2])
    & df["sentiment"].eq("Positive")
]

print(
    "\n1-2 star reviews with negative text:",
    len(low_rating_negative_text)
)

print(
    "1-2 star reviews with positive text:",
    len(low_rating_positive_text)
)


# ==========================================
# 11. DATA QUALITY CHECK
# ==========================================

print("\nDATA QUALITY CHECK")
print("-" * 55)

print("Total output rows:", len(df))

print(
    "Missing review text:",
    df["review_text"].isna().sum()
)

print(
    "Empty review text:",
    df["review_text"].str.strip().eq("").sum()
)

print(
    "Remaining HTML tags:",
    df["review_text"].str.contains(
        r"<[^>]+>",
        regex=True
    ).sum()
)

print(
    "Missing sentiment scores:",
    df["sentiment_score"].isna().sum()
)


# ==========================================
# 12. SAVE SENTIMENT RESULTS
# ==========================================

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nOUTPUT INFORMATION")
print("-" * 55)

print("Saved file:", OUTPUT_FILE)
print("Status: SUCCESS")


# ==========================================
# 13. SAMPLE PREDICTIONS
# ==========================================

print("\nSAMPLE SENTIMENT PREDICTIONS")
print("-" * 55)

print(
    df[
        [
            "rating",
            "review_text",
            "sentiment_score",
            "sentiment"
        ]
    ]
    .head(10)
    .to_string(index=False)
)

print("\nSENTIMENT ANALYSIS COMPLETED!")
print("=" * 55)
