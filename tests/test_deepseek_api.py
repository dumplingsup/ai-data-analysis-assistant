#!/usr/bin/env python3
"""Test DeepSeek API configuration."""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from ai_data_analysis.llm_config import create_llm

def test_llm_creation():
    """Test LLM creation."""
    print("=" * 60)
    print("TEST 1: LLM Creation")
    print("=" * 60)
    
    try:
        llm = create_llm()
        print(f"✓ LLM Created Successfully")
        print(f"  Model: {llm.model}")
        print(f"  Base URL: {llm.openai_api_base}")
        print(f"  Temperature: {llm.temperature}")
        return True
    except Exception as e:
        print(f"✗ LLM Creation Failed: {str(e)}")
        return False


def test_deepseek_api_call():
    """Test actual API call to DeepSeek."""
    print("\n" + "=" * 60)
    print("TEST 2: DeepSeek API Call")
    print("=" * 60)
    
    try:
        llm = create_llm(temperature=0.7, max_tokens=100)
        
        # Simple test query
        response = llm.invoke("Hello! Reply in 10 words or less.")
        
        print(f"✓ API Call Successful")
        print(f"  Response: {response.content[:100]}")
        return True
        
    except Exception as e:
        print(f"✗ API Call Failed: {str(e)}")
        return False


def test_sql_llm():
    """Test SQL LLM configuration."""
    print("\n" + "=" * 60)
    print("TEST 3: SQL LLM Configuration")
    print("=" * 60)
    
    try:
        from ai_data_analysis.llm_config import create_sql_llm
        
        llm = create_sql_llm()
        print(f"✓ SQL LLM Created")
        print(f"  Model: {llm.model}")
        print(f"  Temperature: {llm.temperature} (should be 0 for SQL)")
        
        if llm.temperature == 0:
            print(f"  ✓ Temperature correctly set to 0 for SQL precision")
            return True
        else:
            print(f"  ✗ Temperature should be 0 for SQL")
            return False
            
    except Exception as e:
        print(f"✗ SQL LLM Creation Failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print("\n🧪 DeepSeek API Configuration Tests")
    print("=" * 60)
    
    results = []
    
    # Test 1: LLM Creation
    results.append(test_llm_creation())
    
    # Test 2: API Call
    results.append(test_deepseek_api_call())
    
    # Test 3: SQL LLM
    results.append(test_sql_llm())
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("\n✅ All tests passed! DeepSeek API is configured correctly.")
        return 0
    else:
        print(f"\n❌ {total - passed} test(s) failed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
