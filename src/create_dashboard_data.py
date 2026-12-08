
import pandas as pd

# Load sentiment results
df = pd.read_csv(
    "data/processed/electronics_sentiment_results.csv"
)

# Load aspect analysis
aspect_df = pd.read_csv(
    "data/processed/customer_aspect_analysis.csv"
)

# 1. Create overall KPI summary
summary = pd.DataFrame({
    "Metric": [
        "Total Reviews",
        "Average Rating",
        "Positive Reviews",
        "Negative Reviews",
        "Neutral Reviews"
    ],
    "Value": [
        len(df),
        round(df["rating"].mean(), 2),
        (df["sentiment"] == "Positive").sum(),
        (df["sentiment"] == "Negative").sum(),
        (df["sentiment"] == "Neutral").sum()
    ]
})

summary.to_csv(
    "data/processed/dashboard_kpis.csv",
    index=False
)

# 2. Create sentiment distribution
sentiment_summary = (
    df["sentiment"]
    .value_counts()
    .reset_index()
)

sentiment_summary.columns = [
    "Sentiment",
    "Review_Count"
]

sentiment_summary["Percentage"] = (
    sentiment_summary["Review_Count"]
    / len(df) * 100
).round(2)

sentiment_summary.to_csv(
    "data/processed/sentiment_summary.csv",
    index=False
)

# 3. Create negative aspect summary
negative_aspects = aspect_df[
    aspect_df["sentiment"] == "Negative"
]

aspect_summary = (
    negative_aspects["aspects"]
    .value_counts()
    .reset_index()
)

aspect_summary.columns = [
    "Aspect",
    "Negative_Mentions"
]

aspect_summary.to_csv(
    "data/processed/negative_aspect_summary.csv",
    index=False
)

print("DASHBOARD DATA CREATED SUCCESSFULLY!")
print("\nKPI SUMMARY:")
print(summary)

print("\nSENTIMENT SUMMARY:")
print(sentiment_summary)

print("\nNEGATIVE ASPECT SUMMARY:")
print(aspect_summary)

