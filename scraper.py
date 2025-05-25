import requests
from bs4 import BeautifulSoup
import time
import random
import re
from urllib.parse import quote
import json
from fake_useragent import UserAgent

class JobScraper:
    def __init__(self):
        try:
            self.ua = UserAgent()
            self.headers = {'User-Agent': self.ua.random}
        except:
            # 如果fake_useragent库不可用，使用默认UA
            self.headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        
        # 增加常见嵌入式相关关键词
        self.embedded_keywords = [
            "嵌入式", "单片机", "MCU", "STM32", "ARM", "RTOS", 
            "驱动开发", "底层开发", "firmware", "embedded",
            "IoT", "物联网", "DSP", "FPGA", "电子工程师"
        ]
    
    def _get_soup(self, url):
        """Get BeautifulSoup object from URL with retry mechanism"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 每次请求都更新UA
                try:
                    self.headers['User-Agent'] = self.ua.random
                except:
                    pass
                
                # 添加延迟，避免请求过快
                time.sleep(random.uniform(1, 3))
                
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                return BeautifulSoup(response.text, 'html.parser')
            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt+1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    sleep_time = random.uniform(3, 8)  # 增加重试间隔
                    print(f"Retrying in {sleep_time:.1f} seconds...")
                    time.sleep(sleep_time)
                else:
                    print("Max retries reached. Giving up.")
                    return None
    
    def _clean_location(self, location_text):
        """清理地点信息，规范化格式"""
        if not location_text:
            return "未指定地点"
            
        # 移除非ASCII字符（如日语、中文等）后跟着的逗号
        location_text = re.sub(r'[^\x00-\x7F]+\s*,\s*', '', location_text)
        
        # 如果清理后为空，则返回原始文本
        if not location_text.strip():
            return "未指定地点"
            
        return location_text.strip()
    
    def _prepare_search_keywords(self, job_title):
        """准备搜索关键词，分解成关键词组合用于模糊匹配"""
        # 转换为小写并分割成单词
        words = re.findall(r'\w+', job_title.lower())
        
        # 如果是中文，按字符分割
        if any('\u4e00' <= char <= '\u9fff' for char in job_title):
            # 中文搜索保持原样，不做分词处理
            keywords = [job_title]
            
            # 如果是嵌入式相关搜索，添加相关关键词
            if "嵌入式" in job_title:
                keywords.extend(self.embedded_keywords[:5])  # 添加前5个相关关键词
            
            return keywords
        
        # 英文搜索词处理
        # 1. 原始完整关键词
        keywords = [job_title]
        
        # 2. 如果有多个单词，创建部分组合
        if len(words) > 1:
            # 添加每个单词作为独立关键词（过滤掉太短的单词）
            keywords.extend([word for word in words if len(word) > 3])
            
            # 添加相邻单词组合
            for i in range(len(words)-1):
                keywords.append(f"{words[i]} {words[i+1]}")
        
        # 3. 如果是嵌入式相关搜索，添加嵌入式相关关键词
        if "embedded" in job_title.lower() or "firmware" in job_title.lower():
            # 添加英文嵌入式相关关键词
            eng_keywords = [k for k in self.embedded_keywords if not any('\u4e00' <= c <= '\u9fff' for c in k)]
            keywords.extend(eng_keywords[:3])
        
        # 返回唯一的关键词列表
        return list(set(keywords))
    
    def _is_relevant_job(self, job_title, search_term):
        """判断职位是否与搜索词相关（模糊匹配）"""
        if not job_title or not search_term:
            return False
            
        # 转换为小写以进行不区分大小写的比较
        job_title_lower = job_title.lower()
        search_term_lower = search_term.lower()
        
        # 直接包含搜索词
        if search_term_lower in job_title_lower:
            return True
        
        # 分词比较（对于英文）
        search_words = re.findall(r'\w+', search_term_lower)
        if len(search_words) > 1:
            # 计算有多少搜索词出现在职位名称中
            matches = sum(1 for word in search_words if word in job_title_lower and len(word) > 3)
            # 如果超过一半的词匹配，认为是相关的
            if matches >= len(search_words) / 2:
                return True
        
        # 对于中文，检查是否至少包含部分字符
        if any('\u4e00' <= char <= '\u9fff' for char in search_term):
            # 对于中文搜索词，如果职位名称包含至少一半的字符，认为是相关的
            chinese_chars = [char for char in search_term if '\u4e00' <= char <= '\u9fff']
            matches = sum(1 for char in chinese_chars if char in job_title)
            if matches >= len(chinese_chars) / 2:
                return True
                
        # 嵌入式特殊处理：检查是否为嵌入式相关职位
        if search_term == "嵌入式" or search_term == "embedded":
            # 检查职位名称是否包含嵌入式相关关键词
            for keyword in self.embedded_keywords:
                if keyword.lower() in job_title_lower:
                    return True
        
        return False
    
    def scrape_indeed(self, job_title, location=""):
        """Scrape job listings from Indeed"""
        print("Scraping Indeed...")
        jobs = []
        
        # 获取搜索关键词列表
        search_keywords = self._prepare_search_keywords(job_title)
        
        for keyword in search_keywords[:2]:  # 限制只使用前两个关键词，避免过多请求
            # Format search parameters
            query = quote(keyword)
            loc = quote(location) if location else ""
            
            # 替代搜索方法，由于Indeed的反爬虫机制较强
            # 在US地区可能效果更好
            countries = ["", "in", "ca", "uk"]
            
            for country_code in countries[:1]:  # 限制只使用一个国家
                # Build URL with country code
                if country_code:
                    url = f"https://www.indeed.{country_code}/jobs?q={query}"
                else:
                    url = f"https://www.indeed.com/jobs?q={query}"
                
                if loc:
                    url += f"&l={loc}"
                
                print(f"搜索Indeed({country_code}): {keyword}")
                
                # Get page content
                soup = self._get_soup(url)
                if not soup:
                    continue
                
                # Extract job listings
                job_cards = soup.select("div.job_seen_beacon")
                
                if not job_cards:
                    # 尝试其他选择器
                    job_cards = soup.select("div.tapItem")
                
                for card in job_cards:
                    try:
                        title_elem = card.select_one("h2.jobTitle") or card.select_one("h2.title")
                        company_elem = card.select_one("span.companyName") or card.select_one("div.company")
                        location_elem = card.select_one("div.companyLocation") or card.select_one("div.location")
                        snippet_elem = card.select_one("div.job-snippet") or card.select_one("div.summary")
                        
                        if title_elem and company_elem:
                            job_title_text = title_elem.get_text().strip()
                            
                            # 检查是否与原始搜索词相关
                            if self._is_relevant_job(job_title_text, job_title):
                                location_text = location_elem.get_text().strip() if location_elem else "Not specified"
                                location_text = self._clean_location(location_text)
                                
                                # 提取链接
                                link = card.select_one("a")
                                job_url = ""
                                if link and 'href' in link.attrs:
                                    job_url = link['href']
                                    if not job_url.startswith('http'):
                                        job_url = 'https://www.indeed.com' + job_url
                                else:
                                    job_url = "No URL"
                                
                                # 检查是否已经添加过该职位（避免重复）
                                if not any(j.get('url') == job_url for j in jobs):
                                    job = {
                                        'title': job_title_text,
                                        'company': company_elem.get_text().strip(),
                                        'location': location_text,
                                        'description': snippet_elem.get_text().strip() if snippet_elem else "No description",
                                        'source': 'Indeed',
                                        'url': job_url,
                                        'search_term': keyword
                                    }
                                    jobs.append(job)
                    except Exception as e:
                        print(f"Error parsing Indeed job card: {e}")
        
        return jobs
    
    def scrape_linkedin(self, job_title, location=""):
        """Scrape job listings from LinkedIn"""
        print("Scraping LinkedIn...")
        jobs = []
        
        # 获取搜索关键词列表
        search_keywords = self._prepare_search_keywords(job_title)
        
        for keyword in search_keywords[:2]:  # 限制只使用前两个关键词，避免过多请求
            # Format search parameters
            query = quote(keyword)
            loc = quote(location) if location else ""
            
            # Build URL
            url = f"https://www.linkedin.com/jobs/search/?keywords={query}"
            if loc:
                url += f"&location={loc}"
            
            print(f"搜索LinkedIn: {keyword}")
            
            # Get page content
            soup = self._get_soup(url)
            if not soup:
                continue
            
            # Extract job listings
            job_cards = soup.select("div.base-card")
            
            for card in job_cards:
                try:
                    title_elem = card.select_one("h3.base-search-card__title")
                    company_elem = card.select_one("h4.base-search-card__subtitle")
                    location_elem = card.select_one("span.job-search-card__location")
                    link_elem = card.select_one("a.base-card__full-link")
                    
                    if title_elem and company_elem:
                        job_title_text = title_elem.get_text().strip()
                        
                        # 检查是否与原始搜索词相关
                        if self._is_relevant_job(job_title_text, job_title):
                            location_text = location_elem.get_text().strip() if location_elem else "Not specified"
                            location_text = self._clean_location(location_text)
                            
                            # 检查是否已经添加过该职位（避免重复）
                            job_url = link_elem.get('href', '') if link_elem else "No URL"
                            if not any(j.get('url') == job_url for j in jobs):
                                job = {
                                    'title': job_title_text,
                                    'company': company_elem.get_text().strip(),
                                    'location': location_text,
                                    'description': "See link for details",
                                    'source': 'LinkedIn',
                                    'url': job_url,
                                    'search_term': keyword
                                }
                                jobs.append(job)
                except Exception as e:
                    print(f"Error parsing LinkedIn job card: {e}")
        
        return jobs

    def scrape_boss(self, job_title, location=""):
        """抓取Boss直聘上的职位信息"""
        print("正在抓取Boss直聘...")
        jobs = []
        
        # 获取搜索关键词列表
        search_keywords = self._prepare_search_keywords(job_title)
        
        for keyword in search_keywords[:3]:  # 国内网站可以多尝试几个关键词
            # 格式化搜索参数
            query = quote(keyword)
            loc = quote(location) if location else ""
            
            # 构建URL (Boss直聘的URL格式可能需要根据实际情况调整)
            url = f"https://www.zhipin.com/job_detail/?query={query}"
            if loc:
                url += f"&city={loc}"
            
            print(f"搜索Boss直聘: {keyword}")
            
            # 获取页面内容
            soup = self._get_soup(url)
            if not soup:
                continue
            
            # 提取职位信息
            job_cards = soup.select("div.job-primary") or soup.select("div.job-card")
            
            for card in job_cards:
                try:
                    # 尝试多种可能的选择器
                    title_elem = (
                        card.select_one("div.job-title") or 
                        card.select_one("span.job-name") or 
                        card.select_one("h3.job-name")
                    )
                    company_elem = (
                        card.select_one("div.company-text h3.name") or 
                        card.select_one("h3.company-name") or 
                        card.select_one("div.company-name")
                    )
                    salary_elem = card.select_one("span.red") or card.select_one("span.salary")
                    location_elem = card.select_one("span.job-area") or card.select_one("span.location")
                    link_elem = card.select_one("a.job-name") or card.select_one("a")
                    
                    if title_elem and company_elem:
                        job_title_text = title_elem.get_text().strip()
                        
                        # 检查是否与原始搜索词相关
                        if self._is_relevant_job(job_title_text, job_title):
                            location_text = location_elem.get_text().strip() if location_elem else "地点未指定"
                            location_text = self._clean_location(location_text)
                            
                            # 检查是否已经添加过该职位（避免重复）
                            job_url = 'https://www.zhipin.com' + link_elem.get('href', '') if link_elem and link_elem.get('href') else "无链接"
                            if not any(j.get('url') == job_url for j in jobs):
                                job = {
                                    'title': job_title_text,
                                    'company': company_elem.get_text().strip(),
                                    'salary': salary_elem.get_text().strip() if salary_elem else "薪资面议",
                                    'location': location_text,
                                    'description': "查看链接获取详情",
                                    'source': 'Boss直聘',
                                    'url': job_url,
                                    'search_term': keyword
                                }
                                jobs.append(job)
                except Exception as e:
                    print(f"解析Boss直聘职位卡片时出错: {e}")
        
        return jobs
    
    def scrape_liepin(self, job_title, location=""):
        """抓取猎聘网上的职位信息"""
        print("正在抓取猎聘网...")
        jobs = []
        
        # 获取搜索关键词列表
        search_keywords = self._prepare_search_keywords(job_title)
        
        for keyword in search_keywords[:3]:  # 国内网站可以多尝试几个关键词
            # 格式化搜索参数
            query = quote(keyword)
            loc = quote(location) if location else ""
            
            # 构建URL
            url = f"https://www.liepin.com/zhaopin/?key={query}"
            if loc:
                url += f"&dq={loc}"
            
            print(f"搜索猎聘网: {keyword}")
            
            # 获取页面内容
            soup = self._get_soup(url)
            if not soup:
                continue
            
            # 提取职位信息
            job_cards = soup.select("div.job-card-container") or soup.select("div.job-card")
            
            for card in job_cards:
                try:
                    title_elem = card.select_one("div.job-title-box a") or card.select_one("div.job-info-container a.job-title")
                    company_elem = card.select_one("div.company-name-box a") or card.select_one("div.company-name")
                    salary_elem = card.select_one("span.job-salary") or card.select_one("span.salary")
                    location_elem = card.select_one("li.job-dq-box") or card.select_one("span.area")
                    link_elem = card.select_one("div.job-title-box a") or card.select_one("a.job-title")
                    
                    if title_elem and company_elem:
                        job_title_text = title_elem.get_text().strip()
                        
                        # 检查是否与原始搜索词相关
                        if self._is_relevant_job(job_title_text, job_title):
                            location_text = location_elem.get_text().strip() if location_elem else "地点未指定"
                            location_text = self._clean_location(location_text)
                            
                            # 检查是否已经添加过该职位（避免重复）
                            job_url = link_elem.get('href', '') if link_elem else "无链接"
                            # 修复链接前缀
                            if job_url and job_url != "无链接" and not job_url.startswith('http'):
                                job_url = 'https://www.liepin.com' + job_url
                                
                            if not any(j.get('url') == job_url for j in jobs):
                                job = {
                                    'title': job_title_text,
                                    'company': company_elem.get_text().strip(),
                                    'salary': salary_elem.get_text().strip() if salary_elem else "薪资面议",
                                    'location': location_text,
                                    'description': "查看链接获取详情",
                                    'source': '猎聘网',
                                    'url': job_url,
                                    'search_term': keyword
                                }
                                jobs.append(job)
                except Exception as e:
                    print(f"解析猎聘网职位卡片时出错: {e}")
        
        return jobs
    
    def scrape_zhilian(self, job_title, location=""):
        """抓取智联招聘上的职位信息"""
        print("正在抓取智联招聘...")
        jobs = []
        
        # 获取搜索关键词列表
        search_keywords = self._prepare_search_keywords(job_title)
        
        for keyword in search_keywords[:3]:  # 国内网站可以多尝试几个关键词
            # 格式化搜索参数
            query = quote(keyword)
            loc = quote(location) if location else ""
            
            # 构建URL
            url = f"https://sou.zhaopin.com/?kw={query}"
            if loc:
                url += f"&jl={loc}"
            
            print(f"搜索智联招聘: {keyword}")
            
            # 获取页面内容
            soup = self._get_soup(url)
            if not soup:
                continue
            
            # 提取职位信息
            job_cards = soup.select("div.positionlist-item") or soup.select("div.job-card")
            
            for card in job_cards:
                try:
                    # 尝试多种可能的选择器
                    title_elem = (
                        card.select_one("div.iteminfo__line1__jobname a") or
                        card.select_one("a.positionname") or
                        card.select_one("span.jobName")
                    )
                    company_elem = (
                        card.select_one("div.iteminfo__line1__compname a") or 
                        card.select_one("a.company-name") or
                        card.select_one("span.comName")
                    )
                    salary_elem = (
                        card.select_one("div.iteminfo__line2__jobdesc span.iteminfo__line2__jobdesc__salary") or
                        card.select_one("p.job-salary") or
                        card.select_one("span.salary")
                    )
                    location_elem = (
                        card.select_one("div.iteminfo__line2__jobdesc span.iteminfo__line2__jobdesc__city") or
                        card.select_one("span.job-address") or
                        card.select_one("span.workArea")
                    )
                    link_elem = card.select_one("div.iteminfo__line1__jobname a") or card.select_one("a")
                    
                    if title_elem and company_elem:
                        job_title_text = title_elem.get_text().strip()
                        
                        # 检查是否与原始搜索词相关
                        if self._is_relevant_job(job_title_text, job_title):
                            location_text = location_elem.get_text().strip() if location_elem else "地点未指定"
                            location_text = self._clean_location(location_text)
                            
                            # 检查是否已经添加过该职位（避免重复）
                            job_url = link_elem.get('href', '') if link_elem else "无链接"
                            # 修复链接前缀
                            if job_url and job_url != "无链接" and not job_url.startswith('http'):
                                job_url = 'https://sou.zhaopin.com' + job_url
                                
                            if not any(j.get('url') == job_url for j in jobs):
                                job = {
                                    'title': job_title_text,
                                    'company': company_elem.get_text().strip(),
                                    'salary': salary_elem.get_text().strip() if salary_elem else "薪资面议",
                                    'location': location_text,
                                    'description': "查看链接获取详情",
                                    'source': '智联招聘',
                                    'url': job_url,
                                    'search_term': keyword
                                }
                                jobs.append(job)
                except Exception as e:
                    print(f"解析智联招聘职位卡片时出错: {e}")
        
        return jobs 