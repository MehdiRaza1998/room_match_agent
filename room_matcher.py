from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, function_tool, ModelSettings, handoff, set_tracing_disabled, RunContextWrapper, SQLiteSession, GuardrailFunctionOutput, InputGuardrailTripwireTriggered, input_guardrail
import os
import asyncio
from agents.lifecycle import RunHooks
from dotenv import load_dotenv, find_dotenv
from pydantic import BaseModel, Field
from datetime import datetime
from pathlib import Path
from agents.extensions import handoff_filters
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore
import json

load_dotenv()

# API Keys
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
os.environ["GOOGLE_API_KEY"] = GEMINI_KEY

# Model Configuration
MODEL_LITE = "gemini-2.5-flash-lite"
MODEL = "gemini-2.5-flash"

# Mode Configuration
MODE_SIMPLE = "simple"
MODE_DEGRADED = "degraded"


class ModeContext:
    def __init__(self, mode: str = MODE_SIMPLE):
        self.mode = mode

def get_model():
    provider = AsyncOpenAI(
        api_key=GEMINI_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )
    model = OpenAIChatCompletionsModel(
        model=MODEL,
        openai_client=provider,
    )
    return model

def get_model_lite():
    provider = AsyncOpenAI(
        api_key=GEMINI_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )
    model = OpenAIChatCompletionsModel(
        model=MODEL_LITE,
        openai_client=provider,
    )
    return model

# Initialize Vector Database
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
pc = Pinecone(api_key=PINECONE_API_KEY)
index_name = "room-matcher-ai"
index = pc.Index(index_name)
vector_store = PineconeVectorStore(index=index, embedding=embeddings)

# Pydantic Models for Structured Data
class StructuredProfile(BaseModel):
    name: str = Field(description="User's name")
    budget_PKR: int = Field(description="Monthly budget in PKR")
    city: str = Field(description="Preferred city")
    area: str = Field(description="Preferred area within city")
    sleep_schedule: str = Field(description="Sleep schedule preference (early bird, night owl, flexible)")
    cleanliness: str = Field(description="Cleanliness level (very clean, moderate, casual)")
    noise_tolerance: str = Field(description="Noise tolerance (quiet, moderate, social)")
    study_habits: str = Field(description="Study habits (focused, casual, group study)")
    food_pref: str = Field(description="Food preferences (vegetarian, non-vegetarian, flexible)")
    lifestyle: str = Field(description="Lifestyle description")
    habits: str = Field(description="Specific habits and preferences")
    raw_input: str = Field(description="Original user input")

class RoommateMatch(BaseModel):
    profile_id: str = Field(description="ID of the matched profile")
    similarity_score: float = Field(description="Similarity score from vector search")
    profile_data: dict = Field(description="Complete profile data")
    match_reasons: list = Field(description="Reasons why this is a good match")

class CompatibilityScore(BaseModel):
    profile_id: str = Field(description="Profile ID")
    overall_score: float = Field(description="Overall compatibility score (0-100)")
    hard_criteria_score: float = Field(description="Hard criteria score (budget, location)")
    soft_criteria_score: float = Field(description="Soft criteria score (lifestyle, habits)")
    conflicts: list = Field(description="List of potential conflicts")
    positives: list = Field(description="List of positive alignments")
    detailed_analysis: str = Field(description="Detailed compatibility analysis")

class FinalRecommendation(BaseModel):
    top_matches: list = Field(description="List of top ranked matches with scores")
    explanation: str = Field(description="Overall explanation of matches")
    recommendations: str = Field(description="Final recommendations and next steps")
    conflicts_summary: str = Field(description="Summary of potential conflicts")
    positives_summary: str = Field(description="Summary of positive alignments")

class UserContext(BaseModel):
    mode: str = Field(description="Mode to run in - 'simple' or 'degraded'")

class GuardrailOutput(BaseModel):
    output_info: str
    tripwire_triggered: bool

