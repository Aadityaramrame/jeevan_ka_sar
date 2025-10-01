import re
import pandas as pd
from striprtf.striprtf import rtf_to_text
from pathlib import Path

# -------------------------
# Step 1: Extract Page-wise Text
# -------------------------
def extract_pagewise_text(file_path):
    """Extract text split by page numbers from an RTF file"""
    with open(file_path, 'r', encoding="utf-8", errors="ignore") as f:
        raw_text = rtf_to_text(f.read())
    
    # Normalize whitespace
    raw_text = re.sub(r'\s+', ' ', raw_text)

    # Split on "Page X" markers
    pages = re.split(r'(Page\s*\d+)', raw_text, flags=re.IGNORECASE)

    results = []
    current_page = None

    for chunk in pages:
        if re.match(r'Page\s*\d+', chunk, flags=re.IGNORECASE):
            current_page = chunk.strip()
        else:
            if current_page and chunk.strip():
                results.append((current_page, chunk.strip()))
    
    if not results and raw_text.strip():
        results.append(("Page_Unknown", raw_text.strip()))
    
    return results

# -------------------------
# Step 2: Chunking Function
# -------------------------
def chunk_text(text, chunk_size=500, overlap=100):
    """
    Split text into chunks of ~chunk_size words with overlap.
    """
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size - overlap
    return chunks

# -------------------------
# Build Database with Chunking
# -------------------------
def build_database():
    folder = Path("/Users/aditi/Desktop/SRILA_RAG/Srila Prabhupada Biographies")
    records = []

    rtf_files = list(folder.glob("*.RTF")) + list(folder.glob("*.rtf"))
    print(f"Found {len(rtf_files)} RTF files in '{folder}'")

    for file in rtf_files:
        try:
            page_texts = extract_pagewise_text(file)
            for page_num, content in page_texts:
                # Chunk each page into smaller pieces
                chunks = chunk_text(content, chunk_size=500, overlap=100)
                for idx, chunk in enumerate(chunks):
                    records.append({
                        "file_name": file.name,
                        "page_number": page_num,
                        "chunk_id": f"{page_num}_chunk{idx+1}",
                        "content": chunk
                    })
        except Exception as e:
            print(f"⚠️ Error reading {file}: {e}")

    df = pd.DataFrame(records)
    output_path = "/Users/aditi/Desktop/SRILA_RAG/biographies_with_chunks.csv"
    df.to_csv(output_path, index=False)

    print(f"✅ Data saved to {output_path}")
    print("Total chunks:", len(df))
    return df

if __name__ == "__main__":
    df = build_database()
    print(df.head(10))
