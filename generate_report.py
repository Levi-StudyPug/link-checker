#!/usr/bin/env python3
"""
Link Checker Report Generator
Runs link checker and generates formatted reports (JSON, CSV, HTML, Markdown)
"""

import json
import csv
import sys
import argparse
from datetime import datetime
from pathlib import Path
from link_checker import LinkChecker

class ReportGenerator:
    def __init__(self, checker):
        self.checker = checker
        self.all_results = []
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def scan_urls(self, urls):
        """Scan all URLs and collect results"""
        total_urls = len(urls)
        
        for idx, url in enumerate(urls, 1):
            print(f"\n{'#'*80}")
            print(f"# Processing URL {idx} of {total_urls}")
            print(f"{'#'*80}")
            
            result = self.checker.scan_url(url)
            if result:
                self.all_results.append(result)
                self.checker.print_summary(result)
        
        return self.all_results
    
    def generate_summary_stats(self):
        """Generate overall summary statistics"""
        if not self.all_results:
            return None
        
        total_pages = len(self.all_results)
        total_links = sum(r['total'] for r in self.all_results)
        total_accessible = sum(r['accessible'] for r in self.all_results)
        total_broken = sum(r['broken'] for r in self.all_results)
        
        pages_with_broken_links = sum(1 for r in self.all_results if r['broken'] > 0)
        pages_all_links_ok = total_pages - pages_with_broken_links
        
        return {
            'timestamp': datetime.now().isoformat(),
            'total_pages_scanned': total_pages,
            'total_links_found': total_links,
            'total_accessible': total_accessible,
            'total_broken': total_broken,
            'pages_with_broken_links': pages_with_broken_links,
            'pages_all_links_ok': pages_all_links_ok,
            'success_rate': (total_accessible / total_links * 100) if total_links > 0 else 0
        }
    
    def save_json_report(self, output_dir='reports'):
        """Save detailed JSON report"""
        Path(output_dir).mkdir(exist_ok=True)
        
        report = {
            'summary': self.generate_summary_stats(),
            'detailed_results': self.all_results
        }
        
        filename = f"{output_dir}/link_check_report_{self.timestamp}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"✓ JSON report saved: {filename}")
        return filename
    
    def save_csv_report(self, output_dir='reports'):
        """Save CSV report with all broken links"""
        Path(output_dir).mkdir(exist_ok=True)
        
        filename = f"{output_dir}/broken_links_{self.timestamp}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Source URL', 'Broken Link', 'Error', 'Status Code'])
            
            for result in self.all_results:
                source_url = result.get('source_url', 'N/A')
                for link_result in result['results']:
                    if not link_result['accessible']:
                        writer.writerow([
                            source_url,
                            link_result['url'],
                            link_result['error'] or 'N/A',
                            link_result['status_code'] or 'N/A'
                        ])
        
        print(f"✓ CSV report saved: {filename}")
        return filename
    
    def save_markdown_report(self, output_dir='reports'):
        """Save Markdown report"""
        Path(output_dir).mkdir(exist_ok=True)
        
        filename = f"{output_dir}/link_check_report_{self.timestamp}.md"
        stats = self.generate_summary_stats()
        
        with open(filename, 'w', encoding='utf-8') as f:
            # Header
            f.write("# Link Checker Report\n\n")
            f.write(f"**Generated:** {stats['timestamp']}\n\n")
            
            # Overall Summary
            f.write("## Overall Summary\n\n")
            f.write(f"- **Total Pages Scanned:** {stats['total_pages_scanned']}\n")
            f.write(f"- **Total Links Found:** {stats['total_links_found']}\n")
            f.write(f"- **Accessible Links:** {stats['total_accessible']} ({stats['success_rate']:.1f}%)\n")
            f.write(f"- **Broken Links:** {stats['total_broken']} ({100 - stats['success_rate']:.1f}%)\n")
            f.write(f"- **Pages with Broken Links:** {stats['pages_with_broken_links']}\n")
            f.write(f"- **Pages with All Links OK:** {stats['pages_all_links_ok']}\n\n")
            
            # Detailed Results by Page
            f.write("## Detailed Results by Page\n\n")
            
            for idx, result in enumerate(self.all_results, 1):
                f.write(f"### {idx}. {result.get('source_url', 'Unknown URL')}\n\n")
                f.write(f"- Total Links: {result['total']}\n")
                f.write(f"- Accessible: {result['accessible']}\n")
                f.write(f"- Broken: {result['broken']}\n")
                
                if result['total'] > 0:
                    success_rate = (result['accessible'] / result['total']) * 100
                    f.write(f"- Success Rate: {success_rate:.1f}%\n")
                
                # List broken links if any
                if result['broken'] > 0:
                    f.write("\n**Broken Links:**\n\n")
                    for link_result in result['results']:
                        if not link_result['accessible']:
                            error_msg = link_result['error'] or f"HTTP {link_result['status_code']}"
                            f.write(f"- ❌ `{link_result['url']}`\n")
                            f.write(f"  - Error: {error_msg}\n")
                else:
                    f.write("\n✅ All links are accessible!\n")
                
                f.write("\n")
        
        print(f"✓ Markdown report saved: {filename}")
        return filename
    
    def save_html_report(self, output_dir='reports'):
        """Save HTML report"""
        Path(output_dir).mkdir(exist_ok=True)
        
        filename = f"{output_dir}/link_check_report_{self.timestamp}.html"
        stats = self.generate_summary_stats()
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Link Checker Report - {stats['timestamp']}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            max-width: 1200px;
            margin: 40px auto;
            padding: 0 20px;
            color: #333;
            line-height: 1.6;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 40px;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 8px;
        }}
        h3 {{
            color: #555;
            margin-top: 25px;
        }}
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        .summary-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #3498db;
        }}
        .summary-card.success {{
            border-left-color: #27ae60;
        }}
        .summary-card.warning {{
            border-left-color: #f39c12;
        }}
        .summary-card.danger {{
            border-left-color: #e74c3c;
        }}
        .summary-card h4 {{
            margin: 0 0 10px 0;
            color: #555;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .summary-card .value {{
            font-size: 32px;
            font-weight: bold;
            color: #2c3e50;
        }}
        .page-result {{
            background: #fff;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .page-result.all-ok {{
            border-left: 4px solid #27ae60;
        }}
        .page-result.has-broken {{
            border-left: 4px solid #e74c3c;
        }}
        .page-url {{
            color: #3498db;
            word-break: break-all;
            font-weight: 500;
        }}
        .stats {{
            display: flex;
            gap: 30px;
            margin: 15px 0;
            font-size: 14px;
        }}
        .stat-item {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}
        .broken-links {{
            margin-top: 15px;
            background: #fff5f5;
            padding: 15px;
            border-radius: 4px;
        }}
        .broken-link {{
            margin: 10px 0;
            padding: 10px;
            background: white;
            border-left: 3px solid #e74c3c;
            border-radius: 4px;
        }}
        .broken-link-url {{
            color: #e74c3c;
            word-break: break-all;
            font-family: monospace;
            font-size: 13px;
        }}
        .error-msg {{
            color: #999;
            font-size: 12px;
            margin-top: 5px;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }}
        .badge.success {{
            background: #d4edda;
            color: #155724;
        }}
        .badge.danger {{
            background: #f8d7da;
            color: #721c24;
        }}
        .timestamp {{
            color: #7f8c8d;
            font-size: 14px;
        }}
        .success-rate {{
            font-size: 18px;
            font-weight: bold;
            color: #27ae60;
        }}
        .success-rate.low {{
            color: #e74c3c;
        }}
        .success-rate.medium {{
            color: #f39c12;
        }}
    </style>
