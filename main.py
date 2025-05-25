import os
from dotenv import load_dotenv
from scraper import JobScraper
from data_processor import process_and_save_data
import config

def main():
    # Load environment variables
    load_dotenv()
    
    # Initialize scraper
    job_title = os.getenv("JOB_TITLE", config.DEFAULT_JOB_TITLE)
    location = os.getenv("LOCATION", config.DEFAULT_LOCATION)
    
    # Create scraper instance
    scraper = JobScraper()
    
    # Scrape jobs from different sources
    print(f"Scraping jobs for '{job_title}' in '{location if location else 'any location'}'...")
    
    # 保存所有职位信息
    all_jobs = []
    
    # Scrape from Indeed
    if config.SCRAPE_INDEED:
        indeed_jobs = scraper.scrape_indeed(job_title, location)
        print(f"Found {len(indeed_jobs)} jobs from Indeed")
        all_jobs.extend(indeed_jobs)
    
    # Scrape from LinkedIn
    if config.SCRAPE_LINKEDIN:
        linkedin_jobs = scraper.scrape_linkedin(job_title, location)
        print(f"Found {len(linkedin_jobs)} jobs from LinkedIn")
        all_jobs.extend(linkedin_jobs)
    
    # 抓取Boss直聘
    if config.SCRAPE_BOSS:
        boss_jobs = scraper.scrape_boss(job_title, location)
        print(f"Found {len(boss_jobs)} jobs from Boss直聘")
        all_jobs.extend(boss_jobs)
    
    # 抓取猎聘网
    if config.SCRAPE_LIEPIN:
        liepin_jobs = scraper.scrape_liepin(job_title, location)
        print(f"Found {len(liepin_jobs)} jobs from 猎聘网")
        all_jobs.extend(liepin_jobs)
    
    # 抓取智联招聘
    if config.SCRAPE_ZHILIAN:
        zhilian_jobs = scraper.scrape_zhilian(job_title, location)
        print(f"Found {len(zhilian_jobs)} jobs from 智联招聘")
        all_jobs.extend(zhilian_jobs)
    
    # Process and save data
    if all_jobs:
        output_file = process_and_save_data(all_jobs)
        print(f"Job data saved to {output_file}")
    else:
        print("No jobs found with the specified criteria")

if __name__ == "__main__":
    main() 