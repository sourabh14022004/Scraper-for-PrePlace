import sys
import argparse
import os

from scrapers.github_downloader import download_all_repos
from scrapers.github_parser import parse_all_github_repos
from scrapers.gfg_scraper import scrape_gfg_interview_corner
from scrapers.indiabix_scraper import scrape_indiabix
from scrapers.prepinsta_scraper import scrape_prepinsta
from scrapers.api_scrapers import scrape_codeforces_api, scrape_reddit_json
from pipeline.etl_transform import run_etl_pipeline
from pipeline.schema_formatter import format_data_for_schema

def main():
    parser = argparse.ArgumentParser(description="PlacePrep Data Scraping & ETL Master CLI")
    parser.add_argument("--download-github", action="store_true", help="Download GitHub repositories")
    parser.add_argument("--parse-github", action="store_true", help="Parse downloaded GitHub repositories")
    parser.add_argument("--scrape-static", action="store_true", help="Run static web scrapers (GFG, IndiaBix, PrepInsta)")
    parser.add_argument("--scrape-api", action="store_true", help="Run API scrapers (Codeforces, Reddit)")
    parser.add_argument("--run-etl", action="store_true", help="Run ETL pipeline on raw data")
    parser.add_argument("--format-schema", action="store_true", help="Format cleaned data to MongoDB schema.md")
    parser.add_argument("--all", action="store_true", help="Run full pipeline from download to MongoDB schema formatting")
    
    args = parser.parse_args()
    
    # If no flags passed, default to --all
    if not any(vars(args).values()):
        args.all = True
        
    print("=========================================================")
    print("      PlacePrep — NST Interview Intelligence Portal      ")
    print("           Data Scraping & ETL Orchestrator              ")
    print("=========================================================\n")
    
    if args.all or args.download_github:
        print("\n--- STEP 1: Downloading GitHub Repositories ---")
        download_all_repos(output_dir="data/github_repos")
        
    if args.all or args.parse_github or args.download_github:
        print("\n--- STEP 2: Parsing Downloaded GitHub Repositories ---")
        parse_all_github_repos(repos_dir="data/github_repos", output_file="data/raw/github_questions.json")
        
    if args.all or args.scrape_static:
        print("\n--- STEP 3: Running Static Web Scrapers ---")
        scrape_gfg_interview_corner(output_file="data/raw/gfg_questions.json")
        scrape_indiabix(output_file="data/raw/indiabix_questions.json")
        scrape_prepinsta(output_file="data/raw/prepinsta_questions.json")
        
    if args.all or args.scrape_api:
        print("\n--- STEP 4: Running API Scrapers ---")
        scrape_codeforces_api(output_file="data/raw/codeforces_questions.json")
        scrape_reddit_json(output_file="data/raw/reddit_experiences.json")
        
    if args.all or args.run_etl:
        print("\n--- STEP 5: Running ETL Transformation & Dataset Generation ---")
        run_etl_pipeline(raw_dir="data/raw", cleaned_dir="data/cleaned")
        
    if args.all or args.run_etl or args.format_schema:
        print("\n--- STEP 6: Formatting Data to MongoDB Schema (schema.md) ---")
        format_data_for_schema(cleaned_dir="data/cleaned", output_dir="data/mongodb_formatted")
        
    print("\n=========================================================")
    print("      All Scraping & ETL Tasks Completed Successfully!    ")
    print("=========================================================")

if __name__ == "__main__":
    main()
