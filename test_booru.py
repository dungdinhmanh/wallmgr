#!/usr/bin/env python3
"""
Test script for wallmgr booru backend
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from backend.booru import BooruClient

def test_booru():
    client = BooruClient()

    # Test provider list
    providers = client.getProviderList()
    print(f"Available providers: {len(providers)}")
    for p in providers:
        print(f"  - {p['id']}: {p['name']} - {p['description']}")

    # Test tag suggestions
    print("\nTesting tag suggestions for yandere...")
    suggestions = client.getTagSuggestions('yandere', 'blue')
    print(f"Suggestions: {suggestions}")

    print("\nTesting search...")
    # Note: This would require event loop for async, but for test, just check setup
    print("Booru client initialized successfully")

if __name__ == '__main__':
    test_booru()
