from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from dotenv import load_dotenv
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore

# Load environment variables
load_dotenv()

# Load API keys
google_api_key = os.getenv("GEMINI_API_KEY")
os.environ["GOOGLE_API_KEY"] = google_api_key
pinecone_api_key = os.getenv("PINECONE_API_KEY")

# Initialize embeddings
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

# Initialize Pinecone
pc = Pinecone(api_key=pinecone_api_key)

# Connect to the existing index
index_name = "room-matcher-ai-housing"
index = pc.Index(index_name)

# Initialize vector store
vector_store = PineconeVectorStore(index=index, embedding=embeddings)

# Perform similarity search with metadata filter
query = "I need a furnished room with WiFi and parking in Karachi"

# Filter for available listings in Karachi with specific amenities
filter_dict = {
    "source": "housing-listings",
    "city": "Karachi",
    "availability": "Available",
    "monthly_rent_PKR": {"$lte": 25000}  # Budget constraint
}

results = vector_store.similarity_search(query, k=10, filter=filter_dict)

# Display results
print(f"Query: {query}")
print(f"Found {len(results)} results:")
print("-" * 50)

for i, result in enumerate(results, 1):
    print(f"Result {i}:")
    print(f"Content: {result.page_content}")
    print(f"Metadata: {result.metadata}")
    print("-" * 30)
