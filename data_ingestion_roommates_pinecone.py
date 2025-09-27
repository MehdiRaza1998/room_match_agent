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

# Use the same index as the courses
index_name = "room-matcher-ai"

# Check if index exists, create if not
if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        dimension=3072,  # 3072 dimensions for models/gemini-embedding-001
        metric="cosine",  # default one
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
    )

index = pc.Index(index_name)

# Load roommate profiles from JSON file
def load_roommate_profiles(json_file_path):
    """Load roommate profiles from JSON file"""
    with open(json_file_path, 'r', encoding='utf-8') as file:
        profiles = json.load(file)
    return profiles

# Process roommate profiles for vector storage
def process_roommate_profiles(profiles):
    """Convert roommate profiles to format suitable for Pinecone"""
    docs = []
    
    for profile in profiles:
        # Create a comprehensive text representation for embedding
        profile_text = f"""
        Roommate Profile: {profile['raw_profile_text']}
        Location: {profile['city']}, {profile['area']}
        Budget: {profile['budget_PKR']} PKR
        Sleep Schedule: {profile['sleep_schedule']}
        Cleanliness: {profile['cleanliness']}
        Noise Tolerance: {profile['noise_tolerance']}
        Study Habits: {profile['study_habits']}
        Food Preference: {profile['food_pref']}
        """
        
        # Create metadata for filtering and search
        metadata = {
            "source": "roommate-profiles",
            "profile_id": profile['id'],
            "city": profile['city'],
            "area": profile['area'],
            "budget_PKR": profile['budget_PKR'],
            "sleep_schedule": profile['sleep_schedule'],
            "cleanliness": profile['cleanliness'],
            "noise_tolerance": profile['noise_tolerance'],
            "study_habits": profile['study_habits'],
            "food_pref": profile['food_pref'],
            "raw_profile_text": profile['raw_profile_text']
        }
        
        docs.append({
            "id": profile['id'],
            "text": profile_text.strip(),
            "metadata": metadata
        })
    
    return docs

# Main execution
if __name__ == "__main__":
    # Load roommate profiles
    json_file_path = "synthetic_roommate_profiles_pakistan_400.json"
    print("Loading roommate profiles...")
    profiles = load_roommate_profiles(json_file_path)
    print(f"Loaded {len(profiles)} roommate profiles")
    
    # Process profiles
    print("Processing profiles for vector storage...")
    docs = process_roommate_profiles(profiles)
    
    # Initialize vector store
    vector_store = PineconeVectorStore(index=index, embedding=embeddings)
    
    # Add profiles to Pinecone in batches to avoid timeout
    batch_size = 50
    total_batches = (len(docs) + batch_size - 1) // batch_size
    
    print(f"Adding {len(docs)} roommate profiles to Pinecone in {total_batches} batches...")
    
    for i in range(0, len(docs), batch_size):
        batch = docs[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        
        print(f"Processing batch {batch_num}/{total_batches} ({len(batch)} profiles)...")
        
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
    
    print("✅ All roommate profiles inserted into Pinecone index!")
    print(f"Total profiles processed: {len(docs)}")