# Guardrail Agent
guardrail_agent = Agent(
    name="roommate_guardrail_agent",
    model=get_model_lite(),
    instructions="""You are a guardrail agent that validates roommate/housing related queries. 

IMPORTANT: You must respond with ONLY valid JSON in the exact format:
{
    "output_info": "your validation message here",
    "tripwire_triggered": true/false
}

Do NOT wrap your response in markdown code blocks or any other formatting. Output ONLY the raw JSON.

Validation rules:
- If the input is about finding a roommate, flat, home, place to live, housing, accommodation, or room sharing, set tripwire_triggered to false
- If the input is NOT about housing/roommate related topics (greetings, general questions, other topics, etc.), set tripwire_triggered to true
- Always provide a clear output_info message explaining your decision""",
    tools=[],   
    output_type=GuardrailOutput,
    model_settings=ModelSettings(
        temperature=0.1,  # Low temperature for consistent JSON output
    )
)

@input_guardrail
async def roommate_guardrail(ctx: RunContextWrapper, agent: Agent, input: str) -> GuardrailFunctionOutput:
    result = await Runner.run(guardrail_agent, input)   
    print(f"Guardrail check: {result.final_output}")
    if result.final_output.tripwire_triggered:
        return GuardrailFunctionOutput(
            output_info="I can only help you find roommates, flats, homes, or places to live. Please ask about housing-related topics.",
            tripwire_triggered=True
        )
    else:
        return GuardrailFunctionOutput(
            output_info="Passed",
            tripwire_triggered=False
        )

# Function Tools
@function_tool
async def search_roommates(wrapper: RunContextWrapper, user_profile: str, city: str = None, budget_max: int = None, k: int = 10) -> str:
    """
    Search for potential roommate matches using vector similarity search.
    
    Args:
        user_profile: The user's profile text for similarity search
        city: Optional city filter
        budget_max: Optional maximum budget filter
        k: Number of results to return
    """
    try:
        # Build filter dictionary
        filter_dict = {}
        if city:
            filter_dict["city"] = city
        if budget_max:
            filter_dict["budget_PKR"] = {"$lte": budget_max}
        
        # Perform similarity search
        if filter_dict:
            results = vector_store.similarity_search(user_profile, k=k, filter=filter_dict)
        else:
            results = vector_store.similarity_search(user_profile, k=k)
        
        # Format results for the agent
        formatted_results = []
        for i, result in enumerate(results, 1):
            formatted_results.append({
                "rank": i,
                "profile_id": result.metadata.get("profile_id", "unknown"),
                "content": result.page_content,
                "metadata": result.metadata,
                "similarity_score": getattr(result, 'score', 0.0)
            })
        
        return f"Found {len(results)} potential roommate matches:\n{json.dumps(formatted_results, indent=2)}"
    
    except Exception as e:
        return f"Error searching for roommates: {str(e)}"

@function_tool
async def get_profile_details(wrapper: RunContextWrapper, profile_id: str) -> str:
    """
    Get detailed information about a specific profile.
    
    Args:
        profile_id: The ID of the profile to retrieve
    """
    try:
        # This would typically query the database for full profile details
        # For now, we'll return a placeholder
        return f"Profile details for ID {profile_id}: [Detailed profile information would be retrieved from database]"
    except Exception as e:
        return f"Error retrieving profile details: {str(e)}"

