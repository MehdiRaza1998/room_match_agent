from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from dotenv import load_dotenv
from google.cloud import aiplatform


load_dotenv()


google_api_key = os.getenv("GEMINI_API_KEY")
os.environ["GOOGLE_API_KEY"] = google_api_key

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001") #has 3072 dimensions

embd_vector = embeddings.embed_query("hello, world!")
print("RAN")
print(len(embd_vector))



# --- 1. CONFIGURATION - FILL THESE IN! ---
PROJECT_ID = "room-matcher-ai"          # Your Google Cloud project ID
REGION = "us-central1"                      # The region of your index (e.g., "us-central1")
INDEX_ENDPOINT_ID = "891943623661191168" # The numeric ID of the Deployed Index Endpoint
DEPLOYED_INDEX_ID = "room_matcher_ai_deployed_1758989059890" # The ID you gave the deployment


print("--- Initializing Vertex AI Client ---")
aiplatform.init(project=PROJECT_ID, location=REGION)

unique_datapoint_id = "my-first-3072d-vector"

my_3072d_vector = embd_vector


# --- 4. UPSERT TO THE INDEX ---

print(f"\n--- Connecting to Index Endpoint: {INDEX_ENDPOINT_ID} ---")
    # Get a reference to your deployed index endpoint
index_endpoint = aiplatform.MatchingEngineIndexEndpoint(
        index_endpoint_name=INDEX_ENDPOINT_ID
    )

print(f"--- Upserting datapoint to Deployed Index: {DEPLOYED_INDEX_ID} ---")
# The `upsert_datapoints` method requires a list of datapoints.
index_endpoint.upsert_datapoints(
    datapoints={
            "datapoint_id": unique_datapoint_id,
            "feature_vector": my_3072d_vector,
            "restricts": [],     # optional filters
        },
    deployed_index_id=DEPLOYED_INDEX_ID
)

print("\n✅ Success! The vector has been saved to your index.")    