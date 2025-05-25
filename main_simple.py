import os
from dotenv import load_dotenv
from scraper import JobScraper
from data_processor_simple import process_and_save_data
import config

def main():
    # 加载环境变量
    load_dotenv()
    
    # 初始化爬虫设置
    job_title = os.getenv("JOB_TITLE", config.DEFAULT_JOB_TITLE)
    location = os.getenv("LOCATION", config.DEFAULT_LOCATION)
    
    # 创建爬虫实例
    scraper = JobScraper()
    
    # 从不同来源抓取职位
    print(f"搜索职位: '{job_title}' 在 '{location if location else '任意地点'}'...")
    
    # 保存所有职位信息
    all_jobs = []
    
    # 抓取Indeed
    if config.SCRAPE_INDEED:
        indeed_jobs = scraper.scrape_indeed(job_title, location)
        print(f"从Indeed找到 {len(indeed_jobs)} 个职位")
        all_jobs.extend(indeed_jobs)
    
    # 抓取LinkedIn
    if config.SCRAPE_LINKEDIN:
        linkedin_jobs = scraper.scrape_linkedin(job_title, location)
        print(f"从LinkedIn找到 {len(linkedin_jobs)} 个职位")
        all_jobs.extend(linkedin_jobs)
    
    # 抓取Boss直聘
    if config.SCRAPE_BOSS:
        boss_jobs = scraper.scrape_boss(job_title, location)
        print(f"从Boss直聘找到 {len(boss_jobs)} 个职位")
        all_jobs.extend(boss_jobs)
    
    # 抓取猎聘网
    if config.SCRAPE_LIEPIN:
        liepin_jobs = scraper.scrape_liepin(job_title, location)
        print(f"从猎聘网找到 {len(liepin_jobs)} 个职位")
        all_jobs.extend(liepin_jobs)
    
    # 抓取智联招聘
    if config.SCRAPE_ZHILIAN:
        zhilian_jobs = scraper.scrape_zhilian(job_title, location)
        print(f"从智联招聘找到 {len(zhilian_jobs)} 个职位")
        all_jobs.extend(zhilian_jobs)
    
    # 处理并保存数据
    if all_jobs:
        output_file = process_and_save_data(all_jobs)
        print(f"职位数据已保存到 {output_file}")
    else:
        print("没有找到符合条件的职位")

if __name__ == "__main__":
    main() 