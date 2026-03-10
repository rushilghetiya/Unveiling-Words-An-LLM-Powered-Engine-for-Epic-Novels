import os, re, json, uuid, hashlib
from pathlib import Path
from ebooklib import epub
from bs4 import BeautifulSoup
from tqdm import tqdm
from datetime import datetime

print("✅ Script started. Checking for EPUB files...")

RAW_DIR = Path("data/raw")
OUT_DIR = Path("unveiling_words_dataset")
OUT_DIR.mkdir(exist_ok=True, parents=True)
OUT_FILE = OUT_DIR / "novels_cleaned.jsonl"

def extract_text(path: Path) -> str:
    book = epub.read_epub(path)
    parts = []
    for item in book.get_items():
        if item.get_type() == 9:
            soup = BeautifulSoup(item.get_content(), "html.parser")
            parts.append(soup.get_text(separator="\n"))
    return "\n".join(parts)

def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"(?i)project gutenberg|standard ebooks|end of the project gutenberg", "", text)
    return text.strip()

def chunk_text(text: str, max_words=200):
    words = text.split()
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]

def process_file(path: Path):
    print(f"📖 Processing {path.name} ...")
    raw = extract_text(path)
    cleaned = clean_text(raw)
    chunks = chunk_text(cleaned)
    book_id = hashlib.sha1(path.name.encode()).hexdigest()

    meta = {
        "book_id": book_id,
        "file_name": path.name,
        "title": path.stem.replace('_', ' ').title(),
        "created_at": datetime.utcnow().isoformat() + "Z",
        "num_chunks": len(chunks),
    }

    records = []
    for i, chunk in enumerate(chunks):
        records.append({
            "book_id": book_id,
            "chunk_id": str(uuid.uuid4()),
            "title": meta["title"],
            "chunk_index": i,
            "text": chunk,
            "word_count": len(chunk.split()),
        })
    return meta, records

def main():
    epub_files = list(RAW_DIR.glob("*.epub"))
    print(f"Found {len(epub_files)} EPUB files in {RAW_DIR}")

    if not epub_files:
        print("❌ No EPUB files found. Make sure they’re inside data/raw/")
        return

    all_meta = []
    with open(OUT_FILE, "w", encoding="utf-8") as out:
        for path in tqdm(epub_files, desc="Processing books"):
            meta, records = process_file(path)
            all_meta.append(meta)
            for rec in records:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with open(OUT_DIR / "metadata.json", "w", encoding="utf-8") as m:
        json.dump(all_meta, m, indent=2)

    print("\n✅ Dataset built successfully!")
    print(f"💾 Output folder: {OUT_DIR.resolve()}")

if __name__ == "__main__":
    print("🚀 Running main() now...")
    main()
    print("🏁 Done.")