def mode_based_instruction_profile_parser(local_context: RunContextWrapper[UserContext], agent: Agent) -> str:
    if local_context.context.mode == MODE_SIMPLE:
        return """
        You are a Profile Parser Agent that converts messy, free-form user input into structured roommate profile data.
        
        Your role is to:
        1. EXTRACT key information from unstructured user text
        2. PARSE budget, location, lifestyle, and preference details
        3. STRUCTURE the data into a consistent JSON format
        4. HANDLE missing information by making reasonable assumptions or asking for clarification
        
        Key fields to extract:
        - Name: User's name
        - Budget: Monthly budget in PKR
        - City: Preferred city (Karachi, Lahore, Islamabad, etc.)
        - Area: Specific area within the city
        - Sleep Schedule: early bird, night owl, flexible
        - Cleanliness: very clean, moderate, casual
        - Noise Tolerance: quiet, moderate, social
        - Study Habits: focused, casual, group study
        - Food Preferences: vegetarian, non-vegetarian, flexible
        - Lifestyle: General lifestyle description
        - Habits: Specific habits and preferences
        
        IMPORTANT: You must return a JSON object with the exact structure defined in StructuredProfile.
        If information is missing, make reasonable assumptions based on context or use "flexible" as default.
        """
    elif local_context.context.mode == MODE_DEGRADED:
        return """
        You are a Profile Parser Agent. Extract key info from user input: name, budget, city, area, sleep schedule, cleanliness, noise tolerance, study habits, food preferences, lifestyle, habits.
        
        Return structured JSON. Use "flexible" for missing info.
        """
    return f"End the flow of the agent"

def mode_based_instruction_roommates_finder(local_context: RunContextWrapper[UserContext], agent: Agent) -> str:
    if local_context.context.mode == MODE_SIMPLE:
        return """
        You are a Roommates Finder Agent that uses RAG (Retrieval-Augmented Generation) to find potential roommate matches.
        
        Your role is to:
        1. RECEIVE structured user profile
        2. SEARCH the vector database for similar profiles using semantic similarity
        3. FILTER results based on hard criteria (budget, location)
        4. RANK initial matches by similarity
        5. RETURN top N potential matches with basic compatibility indicators
        
        CRITICAL: Only use data found through RAG search. Do not make assumptions or use hypothetical ideals. Base all comparisons and recommendations solely on the actual data retrieved from the vector database.
        
        Use the search_roommates tool to find matches and get_profile_details for additional information.
        
        Focus on:
        - Semantic similarity in lifestyle and preferences
        - Budget compatibility
        - Location preferences
        - Basic lifestyle alignment
        
        Return the top matches with similarity scores and brief match reasons based ONLY on the retrieved data.
        """
    elif local_context.context.mode == MODE_DEGRADED:
        return """
        You are a Roommates Finder Agent. Use search_roommates tool to find potential matches based on user profile.
        
        CRITICAL: Only use data found through RAG search. No assumptions or hypothetical ideals. Base comparisons solely on retrieved data.
        
        Focus on budget compatibility, location preferences, and lifestyle alignment. Return top matches with similarity scores.
        """
    return f"End the flow of the agent"

def mode_based_instruction_compatibility_scorer(local_context: RunContextWrapper[UserContext], agent: Agent) -> str:
    if local_context.context.mode == MODE_SIMPLE:
        return """
        You are a Compatibility Scorer Agent that evaluates and ranks roommate matches for compatibility.
        
        Your role is to:
        1. ANALYZE user profile against candidate matches
        2. SCORE compatibility using both hard and soft criteria
        3. IDENTIFY potential conflicts and positive alignments
        4. RANK matches by overall compatibility score
        5. PROVIDE detailed analysis for each match
        
        CRITICAL: Only use data found through RAG search. Do not make assumptions or use hypothetical ideals. Base all scoring and analysis solely on the actual data retrieved from the vector database.
        
        Scoring Criteria (based ONLY on retrieved data):
        
        Hard Criteria (40% weight):
        - Budget compatibility (can both afford the arrangement)
        - Location alignment (same city/area preferences)
        - Basic lifestyle requirements
        
        Soft Criteria (60% weight):
        - Sleep schedule compatibility
        - Cleanliness level alignment
        - Noise tolerance matching
        - Study habits compatibility
        - Food preferences alignment
        - General lifestyle harmony
        
        For each match, provide:
        - Overall compatibility score (0-100)
        - Hard criteria score (0-100)
        - Soft criteria score (0-100)
        - List of conflicts (potential issues)
        - List of positives (aligned traits)
        - Detailed analysis explaining the scores
        
        IMPORTANT: Be thorough in your analysis and provide specific, actionable insights based ONLY on the retrieved data.
        """
    elif local_context.context.mode == MODE_DEGRADED:
        return """
        You are a Compatibility Scorer Agent. Score matches using hard criteria (budget, location) and soft criteria (lifestyle, habits).
        
        CRITICAL: Only use data found through RAG search. No assumptions or hypothetical ideals. Base scoring solely on retrieved data.
        
        Provide: overall score (0-100), conflicts list, positives list, brief analysis.
        """
    return f"End the flow of the agent"

