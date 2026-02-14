#!/usr/bin/env python3
"""
Analyze thematic narrative overlaps across all ATIP department narratives.
Extracts themes from each narrative markdown file and identifies cross-department overlaps.
"""

import os
import re
import json
from collections import defaultdict
from pathlib import Path

NARRATIVES_DIR = Path(__file__).parent / "narratives"


def extract_themes_from_narrative(filepath):
    """Extract numbered themes from a narrative markdown file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Get organization name from the H1 title
    org_match = re.search(r'^# (.+?) — ATIP Summaries Narrative', content, re.MULTILINE)
    org_name = org_match.group(1) if org_match else filepath.stem.replace('_narrative', '').replace('_', ' ')
    
    # Extract each theme heading:
    # Format: ### 1. Theme Name — **X unique requests** (Y%)
    # or:     ### 1. Theme Name — **X unique request** (Y%)
    themes = []
    theme_pattern = re.compile(
        r'^### \d+\.\s+(.+?)\s+—\s+\*\*(\d+)\s+unique requests?\*\*\s+\(([0-9.]+)%\)',
        re.MULTILINE
    )
    
    for match in theme_pattern.finditer(content):
        raw_theme = match.group(1).strip()
        count = int(match.group(2))
        pct = float(match.group(3))
        
        themes.append({
            'raw_name': raw_theme,
            'count': count,
            'percentage': pct
        })
    
    return org_name, themes


def main():
    # Collect all themes from all narratives
    all_org_themes = {}
    theme_to_orgs = defaultdict(list)  # theme_name -> [(org, count, pct)]
    
    narrative_files = sorted(NARRATIVES_DIR.glob('*_narrative.md'))
    
    print(f"Found {len(narrative_files)} narrative files\n")
    
    orgs_with_themes = 0
    orgs_without_themes = 0
    
    for filepath in narrative_files:
        org_name, themes = extract_themes_from_narrative(filepath)
        
        if not themes:
            orgs_without_themes += 1
            continue
        
        orgs_with_themes += 1
        all_org_themes[org_name] = themes
        
        for theme in themes:
            theme_to_orgs[theme['raw_name']].append({
                'organization': org_name,
                'request_count': theme['count'],
                'percentage': theme['percentage']
            })
    
    print(f"Organizations with themes: {orgs_with_themes}")
    print(f"Organizations without themes: {orgs_without_themes}")
    print(f"Unique theme labels found: {len(theme_to_orgs)}")
    print()
    
    # Sort themes by number of departments that share them
    sorted_themes = sorted(
        theme_to_orgs.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )
    
    # Print overlap summary
    print("=" * 110)
    print("CROSS-DEPARTMENT THEMATIC OVERLAP ANALYSIS")
    print("=" * 110)
    print()
    print(f"{'Theme':<50} | {'# Depts':>8} | {'Total Requests':>15} | {'Top Department':<35}")
    print("-" * 115)
    
    overlap_data = []
    for theme_name, entries in sorted_themes:
        total_requests = sum(e['request_count'] for e in entries)
        top_dept = max(entries, key=lambda x: x['request_count'])
        
        print(f"{theme_name:<50} | {len(entries):>8} | {total_requests:>15,} | {top_dept['organization'][:35]}")
        
        overlap_data.append({
            'theme': theme_name,
            'num_departments': len(entries),
            'total_requests': total_requests,
            'departments': sorted(entries, key=lambda x: x['request_count'], reverse=True)
        })
    
    print()
    
    # Detailed breakdown for top overlapping themes
    print("=" * 110)
    print("DETAILED BREAKDOWN — Top Overlapping Themes (5+ departments)")
    print("=" * 110)
    
    for item in overlap_data:
        if item['num_departments'] < 5:
            continue
        
        print(f"\n{'─' * 110}")
        print(f"### {item['theme']} — {item['num_departments']} departments, {item['total_requests']:,} total requests")
        print(f"{'─' * 110}")
        print()
        print(f"  {'#':>3}  {'Department':<58} | {'Requests':>10} | {'% of Dept':>9}")
        print(f"  {'':>3}  {'':<58}{'':>1}{'':>10}{'':>1}{'':>9}")
        
        for i, entry in enumerate(item['departments'], 1):
            print(f"  {i:>3}. {entry['organization']:<58} | {entry['request_count']:>10,} | {entry['percentage']:>8.1f}%")
        
        print()
    
    # Find themes unique to a single department (no overlap)
    unique_themes = [item for item in overlap_data if item['num_departments'] == 1]
    if unique_themes:
        print(f"\n{'=' * 110}")
        print(f"THEMES UNIQUE TO A SINGLE DEPARTMENT ({len(unique_themes)} themes)")
        print(f"{'=' * 110}\n")
        for item in unique_themes:
            entry = item['departments'][0]
            print(f"  {item['theme']:<50} — {entry['organization']} ({entry['request_count']:,} requests)")
    
    # Save structured data to JSON
    output = {
        'summary': {
            'total_organizations': orgs_with_themes,
            'unique_theme_labels': len(theme_to_orgs),
            'themes_shared_by_5plus': sum(1 for item in overlap_data if item['num_departments'] >= 5),
            'themes_shared_by_3plus': sum(1 for item in overlap_data if item['num_departments'] >= 3),
            'themes_unique_to_one_dept': len(unique_themes),
        },
        'overlaps': overlap_data
    }
    
    output_path = Path(__file__).parent / 'theme_overlap_analysis.json'
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    print(f"\nStructured data saved to: {output_path}")


if __name__ == '__main__':
    main()
