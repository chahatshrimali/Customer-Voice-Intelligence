
import pandas as pd
import re
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "electronics_sentiment_results.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("\nCUSTOMER VOICE INTELLIGENCE")
print("=" * 60)


# ==========================================
# 2. LOAD AND VALIDATE DATA
# ==========================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

required_columns = ["review_text", "sentiment"]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

print("Dataset loaded successfully.")
print(f"Total reviews loaded: {len(df):,}")


# ==========================================
# 3. CLEAN REVIEW TEXT
# ==========================================

def clean_review_text(text):

    if pd.isna(text):
        return ""

    text = str(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


df["review_text"] = df["review_text"].apply(
    clean_review_text
)

df["analysis_text"] = df["review_text"].str.lower()

# Remove empty reviews
df = df[
    df["analysis_text"].str.strip().ne("")
].copy()


# ==========================================
# 4. VALIDATE SENTIMENT LABELS
# ==========================================

df["sentiment"] = (
    df["sentiment"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.title()
)

valid_sentiments = [
    "Positive",
    "Negative",
    "Neutral"
]

invalid = ~df["sentiment"].isin(valid_sentiments)

if invalid.any():
    raise ValueError(
        "Invalid sentiment labels found:\n"
        + str(df.loc[invalid, "sentiment"].value_counts())
    )

# Assign unique review IDs
df["review_id"] = range(1, len(df) + 1)


# ==========================================
# 5. DEFINE PRODUCT ASPECTS
# ==========================================

aspects = {

    "Battery": [
        "battery",
        "battery life",
        "battery backup",
        "battery drain",
        "battery capacity",
        "charging",
        "charger",
        "charge time"
    ],

    "Camera": [
        "camera",
        "photo quality",
        "picture quality",
        "image quality",
        "photography",
        "camera lens"
    ],

    "Display": [
        "display",
        "screen",
        "resolution",
        "brightness",
        "touchscreen",
        "screen quality"
    ],

    "Performance": [
        "performance",
        "processor",
        "processing speed",
        "lag",
        "lagging",
        "slow response",
        "freezing",
        "slow performance"
    ],

    "Sound": [
        "sound quality",
        "speaker",
        "speakers",
        "audio quality",
        "volume",
        "bass",
        "headphones",
        "earphones",
        "microphone"
    ],

    "Build Quality": [
        "build quality",
        "build",
        "durability",
        "plastic body",
        "metal body",
        "material quality",
        "broken",
        "cracked",
        "physical damage"
    ],

    "Price": [
        "price",
        "expensive",
        "overpriced",
        "value for money",
        "worth the price",
        "cost",
        "budget friendly"
    ],

    "Delivery": [
        "delivery",
        "shipping",
        "arrived",
        "late delivery",
        "delayed delivery",
        "packaging",
        "damaged package"
    ],

    "Customer Support": [
        "customer support",
        "customer service",
        "technical support",
        "support team",
        "customer care",
        "refund",
        "replacement",
        "after sales service"
    ],

    "Heating": [
        "heating",
        "overheating",
        "overheat",
        "gets hot",
        "heats up",
        "temperature issue"
    ]
}


# ==========================================
# 6. IDENTIFY ASPECTS IN EACH REVIEW
# ==========================================

def find_aspects(review):

    found_aspects = []

    for aspect, keywords in aspects.items():

        for keyword in keywords:

            pattern = (
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)"
            )

            if re.search(pattern, review):

                found_aspects.append(aspect)
                break

    return found_aspects


df["aspects"] = df["analysis_text"].apply(
    find_aspects
)

reviews_with_aspects = int(
    df["aspects"].apply(bool).sum()
)

reviews_without_aspects = (
    len(df) - reviews_with_aspects
)

print("\nASPECT DETECTION COMPLETED")
print("-" * 60)

print(
    "Reviews mentioning at least one aspect:",
    reviews_with_aspects
)

print(
    "Reviews without identified aspects:",
    reviews_without_aspects
)


# ==========================================
# 7. EXPLODE ASPECTS INTO SEPARATE ROWS
# ==========================================

aspect_df = df.explode("aspects")

aspect_df = aspect_df.dropna(
    subset=["aspects"]
).copy()

aspect_df.drop(
    columns=["analysis_text"],
    inplace=True
)


# ==========================================
# 8. ASPECT DISTRIBUTION
# ==========================================

aspect_distribution = (
    aspect_df["aspects"]
    .value_counts()
    .rename_axis("Aspect")
    .reset_index(name="Total_Mentions")
)

print("\nCUSTOMER ASPECT DISTRIBUTION")
print("-" * 60)

print(
    aspect_distribution.to_string(index=False)
)


# ==========================================
# 9. ASPECT AND REVIEW-LEVEL SENTIMENT
# ==========================================

sentiment_summary = pd.crosstab(
    aspect_df["aspects"],
    aspect_df["sentiment"]
)

sentiment_summary = sentiment_summary.reindex(
    columns=["Positive", "Negative", "Neutral"],
    fill_value=0
)

sentiment_summary["Total_Mentions"] = (
    sentiment_summary[
        ["Positive", "Negative", "Neutral"]
    ].sum(axis=1)
)

sentiment_summary["Negative_Rate_Percent"] = (
    sentiment_summary["Negative"]
    / sentiment_summary["Total_Mentions"]
    * 100
).round(2)

sentiment_summary["Positive_Rate_Percent"] = (
    sentiment_summary["Positive"]
    / sentiment_summary["Total_Mentions"]
    * 100
).round(2)

sentiment_summary = (
    sentiment_summary
    .reset_index()
    .rename(columns={"aspects": "Aspect"})
)

print("\nASPECT SENTIMENT SUMMARY")
print("-" * 60)

print(
    sentiment_summary.to_string(index=False)
)


# ==========================================
# 10. ASPECT COUNT VALIDATION
# ==========================================

total_from_summary = int(
    sentiment_summary["Total_Mentions"].sum()
)

total_from_aspect_data = len(aspect_df)

total_from_distribution = int(
    aspect_distribution["Total_Mentions"].sum()
)

print("\nASPECT COUNT VALIDATION")
print("-" * 60)

print(
    "Total aspect records:",
    total_from_aspect_data
)

print(
    "Total summary mentions:",
    total_from_summary
)

print(
    "Total distribution mentions:",
    total_from_distribution
)

if not (
    total_from_summary
    == total_from_aspect_data
    == total_from_distribution
):
    raise ValueError(
        "ASPECT COUNT MISMATCH DETECTED! "
        "Please investigate before using the output files."
    )

print("VALIDATION PASSED: All aspect counts match.")


# ==========================================
# 11. IDENTIFY CUSTOMER PAIN POINTS
# ==========================================

pain_points = sentiment_summary[
    sentiment_summary["Negative"] > 0
].copy()

pain_points = pain_points.sort_values(
    by="Negative",
    ascending=False
).reset_index(drop=True)

print("\nTOP CUSTOMER PAIN POINTS")
print("-" * 60)

print(
    pain_points[
        [
            "Aspect",
            "Negative",
            "Total_Mentions",
            "Negative_Rate_Percent"
        ]
    ].to_string(index=False)
)


# ==========================================
# 12. DATA QUALITY VALIDATION
# ==========================================

print("\nDATA QUALITY CHECK")
print("-" * 60)

print("Total valid reviews:", len(df))

print("Reviews with aspects:", reviews_with_aspects)

print("Reviews without aspects:", reviews_without_aspects)

print("Total aspect mentions:", len(aspect_df))

print(
    "Unique reviews in aspect dataset:",
    aspect_df["review_id"].nunique()
)

print(
    "Missing review text:",
    aspect_df["review_text"].isna().sum()
)

print(
    "Missing sentiment labels:",
    aspect_df["sentiment"].isna().sum()
)

print(
    "Invalid sentiment labels:",
    (~aspect_df["sentiment"].isin(valid_sentiments)).sum()
)

print(
    "Remaining HTML tags:",
    df["review_text"].str.contains(
        r"<[^>]+>", regex=True
    ).sum()
)

duplicate_pairs = aspect_df.duplicated(
    subset=["review_id", "aspects"]
).sum()

print("Duplicate review-aspect pairs:", duplicate_pairs)

if duplicate_pairs > 0:
    raise ValueError(
        "Duplicate review-aspect pairs detected!"
    )


# ==========================================
# 13. SAVE OUTPUT FILES
# ==========================================

detailed_output = (
    OUTPUT_DIR / "customer_aspect_analysis.csv"
)

sentiment_output = (
    OUTPUT_DIR / "aspect_sentiment_summary.csv"
)

pain_output = (
    OUTPUT_DIR / "top_customer_pain_points.csv"
)

aspect_df.to_csv(
    detailed_output,
    index=False,
    encoding="utf-8-sig"
)

sentiment_summary.to_csv(
    sentiment_output,
    index=False,
    encoding="utf-8-sig"
)

pain_points.to_csv(
    pain_output,
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 14. FINAL REPORT
# ==========================================

print("\n" + "=" * 60)

print("ASPECT-BASED ANALYSIS COMPLETED SUCCESSFULLY")

print("=" * 60)

print("Total reviews analysed:", len(df))

print("Reviews with aspects:", reviews_with_aspects)

print("Total aspect mentions:", len(aspect_df))

print("\nOUTPUT FILES")

print("1.", detailed_output)
print("2.", sentiment_output)
print("3.", pain_output)

print("\nAll analysis files saved successfully!")
print("=" * 60)
