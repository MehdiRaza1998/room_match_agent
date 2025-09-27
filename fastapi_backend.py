from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import asyncio
import json
from datetime import datetime
from pathlib import Path

# Import the room matcher components
from room_matcher_only_roommates import (
    # Models
    StructuredProfile,
    RoommateMatch,
    CompatibilityScore,
    FinalRecommendation,
    UserContext,
    GuardrailOutput,
    
    # Agents
    profile_parser_agent,
    roommates_finder_agent,
    compatibility_scorer_agent,
    explanation_agent,
    guardrail_agent,
    
    # Tools
    search_roommates,
    get_profile_details,
    
    # Functions
    run_room_matcher,
    setup_orchestrator_agent,
    
    # Constants
    MODE_SIMPLE,
    MODE_DEGRADED,
    
    # Dependencies
    Runner,
    RunContextWrapper,
    SQLiteSession,
    RoomMatcherMonitor
)

# FastAPI app initialization
app = FastAPI(
    title="Room Matcher API",
    description="AI-powered roommate matching system using semantic search and compatibility scoring",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class RoomMatcherRequest(BaseModel):
    user_input: str = Field(description="User's roommate preferences and requirements")
    mode: str = Field(default="simple", description="Mode: 'simple' or 'degraded'")
    city: Optional[str] = Field(default=None, description="Optional city filter")
    budget_max: Optional[int] = Field(default=None, description="Optional maximum budget filter")
    k: int = Field(default=10, description="Number of results to return")

class ProfileParseRequest(BaseModel):
    user_input: str = Field(description="Raw user input to parse into structured profile")
    mode: str = Field(default="simple", description="Mode: 'simple' or 'degraded'")

class SearchRoommatesRequest(BaseModel):
    user_profile: str = Field(description="User's profile text for similarity search")
    city: Optional[str] = Field(default=None, description="Optional city filter")
    budget_max: Optional[int] = Field(default=None, description="Optional maximum budget filter")
    k: int = Field(default=10, description="Number of results to return")

class ProfileDetailsRequest(BaseModel):
    profile_id: str = Field(description="ID of the profile to retrieve")

class CompatibilityScoreRequest(BaseModel):
    user_profile: str = Field(description="User's profile")
    candidate_profiles: List[Dict[str, Any]] = Field(description="List of candidate profiles to score")

class ExplanationRequest(BaseModel):
    user_profile: str = Field(description="User's profile")
    matches: List[Dict[str, Any]] = Field(description="List of matches to explain")

# Adapted function tools (without self parameter)
async def search_roommates_api(user_profile: str, city: str = None, budget_max: int = None, k: int = 10) -> str:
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
        
        # Import vector store from the original module
        from room_matcher_only_roommates import vector_store
        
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

async def get_profile_details_api(profile_id: str) -> str:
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

# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Room Matcher API",
        "version": "1.0.0",
        "description": "AI-powered roommate matching system",
        "endpoints": {
            "POST /match": "Complete roommate matching workflow",
            "POST /parse-profile": "Parse user input into structured profile",
            "POST /search-roommates": "Search for potential roommates",
            "POST /get-profile-details": "Get detailed profile information",
            "POST /score-compatibility": "Score compatibility between profiles",
            "POST /explain-matches": "Explain and recommend matches"
        }
    }

@app.post("/match", response_model=Dict[str, Any])
async def match_roommates(request: RoomMatcherRequest):
    """
    Complete roommate matching workflow.
    This endpoint orchestrates the entire process: profile parsing → roommates finding → compatibility scoring → explanation.
    """
    try:
        # Validate mode
        if request.mode not in [MODE_SIMPLE, MODE_DEGRADED]:
            raise HTTPException(status_code=400, detail="Mode must be 'simple' or 'degraded'")
        
        # Create user context
        context = UserContext(mode=request.mode)
        
        # Run the complete room matcher workflow
        result = await run_room_matcher(request.user_input, context)
        
        if result is None:
            raise HTTPException(status_code=400, detail="No matches found or guardrail triggered")
        
        return {
            "success": True,
            "result": result,
            "timestamp": datetime.now().isoformat(),
            "mode": request.mode
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in room matching: {str(e)}")

@app.post("/parse-profile", response_model=StructuredProfile)
async def parse_profile(request: ProfileParseRequest):
    """
    Parse user input into structured profile data.
    """
    try:
        # Validate mode
        if request.mode not in [MODE_SIMPLE, MODE_DEGRADED]:
            raise HTTPException(status_code=400, detail="Mode must be 'simple' or 'degraded'")
        
        # Create user context
        context = UserContext(mode=request.mode)
        
        # Create session
        session = SQLiteSession(session_id="profile_parser_session")
        
        # Run profile parser agent
        result = await Runner.run(
            profile_parser_agent,
            request.user_input,
            session=session,
            context=context
        )
        
        return result.final_output
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing profile: {str(e)}")

@app.post("/search-roommates", response_model=Dict[str, Any])
async def search_roommates_endpoint(request: SearchRoommatesRequest):
    """
    Search for potential roommate matches using vector similarity search.
    """
    try:
        result = await search_roommates_api(
            user_profile=request.user_profile,
            city=request.city,
            budget_max=request.budget_max,
            k=request.k
        )
        
        return {
            "success": True,
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching roommates: {str(e)}")

@app.post("/get-profile-details", response_model=Dict[str, Any])
async def get_profile_details_endpoint(request: ProfileDetailsRequest):
    """
    Get detailed information about a specific profile.
    """
    try:
        result = await get_profile_details_api(request.profile_id)
        
        return {
            "success": True,
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting profile details: {str(e)}")

@app.post("/score-compatibility", response_model=CompatibilityScore)
async def score_compatibility(request: CompatibilityScoreRequest):
    """
    Score compatibility between user profile and candidate profiles.
    """
    try:
        # Create user context (using simple mode for compatibility scoring)
        context = UserContext(mode=MODE_SIMPLE)
        
        # Create session
        session = SQLiteSession(session_id="compatibility_scorer_session")
        
        # Prepare input for compatibility scorer
        input_data = {
            "user_profile": request.user_profile,
            "candidate_profiles": request.candidate_profiles
        }
        
        # Run compatibility scorer agent
        result = await Runner.run(
            compatibility_scorer_agent,
            json.dumps(input_data),
            session=session,
            context=context
        )
        
        return result.final_output
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scoring compatibility: {str(e)}")

@app.post("/explain-matches", response_model=FinalRecommendation)
async def explain_matches(request: ExplanationRequest):
    """
    Explain matches and provide recommendations.
    """
    try:
        # Create user context (using simple mode for explanation)
        context = UserContext(mode=MODE_SIMPLE)
        
        # Create session
        session = SQLiteSession(session_id="explanation_session")
        
        # Prepare input for explanation agent
        input_data = {
            "user_profile": request.user_profile,
            "matches": request.matches
        }
        
        # Run explanation agent
        result = await Runner.run(
            explanation_agent,
            json.dumps(input_data),
            session=session,
            context=context
        )
        
        return result.final_output
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error explaining matches: {str(e)}")

@app.post("/validate-input", response_model=GuardrailOutput)
async def validate_input(user_input: str):
    """
    Validate if the input is related to roommate/housing topics.
    """
    try:
        # Create session
        session = SQLiteSession(session_id="guardrail_session")
        
        # Run guardrail agent
        result = await Runner.run(
            guardrail_agent,
            user_input,
            session=session
        )
        
        return result.final_output
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating input: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Room Matcher API"
    }

# Run the FastAPI app
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
