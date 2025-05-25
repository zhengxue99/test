"""
Configuration settings for the job scraper
"""

# Default job search settings
# These can be overridden by setting environment variables
DEFAULT_JOB_TITLE = "嵌入式"
DEFAULT_LOCATION = "杭州"  # 设置默认地点

# Sources to scrape (set to False to disable)
SCRAPE_INDEED = True
SCRAPE_LINKEDIN = True
SCRAPE_BOSS = True  # Boss直聘
SCRAPE_LIEPIN = True  # 猎聘网
SCRAPE_ZHILIAN = True  # 智联招聘

# 嵌入式相关关键词
EMBEDDED_KEYWORDS = [
    "嵌入式", "单片机", "MCU", "STM32", "ARM", "RTOS", 
    "驱动开发", "底层开发", "firmware", "embedded",
    "IoT", "物联网", "DSP", "FPGA", "电子工程师", "Linux",
    "C/C++", "Python", "Java", "C#", "JavaScript", "HTML",
    "CSS", "React", "Vue", "Angular", "Node.js", "Ruby",
    "Go", "Rust", "Swift", "Kotlin", "PHP", "SQL",
    "数据库", "云计算", "大数据", "人工智能", "机器学习",
    "深度学习", "自然语言处理", "计算机视觉", "语音识别",
    "IoT", "物联网", "DSP", "FPGA", "电子工程师", "Linux",
]

# Request settings
REQUEST_TIMEOUT = 30  # seconds
REQUEST_DELAY = 2  # seconds between requests
MAX_RETRIES = 3

# Output settings
OUTPUT_DIR = "output"
SAVE_AS_CSV = True
SAVE_AS_EXCEL = True