"""
Test script to check if webapp can start
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing imports...")
try:
    import streamlit as st
    print("✓ streamlit imported")
except Exception as e:
    print(f"✗ streamlit import failed: {e}")
    sys.exit(1)

try:
    from vin_scraper_advanced import scrape_vin_advanced
    print("✓ vin_scraper_advanced imported")
except Exception as e:
    print(f"✗ vin_scraper_advanced import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n✓ All imports successful!")
print("You can now run: streamlit run carfax_webapp.py")