</head>
<body>
    <h1>🔗 Link Checker Report</h1>
    <p class="timestamp">Generated: {stats['timestamp']}</p>
    
    <h2>📊 Overall Summary</h2>
    <div class="summary-grid">
        <div class="summary-card">
            <h4>Pages Scanned</h4>
            <div class="value">{stats['total_pages_scanned']}</div>
        </div>
        <div class="summary-card">
            <h4>Total Links</h4>
            <div class="value">{stats['total_links_found']}</div>
        </div>
        <div class="summary-card success">
            <h4>Accessible Links</h4>
            <div class="value">{stats['total_accessible']}</div>
        </div>
        <div class="summary-card danger">
            <h4>Broken Links</h4>
            <div class="value">{stats['total_broken']}</div>
        </div>
        <div class="summary-card success">
            <h4>Pages All OK</h4>
            <div class="value">{stats['pages_all_links_ok']}</div>
        </div>
        <div class="summary-card warning">
            <h4>Pages with Issues</h4>
            <div class="value">{stats['pages_with_broken_links']}</div>
        </div>
    </div>
    
    <div style="text-align: center; margin: 30px 0;">
        <span class="success-rate {'low' if stats['success_rate'] < 70 else 'medium' if stats['success_rate'] < 95 else ''}">
            Overall Success Rate: {stats['success_rate']:.1f}%
        </span>
    </div>
    
    <h2>📄 Detailed Results</h2>