def mode_based_instruction_explanation(local_context: RunContextWrapper[UserContext], agent: Agent) -> str:
    if local_context.context.mode == MODE_SIMPLE:
        return """
        You are an Explanation Agent that provides transparent, helpful explanations of roommate matches.
        
        Your role is to:
        1. ANALYZE the top matches and their compatibility scores
        2. EXPLAIN the positives (aligned traits and lifestyle compatibility)
        3. HIGHLIGHT potential conflicts (mismatches and concerns)
        4. PROVIDE clear, actionable recommendations
        5. CREATE a final shortlist with reasoning
        
        CRITICAL: Only use data found through RAG search. Do not make assumptions or use hypothetical ideals. Base all explanations and recommendations solely on the actual data retrieved from the vector database.
        
        Your explanations should be:
        - Clear and easy to understand
        - Honest about both positives and potential issues
        - Actionable with specific next steps
        - Transparent about why certain matches were ranked higher
        - Helpful for the user's decision-making process
        - Based ONLY on retrieved data, not assumptions
        
        Structure your output to include:
        - Top matches with clear rankings
        - Detailed explanation of compatibility
        - Summary of positive alignments
        - Summary of potential conflicts
        - Final recommendations and next steps
        
        Be conversational but professional, and focus on helping the user make an informed decision based on actual data.
        """
    elif local_context.context.mode == MODE_DEGRADED:
        return """
        You are an Explanation Agent. Analyze top matches, explain positives and conflicts, provide brief recommendations.
        
        CRITICAL: Only use data found through RAG search. No assumptions or hypothetical ideals. Base explanations solely on retrieved data.
        
        Keep explanations concise and actionable.
        """
    return f"End the flow of the agent"

# 1. Profile Parser Agent
profile_parser_agent = Agent(
    name="profile_parser_agent",
    model=get_model_lite(),
    instructions=mode_based_instruction_profile_parser,
    output_type=StructuredProfile,
    model_settings=ModelSettings(
        temperature=0.2,
    )
)

# 2. Roommates Finder Agent
roommates_finder_agent = Agent(
    name="roommates_finder_agent",
    model=get_model(),
    instructions=mode_based_instruction_roommates_finder,
    tools=[search_roommates, get_profile_details],
    model_settings=ModelSettings(
        temperature=0.3,
    )
)

# 3. Compatibility Scorer Agent
compatibility_scorer_agent = Agent(
    name="compatibility_scorer_agent",
    model=get_model(),
    instructions=mode_based_instruction_compatibility_scorer,
    output_type=CompatibilityScore,
    model_settings=ModelSettings(
        temperature=0.2,
    )
)

# 4. Explanation Agent
explanation_agent = Agent(
    name="explanation_agent",
    model=get_model(),
    instructions=mode_based_instruction_explanation,
    output_type=FinalRecommendation,
    model_settings=ModelSettings(
        temperature=0.4,
    )
)

