#!/usr/bin/env python
"""
Simple runner script for the job scraper
"""
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Check if Python version is compatible
if sys.version_info < (3, 7):
    print("Error: This script requires Python 3.7 or higher")
    sys.exit(1)

# Check if required packages are installed
try:
    import requests
    import bs4
    import pandas as pd
    from dotenv import load_dotenv
except ImportError as e:
    print(f"Error: Required package not found: {e}")
    print("Please install required packages: pip install -r requirements.txt")
    sys.exit(1)

if __name__ == "__main__":
    print("Job Scraper")
    print("===========")
    
    # Run the main function
    from main import main
    main() 