"""
        
        # Add detailed results for each page
        for idx, result in enumerate(self.all_results, 1):
            has_broken = result['broken'] > 0
            success_rate = (result['accessible'] / result['total'] * 100) if result['total'] > 0 else 0
            
            html += f"""
    <div class="page-result {'has-broken' if has_broken else 'all-ok'}">
        <h3>{idx}. <span class="page-url">{result.get('source_url', 'Unknown URL')}</span></h3>
        <div class="stats">
            <div class="stat-item">
                <strong>Total Links:</strong> {result['total']}
            </div>
            <div class="stat-item">
                <strong>Accessible:</strong> <span style="color: #27ae60;">{result['accessible']}</span>
            </div>
            <div class="stat-item">
                <strong>Broken:</strong> <span style="color: #e74c3c;">{result['broken']}</span>
            </div>
            <div class="stat-item">
                <strong>Success Rate:</strong> {success_rate:.1f}%
            </div>
        </div>
"""
            
            if has_broken:
                html += """
        <div class="broken-links">
            <strong>❌ Broken Links:</strong>
"""
                for link_result in result['results']:
                    if not link_result['accessible']:
                        error_msg = link_result['error'] or f"HTTP {link_result['status_code']}"
                        html += f"""
            <div class="broken-link">
                <div class="broken-link-url">{link_result['url']}</div>
                <div class="error-msg">Error: {error_msg}</div>
            </div>
"""
                html += """
        </div>
"""
            else:
                html += """
        <div style="color: #27ae60; font-weight: 500;">
            ✅ All links are accessible!
        </div>
"""
            
            html += """
    </div>
"""
        
        html += """
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"✓ HTML report saved: {filename}")
        return filename

def main():
    parser = argparse.ArgumentParser(
        description='Run link checker and generate comprehensive reports',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('urls', nargs='*', help='URLs to scan')
    parser.add_argument('-f', '--file', help='File containing URLs (one per line)')
    parser.add_argument('-t', '--timeout', type=int, default=10,
                       help='Request timeout in seconds (default: 10)')
    parser.add_argument('-d', '--delay', type=float, default=0.0,
                       help='Delay between requests in seconds (default: 0)')
    parser.add_argument('-w', '--workers', type=int, default=10,
                       help='Number of concurrent workers (default: 10)')
    parser.add_argument('-o', '--output', default='reports',
                       help='Output directory for reports (default: reports)')
    parser.add_argument('--format', choices=['all', 'json', 'csv', 'html', 'md'], 
                       default='all', help='Report format (default: all)')
    
    args = parser.parse_args()
    
    # Collect URLs
    urls = list(args.urls) if args.urls else []
    
    if args.file:
        try:
            with open(args.file, 'r') as f:
                for line in f:
                    line = line.strip()
                    # Skip empty lines and comments
                    if line and not line.startswith('#'):
                        urls.append(line)
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found")
            sys.exit(1)
    
    if not urls:
        parser.print_help()
        sys.exit(1)
    
    # Create checker and report generator
    checker = LinkChecker(timeout=args.timeout, delay=args.delay, workers=args.workers)
    reporter = ReportGenerator(checker)
    
    # Scan URLs
    print(f"\n{'='*80}")
    print(f"Starting link check scan for {len(urls)} URL(s)...")
    print(f"{'='*80}\n")
    
    reporter.scan_urls(urls)
    
    # Generate reports
    print(f"\n{'='*80}")
    print("Generating reports...")
    print(f"{'='*80}\n")
    
    if args.format in ['all', 'json']:
        reporter.save_json_report(args.output)
    
    if args.format in ['all', 'csv']:
        reporter.save_csv_report(args.output)
    
    if args.format in ['all', 'md']:
        reporter.save_markdown_report(args.output)
    
    if args.format in ['all', 'html']:
        reporter.save_html_report(args.output)
    
    print(f"\n{'='*80}")
    print("✓ All reports generated successfully!")
    print(f"{'='*80}\n")

if __name__ == '__main__':
    main()