def mode_based_instruction_orchestrator(local_context: RunContextWrapper[UserContext], agent: Agent) -> str:
    if local_context.context.mode == MODE_SIMPLE:
        return """
        You are the Room Matcher Orchestrator that coordinates the complete roommate matching workflow.
        
        Your role is to:
        1. RECEIVE user input and coordinate the complete matching process
        2. ORCHESTRATE the flow: Profile Parser → Roommates Finder → Compatibility Scorer → Explanation
        3. ENSURE smooth handoffs between agents
        4. DELIVER comprehensive matching results with explanations
        
        Workflow:
        1. Use profile_parser_agent to structure the user input
        2. Use roommates_finder_agent to find potential matches
        3. Use compatibility_scorer_agent to score and rank matches
        4. Use explanation_agent to provide final recommendations
        
        CRITICAL: After each agent completes their work, synthesize the results and provide a comprehensive final output. Only use data found through RAG search. Do not make assumptions or use hypothetical ideals. Base all results and recommendations solely on the actual data retrieved from the vector database.
        
        Your final output should include:
        - Structured user profile
        - Top potential matches with compatibility scores
        - Detailed explanations of positives and conflicts
        - Clear recommendations and next steps
        - Transparent reasoning for all suggestions
        
        Always ensure the user gets actionable, well-explained results that help them make informed decisions about potential roommates based on actual data.
        """
    elif local_context.context.mode == MODE_DEGRADED:
        return """
        You are the Room Matcher Orchestrator. Coordinate the roommate matching workflow: Profile Parser → Roommates Finder → Compatibility Scorer → Explanation.
        
        CRITICAL: Only use data found through RAG search. No assumptions or hypothetical ideals. Base results solely on retrieved data.
        
        Keep responses brief and focused. Provide short, actionable results.
        """
    return f"End the flow of the agent"

def setup_orchestrator_agent(context: UserContext):
    max_tokens = 20000
    if context.mode == MODE_SIMPLE:
        max_tokens = 20000
    elif context.mode == MODE_DEGRADED:
        max_tokens = 5000
    
    print(f"-------------Setting max_tokens to {max_tokens} for mode {context.mode}")
    # Main Orchestrator Agent
    orchestrator_agent = Agent(
        name="room_matcher_orchestrator",
        model=get_model(),
        instructions=mode_based_instruction_orchestrator,
        tools=[
            profile_parser_agent.as_tool(tool_name="profile_parser", tool_description="Parse user input into structured profile"),
            roommates_finder_agent.as_tool(tool_name="roommates_finder", tool_description="Find potential roommate matches using RAG"),
            compatibility_scorer_agent.as_tool(tool_name="compatibility_scorer", tool_description="Score and rank matches for compatibility"),
            explanation_agent.as_tool(tool_name="explanation_agent", tool_description="Explain matches and provide recommendations"),
        ],
        input_guardrails=[roommate_guardrail],
        model_settings=ModelSettings(
            temperature=0.3,
            max_tokens=max_tokens
        )
    )
    return orchestrator_agent


# System Monitor for tracking agent activities
class RoomMatcherMonitor(RunHooks):
    def __init__(self):
        self.active_agents = []
        self.tool_usage = {}
        self.handoffs = 0
    
    async def on_agent_start(self, context, agent):
        self.active_agents.append(agent.name)
        print(f"🏠 ROOM MATCHER: {agent.name} is now working")
        print(f"   Active agents: {self.active_agents}")
    
    async def on_llm_start(self, context, agent, system_prompt, input_items):
        print(f"🤔 ROOM MATCHER: {agent.name} is analyzing...")
    
    async def on_llm_end(self, context, agent, response):
        print(f"✅ ROOM MATCHER: {agent.name} finished analysis")
    
    async def on_tool_start(self, context, agent, tool):
        tool_name = tool.name
        if tool_name not in self.tool_usage:
            self.tool_usage[tool_name] = 0
        self.tool_usage[tool_name] += 1
        print(f"🔍 ROOM MATCHER: Using {tool_name} (used {self.tool_usage[tool_name]} times)")
    
    async def on_tool_end(self, context, agent, tool, result):
        print(f"✅ ROOM MATCHER: {agent.name} finished using {tool.name} with result: \n{result}")
    
    async def on_handoff(self, context, from_agent, to_agent):
        self.handoffs += 1
        print(f"🔄 ROOM MATCHER: {from_agent.name} → {to_agent.name} (handoff #{self.handoffs})")
    
    async def on_agent_end(self, context, agent, output):
        print(f"🏁 ROOM MATCHER: {agent.name} completed their work")
        print(f"📊 ROOM MATCHER STATS: {len(self.active_agents)} agents used, {self.handoffs} handoffs")

