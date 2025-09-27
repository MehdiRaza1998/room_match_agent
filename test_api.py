#!/usr/bin/env python3
"""
Test script for the Room Matcher FastAPI backend.
This script demonstrates how to use the API endpoints.
"""

import requests
import json
import asyncio
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_root_endpoint():
    """Test the root endpoint."""
    print("\n🔍 Testing root endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Root endpoint: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}")
        return False

def test_validate_input():
    """Test the input validation endpoint."""
    print("\n🔍 Testing input validation...")
    try:
        # Test valid input
        valid_input = "I'm looking for a roommate in Karachi with a budget of 25,000 PKR"
        response = requests.post(f"{BASE_URL}/validate-input", json=valid_input)
        print(f"✅ Valid input validation: {response.json()}")
        
        # Test invalid input
        invalid_input = "What's the weather like today?"
        response = requests.post(f"{BASE_URL}/validate-input", json=invalid_input)
        print(f"✅ Invalid input validation: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Input validation failed: {e}")
        return False

def test_parse_profile():
    """Test the profile parsing endpoint."""
    print("\n🔍 Testing profile parsing...")
    try:
        request_data = {
            "user_input": "Hi! I'm looking for a roommate in Karachi. My budget is around 25,000 PKR per month. I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. I'm vegetarian and like to cook. I work from home so I need a quiet environment. Looking for someone similar who respects boundaries and is responsible with bills.",
            "mode": "simple"
        }
        
        response = requests.post(f"{BASE_URL}/parse-profile", json=request_data)
        print(f"✅ Profile parsing: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Profile parsing failed: {e}")
        return False

def test_search_roommates():
    """Test the roommates search endpoint."""
    print("\n🔍 Testing roommates search...")
    try:
        request_data = {
            "user_profile": "Looking for a roommate in Karachi, budget 25,000 PKR, DHA area, night owl, clean, quiet, vegetarian, works from home",
            "city": "Karachi",
            "budget_max": 30000,
            "k": 5
        }
        
        response = requests.post(f"{BASE_URL}/search-roommates", json=request_data)
        print(f"✅ Roommates search: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Roommates search failed: {e}")
        return False

def test_complete_matching():
    """Test the complete matching workflow."""
    print("\n🔍 Testing complete matching workflow...")
    try:
        request_data = {
            "user_input": "Hi! I'm looking for a roommate in Karachi. My budget is around 25,000 PKR per month. I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. I'm vegetarian and like to cook. I work from home so I need a quiet environment. Looking for someone similar who respects boundaries and is responsible with bills.",
            "mode": "simple"
        }
        
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        print(f"✅ Complete matching: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Complete matching failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Starting Room Matcher API Tests")
    print("=" * 50)
    
    # Check if server is running
    if not test_health_check():
        print("\n❌ Server is not running. Please start the FastAPI server first:")
        print("   python fastapi_backend.py")
        return
    
    # Run all tests
    tests = [
        test_root_endpoint,
        test_validate_input,
        test_parse_profile,
        test_search_roommates,
        test_complete_matching
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()
