from sentence_transformers import SentenceTransformer

# Load documents
documents = []
with open("data.txt", "r") as file:
    for line in file:
        documents.append(line.strip())

# Load model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
embeddings = model.encode(documents)

# Store document+embedding (simulating Endee vector database)
data = list(zip(documents, embeddings))

print("Educational documents converted into embeddings successfully!")