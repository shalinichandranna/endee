from sentence_transformers import SentenceTransformer
import numpy as np

# Load model and documents
model = SentenceTransformer("all-MiniLM-L6-v2")
documents = []
with open("data.txt", "r") as file:
    for line in file:
        documents.append(line.strip())

doc_embeddings = model.encode(documents)

# Query from user
query = input("Ask the AI Education Bot: ")
query_embedding = model.encode([query])

# Semantic search
scores = np.dot(doc_embeddings, query_embedding.T)
best_match = documents[np.argmax(scores)]

print("\nBest Answer:")
print(best_match)
