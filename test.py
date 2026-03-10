import pandas as pd

# Load the dataset
df = pd.read_json("unveiling_words_dataset/novels_cleaned.jsonl", lines=True)

# Show dataset summary
print("✅ Dataset Loaded Successfully!")
print("Shape (rows, columns):", df.shape)
print("\n📚 Unique Titles:")
for title in df["title"].unique():
    print(" -", title)

# Optional: preview a few lines
print("\n🔹 Sample rows:")
print(df.head(3))
