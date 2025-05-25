import pandas as pd
import os
from datetime import datetime

def process_and_save_data(jobs):
    """Process job data and save to CSV file"""
    if not jobs:
        return None
        
    # Convert to DataFrame
    df = pd.DataFrame(jobs)
    
    # Create output directory if it doesn't exist
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(output_dir, f"job_listings_{timestamp}.csv")
    
    # Save to CSV
    df.to_csv(filename, index=False, encoding='utf-8')
    
    # Also save to Excel if many records (more convenient for viewing)
    if len(df) > 5:
        excel_file = os.path.join(output_dir, f"job_listings_{timestamp}.xlsx")
        df.to_excel(excel_file, index=False, engine='openpyxl')
        print(f"Data also saved to Excel: {excel_file}")
    
    # Print summary statistics
    print("\nJob Summary:")
    print(f"- Total jobs found: {len(df)}")
    
    if 'source' in df.columns:
        print("\nJobs by Source:")
        source_counts = df['source'].value_counts()
        for source, count in source_counts.items():
            print(f"- {source}: {count}")
    
    if 'title' in df.columns:
        print("\nTop Job Titles:")
        title_counts = df['title'].value_counts().head(5)
        for title, count in title_counts.items():
            print(f"- {title}: {count}")
    
    return filename 