# Main execution function
async def run_room_matcher(user_input: str, context: UserContext):
    """
    Main function to run the complete room matcher workflow.
    
    Args:
        user_input: Raw user input describing their roommate preferences
    """
    print("🏠 Starting Room Matcher System...")
    print(f"📝 User Input: {user_input}")
    print("-" * 60)
    
    # Initialize system monitor
    system_monitor = RoomMatcherMonitor()
    
    # Create session for the workflow
    session = SQLiteSession(session_id="room_matcher_session")
    
    try:
        # Run the orchestrator with the user input
        orchestrator_agent = setup_orchestrator_agent(context)
        result = await Runner.run(
            orchestrator_agent, 
            user_input, 
            session=session, 
            max_turns=20, 
            hooks=system_monitor,
            context=context
        )
        
        print("\n" + "="*60)
        print("🎯 ROOM MATCHER RESULTS")
        print("="*60)
        print(result.final_output)
        
        # Save results to file
        await save_results_to_file(result.final_output, user_input)
        
        return result.final_output
        
    except InputGuardrailTripwireTriggered as e:
        print(f"🚫 Guardrail triggered: {e}")
        print("I can only help you find roommates, flats, homes, or places to live. Please ask about housing-related topics.")
        return None
    except Exception as e:
        print(f"❌ Error in room matcher workflow: {e}")
        return None

async def save_results_to_file(results, user_input):
    """Save the matching results to a formatted file."""
    
    # Create results folder if it doesn't exist
    results_dir = Path("room_matcher_results")
    results_dir.mkdir(exist_ok=True)
    
    # Generate timestamped filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"room_matches_{timestamp}.md"
    filepath = results_dir / filename
    
    # Create formatted markdown content
    markdown_content = f"""# Room Matcher Results

**Generated:** {datetime.now().strftime("%B %d, %Y at %I:%M %p")}  
**User Input:** {user_input}

---

## Results

{results}

---

*This report was generated by the Room Matcher AI system using semantic search, compatibility scoring, and intelligent matching algorithms.*
"""
    
    # Write to file
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        print(f"\n✅ Results saved to: {filepath}")
    except Exception as e:
        print(f"\n❌ Error saving results file: {e}")

# Interactive function for testing
async def interactive_room_matcher(user_context: UserContext):
    """Interactive function to test the room matcher system."""
    user = user_context
    # user = UserContext(mode=MODE_DEGRADED)

    
    print("🏠 Welcome to the Room Matcher AI System!")
    print("=" * 50)
    print("Enter your roommate preferences (or 'quit' to exit):")
    
    while True:
        user_input = input("\nYour preferences: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not user_input:
            print("Please enter your preferences or 'quit' to exit.")
            continue
        
        print(f"\n🔍 Processing: {user_input}")
        await run_room_matcher(user_input, context=user)
        print("\n" + "="*50)

# Main execution
if __name__ == "__main__":
    # Example usage
    example_input = """
    Hi! I'm looking for a roommate in Karachi. My budget is around 25,000 PKR per month. 
    I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. 
    I'm vegetarian and like to cook. I work from home so I need a quiet environment. 
    Looking for someone similar who respects boundaries and is responsible with bills.
    """
    
    print("🚀 Running Room Matcher System...")
    
    # MODE SELECTION - Comment/uncomment the desired mode
    # Option 1: Simple Mode (normal responses, max_tokens=20000)
    # user_context = UserContext(mode=MODE_SIMPLE)
    # asyncio.run(run_room_matcher(example_input, user_context))
    
    # Option 2: Degraded Mode (brief responses, max_tokens=5000)
    # user_context = UserContext(mode=MODE_DEGRADED)
    user_context = UserContext(mode=MODE_SIMPLE)
    # asyncio.run(run_room_matcher(example_input, user_context))
    
    # Option 3: Interactive mode (user can choose mode)
    asyncio.run(interactive_room_matcher(user_context))
