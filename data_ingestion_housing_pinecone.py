from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
import json
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore

load_dotenv()

# Load API keys
google_api_key = os.getenv("GEMINI_API_KEY")
os.environ["GOOGLE_API_KEY"] = google_api_key
pinecone_api_key = os.getenv("PINECONE_API_KEY")

# Initialize embeddings
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")  # has 3072 dimensions

# Initialize Pinecone
pc = Pinecone(api_key=pinecone_api_key)

# Use the same index as the roommates
index_name = "room-matcher-ai-housing"

# Check if index exists, create if not
if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        dimension=3072,  # 3072 dimensions for models/gemini-embedding-001
        metric="cosine",  # default one
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
    )

index = pc.Index(index_name)

# Load housing listings from JSON file
def load_housing_listings(json_file_path):
    """Load housing listings from JSON file"""
    with open(json_file_path, 'r', encoding='utf-8') as file:
        listings = json.load(file)
    return listings

# Process housing listings for vector storage
def process_housing_listings(listings):
    """Convert housing listings to format suitable for Pinecone"""
    docs = []
    
    for listing in listings:
        # Create a comprehensive text representation for embedding
        amenities_text = ", ".join(listing['amenities']) if listing['amenities'] else "No specific amenities"
        
        listing_text = f"""
        Housing Listing: {listing['listing_id']}
        Location: {listing['city']}, {listing['area']}
        Monthly Rent: {listing['monthly_rent_PKR']} PKR
        Rooms Available: {listing['rooms_available']}
        Amenities: {amenities_text}
        Availability: {listing['availability']}
        """
        
        # Create metadata for filtering and search
        metadata = {
            "source": "housing-listings",
            "listing_id": listing['listing_id'],
            "city": listing['city'],
            "area": listing['area'],
            "monthly_rent_PKR": listing['monthly_rent_PKR'],
            "rooms_available": listing['rooms_available'],
            "amenities": listing['amenities'],
            "availability": listing['availability']
        }
        
        docs.append({
            "id": listing['listing_id'],
            "text": listing_text.strip(),
            "metadata": metadata
        })
    
    return docs

# Main execution
if __name__ == "__main__":
    # Load housing listings
    json_file_path = "housing_listings_pakistan_400.json"
    print("Loading housing listings...")
    listings = load_housing_listings(json_file_path)
    print(f"Loaded {len(listings)} housing listings")
    
    # Process listings
    print("Processing listings for vector storage...")
    docs = process_housing_listings(listings)
    
    # Initialize vector store
    vector_store = PineconeVectorStore(index=index, embedding=embeddings)
    
    # Add listings to Pinecone in batches to avoid timeout
    batch_size = 50
    total_batches = (len(docs) + batch_size - 1) // batch_size
    
    print(f"Adding {len(docs)} housing listings to Pinecone in {total_batches} batches...")
    
    for i in range(0, len(docs), batch_size):
        batch = docs[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        
        print(f"Processing batch {batch_num}/{total_batches} ({len(batch)} listings)...")
        
        try:
            vector_store.add_texts(
                texts=[d["text"] for d in batch],
                ids=[d["id"] for d in batch],
                metadatas=[d["metadata"] for d in batch],
            )
            print(f"✅ Batch {batch_num} inserted successfully!")
        except Exception as e:
            print(f"❌ Error inserting batch {batch_num}: {str(e)}")
            continue
    
    print("✅ All housing listings inserted into Pinecone index!")
    print(f"Total listings processed: {len(docs)}")
