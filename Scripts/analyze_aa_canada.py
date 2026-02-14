import csv
import pandas as pd
import re
from collections import Counter

file_path = '/Users/ajaypal/AntigravityProjects/BuildCanada_atip/organization_exports_filtered/Agriculture_and_Agri-Food_Canada.csv'

def analyze():
    df = pd.read_csv(file_path)
    total_rows = len(df)
    
    # Deduplicate by request_number
    # We want to keep the "main" info but since summary/year/etc should be same for parts, 
    # we take the first occurrence or aggregate pages.
    
    # Actually, for metrics like pages, we should SUM them if they are parts.
    # The example says "multi-part heavy".
    
    unique_requests = df['request_number'].nunique()
    
    # Multi-part requests
    counts = df['request_number'].value_counts()
    multi_part_count = (counts > 1).sum()
    multi_part_rate = (multi_part_count / unique_requests) * 100 if unique_requests > 0 else 0
    
    # Total pages
    # We should handle missing page_count
    df['page_count'] = pd.to_numeric(df['page_count'], errors='coerce').fillna(0)
    total_pages = df['page_count'].sum()
    avg_pages = total_pages / unique_requests if unique_requests > 0 else 0
    
    # Year distribution (unique requests)
    # Get first occurrence of each request_number to count year
    unique_df = df.drop_duplicates(subset=['request_number'])
    year_dist = unique_df['year'].value_counts().sort_index().to_dict()
    
    # Disposition breakdown
    disp_dist = unique_df['disposition'].value_counts().to_dict()
    
    # Empty summaries
    # Instruction: "how many summary's in cells do not have any information or or description saying what the record_number"
    # This might mean summaries that are null, empty string, or literally contain "record_number" or placeholder text.
    
    def is_empty(s):
        if pd.isna(s) or str(s).strip() == "":
            return True
        if "what the record_number" in str(s).lower():
            return True
        # Check for other placeholders
        if re.match(r'^A-\d{4}-\d+$', str(s).strip()): # Just the request number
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

    # For thematic narrative, let's look at some unique summaries
    print("\nSample Summaries for Theme Research:")
    for s in unique_df['summary'].head(50):
        print(f"- {s}")

if __name__ == "__main__":
    analyze()
