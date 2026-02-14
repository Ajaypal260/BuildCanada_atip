import csv
import pandas as pd
import re

file_path = '/Users/ajaypal/AntigravityProjects/BuildCanada_atip/organization_exports_filtered/Federal_Economic_Development_Agency_for_Southern_Ontario.csv'

def analyze():
    try:
        # Load the CSV
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # Basic cleanup
    if 'request_number' not in df.columns:
        print("Error: 'request_number' column not found.")
        return

    total_rows = len(df)
    unique_requests = df['request_number'].nunique()
    
    # Multi-part requests
    counts = df['request_number'].value_counts()
    multi_part_count = (counts > 1).sum()
    multi_part_rate = (multi_part_count / unique_requests) * 100 if unique_requests > 0 else 0
    
    # Total pages
    if 'page_count' in df.columns:
        df['page_count'] = df['page_count'].astype(str).str.replace(',', '')
        df['page_count'] = pd.to_numeric(df['page_count'], errors='coerce').fillna(0)
        total_pages = int(df['page_count'].sum())
    else:
        total_pages = 0
    
    avg_pages = total_pages / unique_requests if unique_requests > 0 else 0
    
    # Year distribution (unique requests)
    unique_df = df.drop_duplicates(subset=['request_number'])
    year_dist = unique_df['year'].value_counts().sort_index().to_dict()
    
    # Disposition breakdown
    if 'disposition' in unique_df.columns:
        disp_dist = unique_df['disposition'].value_counts().to_dict()
    else:
        disp_dist = {}
    
    # Empty summaries
    def is_empty(s):
        s_str = str(s).strip()
        if pd.isna(s) or s_str == "" or s_str.lower() in ["none", "nan", "null"]:
            return True
        # Check if summary is just a request number
        if re.match(r'^A-\d{4}-\d+$', s_str):
            return True
        # Check for non-descriptive phrases
        if "record_number" in s_str.lower() or "summary not provided" in s_str.lower():
            return True
        return False

    empty_count = unique_df['summary'].apply(is_empty).sum()
    
    print(f"Total rows: {total_rows}")
    print(f"Unique requests: {unique_requests}")
    print(f"Multi-part requests: {multi_part_count} ({multi_part_rate:.1f}%)")
    print(f"Total pages: {total_pages}")
    print(f"Avg pages: {avg_pages:.0f}")
    print(f"Empty summaries: {empty_count}")
    print("\nYear Distribution:")
    for y, c in year_dist.items():
        print(f"{y}: {c}")
    print("\nDisposition Breakdown:")
    for d, c in disp_dist.items():
        print(f"{d}: {c}")

    print("\nSample Summaries for Theme Research:")
    for s in unique_df['summary'].head(300):
        print(f"- {s}")

if __name__ == "__main__":
    analyze()
