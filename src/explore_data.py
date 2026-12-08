
import pandas as pd

# Load our extracted customer reviews
file_path = "data/processed/electronics_reviews_30000.csv"

df = pd.read_csv(file_path)

# 1. Display dataset size
print("\n--- DATASET SIZE ---")
print("Rows and columns:", df.shape)

# 2. Display column names
print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

# 3. Display first 5 reviews
print("\n--- FIRST 5 REVIEWS ---")
print(df.head())

# 4. Check data types
print("\n--- DATA INFORMATION ---")
df.info()

# 5. Check missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# 6. Check rating distribution
print("\n--- RATING DISTRIBUTION ---")
print(df["rating"].value_counts().sort_index())

print("\nDATA EXPLORATION COMPLETED!")
