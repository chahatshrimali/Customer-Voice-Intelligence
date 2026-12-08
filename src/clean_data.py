
import pandas as pd

# Load original extracted dataset
input_file = "data/processed/electronics_reviews_30000.csv"

df = pd.read_csv(input_file)

print("Original dataset:", df.shape)

# 1. Remove duplicate reviews
df = df.drop_duplicates(
    subset=["asin", "rating", "text"]
)

# 2. Remove reviews with missing or empty text
df["text"] = df["text"].fillna("").astype(str)
df["text"] = df["text"].str.strip()

df = df[df["text"] != ""]

# 3. Convert ratings into numeric values
df["rating"] = pd.to_numeric(
    df["rating"], errors="coerce"
)

# 4. Keep valid ratings between 1 and 5
df = df[df["rating"].between(1, 5)]

# 5. Clean unnecessary spaces in review text
df["text"] = df["text"].str.replace(
    r"\s+", " ", regex=True
).str.strip()

# 6. Create a review length column
df["review_length"] = df["text"].str.len()

# 7. Save cleaned dataset
output_file = "data/processed/electronics_reviews_cleaned.csv"

df.to_csv(output_file, index=False)

print("\nDATA CLEANING COMPLETED!")
print("Original rows: 30000")
print("Cleaned rows:", len(df))
print("Removed rows:", 30000 - len(df))
print("Remaining missing values:")
print(df.isnull().sum())
print("\nSaved file:", output_file)
