import os
import csv
import json
import re
from datetime import datetime

def _clean_location(location_text):
    """清理地点信息，规范化格式"""
    if not location_text:
        return "未指定地点"
        
    # 移除非ASCII字符（如日语、中文等）后跟着的逗号
    location_text = re.sub(r'[^\x00-\x7F]+\s*,\s*', '', location_text)
    
    # 如果清理后为空，则返回原始文本
    if not location_text.strip():
        return "未指定地点"
        
    return location_text.strip()

def process_and_save_data(jobs):
    """处理职位数据并保存到CSV文件（不使用pandas）"""
    if not jobs:
        return None
    
    # 标准化地点信息
    for job in jobs:
        if 'location' in job:
            job['location'] = _clean_location(job['location'])
    
    # 去重处理（根据URL）
    unique_jobs = []
    seen_urls = set()
    
    for job in jobs:
        url = job.get('url', '')
        if url not in seen_urls and url != "无链接" and url != "No URL":
            seen_urls.add(url)
            unique_jobs.append(job)
    
    # 创建输出目录
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 生成带时间戳的文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(output_dir, f"job_listings_{timestamp}.csv")
    
    # 获取所有可能的字段名
    fieldnames = set()
    for job in unique_jobs:
        fieldnames.update(job.keys())
    fieldnames = sorted(list(fieldnames))
    
    # 保存到CSV
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(unique_jobs)
    
    # 也保存为JSON格式（作为备用）
    json_file = os.path.join(output_dir, f"job_listings_{timestamp}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(unique_jobs, f, ensure_ascii=False, indent=2)
    
    # 打印摘要统计
    print("\n职位摘要:")
    print(f"- 总共找到的职位: {len(unique_jobs)}")
    
    # 按来源统计
    source_counts = {}
    for job in unique_jobs:
        source = job.get('source', '未知')
        source_counts[source] = source_counts.get(source, 0) + 1
    
    print("\n按来源统计:")
    for source, count in source_counts.items():
        print(f"- {source}: {count}")
    
    # 获取前5个职位名称
    title_counts = {}
    for job in unique_jobs:
        title = job.get('title', '未知')
        title_counts[title] = title_counts.get(title, 0) + 1
    
    print("\n热门职位名称:")
    top_titles = sorted(title_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    for title, count in top_titles:
        print(f"- {title}: {count}")
    
    # 打印搜索词统计
    search_term_counts = {}
    for job in unique_jobs:
        search_term = job.get('search_term', '原始关键词')
        search_term_counts[search_term] = search_term_counts.get(search_term, 0) + 1
    
    print("\n按搜索词统计:")
    for term, count in search_term_counts.items():
        print(f"- {term}: {count}")
    
    return filename 