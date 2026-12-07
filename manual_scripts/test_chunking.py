
from app.services.text_chunking import split_text_into_chunks

sample_text = """
Artificial Intelligence is transforming technology.
Machine learning helps computers learn from data.
Deep learning uses neural networks.
Natural Language Processing helps computers understand language.
"""

chunks = split_text_into_chunks(
    sample_text,
    chunk_size=10,
    chunk_overlap=2
)

print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}:")
    print(chunk)
