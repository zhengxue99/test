import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import os
import sys

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入主程序和配置
from scraper import JobScraper
from data_processor import process_and_save_data
import config

class JobScraperGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("职位搜索爬虫")
        self.root.geometry("600x550")  # 增加高度以容纳新的数据源
        self.root.resizable(True, True)
        
        # 设置样式
        self.style = ttk.Style()
        self.style.configure("TButton", font=("微软雅黑", 10))
        self.style.configure("TLabel", font=("微软雅黑", 10))
        self.style.configure("TCheckbutton", font=("微软雅黑", 10))
        self.style.configure("TEntry", font=("微软雅黑", 10))
        
        # 创建主框架
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(self.main_frame, text="职位搜索爬虫", font=("微软雅黑", 16, "bold"))
        title_label.pack(pady=10)
        
        # 创建设置框架
        settings_frame = ttk.LabelFrame(self.main_frame, text="搜索设置", padding="10")
        settings_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 职位名称
        job_title_frame = ttk.Frame(settings_frame)
        job_title_frame.pack(fill=tk.X, pady=5)
        
        job_title_label = ttk.Label(job_title_frame, text="职位名称:", width=10)
        job_title_label.pack(side=tk.LEFT, padx=5)
        
        self.job_title_var = tk.StringVar(value=config.DEFAULT_JOB_TITLE)
        self.job_title_entry = ttk.Entry(job_title_frame, textvariable=self.job_title_var, width=40)
        self.job_title_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # 地点
        location_frame = ttk.Frame(settings_frame)
        location_frame.pack(fill=tk.X, pady=5)
        
        location_label = ttk.Label(location_frame, text="地点:", width=10)
        location_label.pack(side=tk.LEFT, padx=5)
        
        self.location_var = tk.StringVar(value=config.DEFAULT_LOCATION)
        self.location_entry = ttk.Entry(location_frame, textvariable=self.location_var, width=40)
        self.location_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # 数据源选择框架
        sources_frame = ttk.LabelFrame(self.main_frame, text="数据源", padding="10")
        sources_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 创建左右两列布局
        sources_left_frame = ttk.Frame(sources_frame)
        sources_left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        sources_right_frame = ttk.Frame(sources_frame)
        sources_right_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Indeed选择 (左侧)
        self.indeed_var = tk.BooleanVar(value=config.SCRAPE_INDEED)
        indeed_check = ttk.Checkbutton(sources_left_frame, text="Indeed", variable=self.indeed_var)
        indeed_check.pack(anchor=tk.W, pady=2)
        
        # LinkedIn选择 (左侧)
        self.linkedin_var = tk.BooleanVar(value=config.SCRAPE_LINKEDIN)
        linkedin_check = ttk.Checkbutton(sources_left_frame, text="LinkedIn", variable=self.linkedin_var)
        linkedin_check.pack(anchor=tk.W, pady=2)
        
        # Boss直聘选择 (左侧)
        self.boss_var = tk.BooleanVar(value=config.SCRAPE_BOSS)
        boss_check = ttk.Checkbutton(sources_left_frame, text="Boss直聘", variable=self.boss_var)
        boss_check.pack(anchor=tk.W, pady=2)
        
        # 猎聘网选择 (右侧)
        self.liepin_var = tk.BooleanVar(value=config.SCRAPE_LIEPIN)
        liepin_check = ttk.Checkbutton(sources_right_frame, text="猎聘网", variable=self.liepin_var)
        liepin_check.pack(anchor=tk.W, pady=2)
        
        # 智联招聘选择 (右侧)
        self.zhilian_var = tk.BooleanVar(value=config.SCRAPE_ZHILIAN)
        zhilian_check = ttk.Checkbutton(sources_right_frame, text="智联招聘", variable=self.zhilian_var)
        zhilian_check.pack(anchor=tk.W, pady=2)
        
        # 全选按钮 (右侧)
        select_all_btn = ttk.Button(sources_right_frame, text="全选", command=self.select_all_sources, width=8)
        select_all_btn.pack(anchor=tk.W, pady=2)
        
        # 高级设置框架
        advanced_frame = ttk.LabelFrame(self.main_frame, text="高级设置", padding="10")
        advanced_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 请求延迟
        delay_frame = ttk.Frame(advanced_frame)
        delay_frame.pack(fill=tk.X, pady=5)
        
        delay_label = ttk.Label(delay_frame, text="请求延迟(秒):", width=15)
        delay_label.pack(side=tk.LEFT, padx=5)
        
        self.delay_var = tk.DoubleVar(value=config.REQUEST_DELAY)
        delay_spin = ttk.Spinbox(delay_frame, from_=0.5, to=10.0, increment=0.5, textvariable=self.delay_var, width=10)
        delay_spin.pack(side=tk.LEFT, padx=5)
        
        # 重试次数
        retry_frame = ttk.Frame(advanced_frame)
        retry_frame.pack(fill=tk.X, pady=5)
        
        retry_label = ttk.Label(retry_frame, text="重试次数:", width=15)
        retry_label.pack(side=tk.LEFT, padx=5)
        
        self.retry_var = tk.IntVar(value=config.MAX_RETRIES)
        retry_spin = ttk.Spinbox(retry_frame, from_=1, to=10, increment=1, textvariable=self.retry_var, width=10)
        retry_spin.pack(side=tk.LEFT, padx=5)
        
        # 输出选项框架
        output_frame = ttk.LabelFrame(self.main_frame, text="输出设置", padding="10")
        output_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # CSV输出
        self.csv_var = tk.BooleanVar(value=config.SAVE_AS_CSV)
        csv_check = ttk.Checkbutton(output_frame, text="保存为CSV", variable=self.csv_var)
        csv_check.pack(anchor=tk.W, pady=2)
        
        # Excel输出
        self.excel_var = tk.BooleanVar(value=config.SAVE_AS_EXCEL)
        excel_check = ttk.Checkbutton(output_frame, text="保存为Excel", variable=self.excel_var)
        excel_check.pack(anchor=tk.W, pady=2)
        
        # 输出目录
        output_dir_frame = ttk.Frame(output_frame)
        output_dir_frame.pack(fill=tk.X, pady=5)
        
        output_dir_label = ttk.Label(output_dir_frame, text="输出目录:", width=10)
        output_dir_label.pack(side=tk.LEFT, padx=5)
        
        self.output_dir_var = tk.StringVar(value=config.OUTPUT_DIR)
        self.output_dir_entry = ttk.Entry(output_dir_frame, textvariable=self.output_dir_var, width=30)
        self.output_dir_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        browse_btn = ttk.Button(output_dir_frame, text="浏览...", command=self.browse_output_dir)
        browse_btn.pack(side=tk.LEFT, padx=5)
        
        # 状态框架
        self.status_frame = ttk.LabelFrame(self.main_frame, text="状态", padding="10")
        self.status_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 状态文本框
        self.status_text = tk.Text(self.status_frame, height=6, width=50, font=("微软雅黑", 9))
        self.status_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(self.status_text, command=self.status_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)
        
        # 初始状态
        self.status_text.insert(tk.END, "准备就绪，请设置搜索参数并点击'开始搜索'按钮。\n")
        self.status_text.config(state=tk.DISABLED)
        
        # 按钮框架
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=10)
        
        # 开始按钮
        self.start_btn = ttk.Button(button_frame, text="开始搜索", command=self.start_scraping)
        self.start_btn.pack(side=tk.RIGHT, padx=5)
        
        # 重置按钮
        reset_btn = ttk.Button(button_frame, text="重置", command=self.reset_form)
        reset_btn.pack(side=tk.RIGHT, padx=5)
        
        # 退出按钮
        exit_btn = ttk.Button(button_frame, text="退出", command=self.root.destroy)
        exit_btn.pack(side=tk.RIGHT, padx=5)
        
        # 进度条
        self.progress = ttk.Progressbar(self.main_frame, orient=tk.HORIZONTAL, length=100, mode='indeterminate')
        self.progress.pack(fill=tk.X, padx=5, pady=5)
        
        # 绑定事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def select_all_sources(self):
        """选择或取消选择所有数据源"""
        # 检查当前是否全部选中
        all_selected = (self.indeed_var.get() and self.linkedin_var.get() and 
                        self.boss_var.get() and self.liepin_var.get() and 
                        self.zhilian_var.get())
        
        # 如果全部选中，则取消全部；否则全部选中
        new_state = not all_selected
        self.indeed_var.set(new_state)
        self.linkedin_var.set(new_state)
        self.boss_var.set(new_state)
        self.liepin_var.set(new_state)
        self.zhilian_var.set(new_state)
        
    def update_status(self, message):
        """更新状态文本框"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
        self.root.update()
    
    def browse_output_dir(self):
        """浏览输出目录"""
        directory = filedialog.askdirectory(initialdir=self.output_dir_var.get())
        if directory:
            self.output_dir_var.set(directory)
    
    def reset_form(self):
        """重置表单为默认值"""
        self.job_title_var.set(config.DEFAULT_JOB_TITLE)
        self.location_var.set(config.DEFAULT_LOCATION)
        self.indeed_var.set(config.SCRAPE_INDEED)
        self.linkedin_var.set(config.SCRAPE_LINKEDIN)
        self.boss_var.set(config.SCRAPE_BOSS)
        self.liepin_var.set(config.SCRAPE_LIEPIN)
        self.zhilian_var.set(config.SCRAPE_ZHILIAN)
        self.delay_var.set(config.REQUEST_DELAY)
        self.retry_var.set(config.MAX_RETRIES)
        self.csv_var.set(config.SAVE_AS_CSV)
        self.excel_var.set(config.SAVE_AS_EXCEL)
        self.output_dir_var.set(config.OUTPUT_DIR)
        
        self.status_text.config(state=tk.NORMAL)
        self.status_text.delete(1.0, tk.END)
        self.status_text.insert(tk.END, "表单已重置为默认值。\n")
        self.status_text.config(state=tk.DISABLED)
    
    def scrape_jobs(self):
        """执行爬虫操作"""
        # 获取用户设置
        job_title = self.job_title_var.get().strip()
        location = self.location_var.get().strip()
        scrape_indeed = self.indeed_var.get()
        scrape_linkedin = self.linkedin_var.get()
        scrape_boss = self.boss_var.get()
        scrape_liepin = self.liepin_var.get()
        scrape_zhilian = self.zhilian_var.get()
        
        # 检查必填项
        if not job_title:
            messagebox.showerror("错误", "请输入职位名称")
            self.start_btn.config(state=tk.NORMAL)
            self.progress.stop()
            return
        
        # 检查至少选择一个数据源
        if not any([scrape_indeed, scrape_linkedin, scrape_boss, scrape_liepin, scrape_zhilian]):
            messagebox.showerror("错误", "请至少选择一个数据源")
            self.start_btn.config(state=tk.NORMAL)
            self.progress.stop()
            return
        
        # 更新状态
        self.update_status(f"开始搜索职位: '{job_title}' 在 '{location if location else '任意地点'}'...")
        
        # 创建爬虫实例
        scraper = JobScraper()
        
        # 保存找到的工作
        all_jobs = []
        
        # 抓取Indeed
        if scrape_indeed:
            self.update_status("正在从Indeed抓取数据...")
            indeed_jobs = scraper.scrape_indeed(job_title, location)
            self.update_status(f"从Indeed找到 {len(indeed_jobs)} 个职位")
            all_jobs.extend(indeed_jobs)
        
        # 抓取LinkedIn
        if scrape_linkedin:
            self.update_status("正在从LinkedIn抓取数据...")
            linkedin_jobs = scraper.scrape_linkedin(job_title, location)
            self.update_status(f"从LinkedIn找到 {len(linkedin_jobs)} 个职位")
            all_jobs.extend(linkedin_jobs)
        
        # 抓取Boss直聘
        if scrape_boss:
            self.update_status("正在从Boss直聘抓取数据...")
            boss_jobs = scraper.scrape_boss(job_title, location)
            self.update_status(f"从Boss直聘找到 {len(boss_jobs)} 个职位")
            all_jobs.extend(boss_jobs)
        
        # 抓取猎聘网
        if scrape_liepin:
            self.update_status("正在从猎聘网抓取数据...")
            liepin_jobs = scraper.scrape_liepin(job_title, location)
            self.update_status(f"从猎聘网找到 {len(liepin_jobs)} 个职位")
            all_jobs.extend(liepin_jobs)
        
        # 抓取智联招聘
        if scrape_zhilian:
            self.update_status("正在从智联招聘抓取数据...")
            zhilian_jobs = scraper.scrape_zhilian(job_title, location)
            self.update_status(f"从智联招聘找到 {len(zhilian_jobs)} 个职位")
            all_jobs.extend(zhilian_jobs)
        
        # 显示总结果
        self.update_status(f"总共找到 {len(all_jobs)} 个职位")
        
        # 处理并保存数据
        if all_jobs:
            # 创建输出目录
            output_dir = self.output_dir_var.get()
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # 保存设置
            config.SAVE_AS_CSV = self.csv_var.get()
            config.SAVE_AS_EXCEL = self.excel_var.get()
            config.OUTPUT_DIR = output_dir
            
            # 处理和保存数据
            self.update_status("正在处理和保存数据...")
            output_file = process_and_save_data(all_jobs)
            self.update_status(f"数据已保存到: {output_file}")
            
            # 显示成功消息
            messagebox.showinfo("完成", f"已完成搜索并找到 {len(all_jobs)} 个职位。\n数据已保存到: {output_file}")
            
            # 询问是否打开输出目录
            if messagebox.askyesno("打开文件夹", "是否打开输出文件夹?"):
                os.startfile(os.path.abspath(output_dir))
        else:
            self.update_status("未找到符合条件的职位")
            messagebox.showinfo("结果", "未找到符合条件的职位。")
        
        # 恢复界面状态
        self.start_btn.config(state=tk.NORMAL)
        self.progress.stop()
    
    def start_scraping(self):
        """开始爬取数据"""
        # 禁用开始按钮
        self.start_btn.config(state=tk.DISABLED)
        
        # 启动进度条
        self.progress.start()
        
        # 创建线程执行爬虫
        threading.Thread(target=self.scrape_jobs, daemon=True).start()
    
    def on_close(self):
        """关闭窗口时的操作"""
        if messagebox.askokcancel("退出", "确定要退出程序吗?"):
            self.root.destroy()

def main():
    """主函数"""
    root = tk.Tk()
    app = JobScraperGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 