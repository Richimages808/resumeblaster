import requests
import firebase_admin
from firebase_admin import auth, credentials
import os
import json

# Firebase initialized by backend.core.firebase_admin on import

def verify_api():
    # Skip auth check and test SearchService directly
    from backend.services.search_service import SearchService
    
    print("Testing SearchService directly...")
    results_dict = SearchService.search_talent(
        shoot_type="Petite",
        limit=5
    )
    results = results_dict['results']
    
    print(f"Found {len(results)} results.")
    if results:
        first = results[0]
        print("First result keys:", first.keys())
        print("Portfolio:", first.get('portfolio'))
        print("Portfolio length:", len(first.get('portfolio', [])))

if __name__ == "__main__":
    verify_api()
