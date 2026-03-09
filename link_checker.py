#!/usr/bin/env python3
"""
Link Checker Script
Scans URLs and checks if all links on the pages are accessible.
"""

import requests
import sys
import argparse
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from collections import defaultdict
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

class LinkChecker:
    def __init__(self, timeout=10, delay=0.0, workers=10):
        self.timeout = timeout
        self.delay = delay
        self.workers = workers
        self._session_local = threading.local()
        self._base_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    @property
    def session(self):
        if not hasattr(self._session_local, 'session'):
            s = requests.Session()
            s.headers.update(self._base_headers)
            self._session_local.session = s
        return self._session_local.session
        
    def extract_links(self, url):
        """Extract all links from a given URL"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            links = set()
            
            # Find all anchor tags with href attribute
            for link in soup.find_all('a', href=True):
                href = link['href']
                # Convert relative URLs to absolute
                absolute_url = urljoin(url, href)
                # Only include http/https links
                if absolute_url.startswith(('http://', 'https://')):
                    links.add(absolute_url)
            
            return links, None
        except requests.exceptions.RequestException as e:
            return None, str(e)
    
    def check_link(self, url):
        """Check if a link is accessible"""
        try:
            response = self.session.head(url, timeout=self.timeout, allow_redirects=True)
            # If HEAD doesn't work, try GET
            if response.status_code >= 400:
                response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            
            return {
                'url': url,
                'status_code': response.status_code,
                'accessible': response.status_code < 400,
                'error': None
            }
        except requests.exceptions.Timeout:
            return {
                'url': url,
                'status_code': None,
                'accessible': False,
                'error': 'Timeout'
            }
        except requests.exceptions.RequestException as e:
            return {
                'url': url,
                'status_code': None,
                'accessible': False,
                'error': str(e)
            }
    
    def scan_url(self, url):
        """Scan a URL and check all its links"""
        print(f"\n{'='*80}")
        print(f"Scanning: {url}")
        print(f"{'='*80}\n")
        
        # Extract links from the page
        print("Extracting links...")
        links, error = self.extract_links(url)
        
        if error:
            print(f"❌ Error extracting links: {error}")
            return None
        
        print(f"Found {len(links)} unique links\n")
        
        if len(links) == 0:
            print("No links found on this page.")
            return {'total': 0, 'accessible': 0, 'broken': 0, 'results': []}
        
        # Check each link concurrently
        print(f"Checking link accessibility ({self.workers} workers)...")
        results = [None] * len(links)
        accessible_count = 0
        broken_count = 0
        links_list = list(links)
        completed = 0
        print_lock = threading.Lock()

        def check_with_delay(idx, link):
            if self.delay > 0:
                time.sleep(self.delay)
            return idx, self.check_link(link)

        with ThreadPoolExecutor(max_workers=self.workers) as executor:
            futures = {executor.submit(check_with_delay, i, link): i for i, link in enumerate(links_list)}
            for future in as_completed(futures):
                idx, result = future.result()
                results[idx] = result
                completed += 1
                progress = (completed / len(links_list)) * 100
                with print_lock:
                    if result['accessible']:
                        print(f"[{completed}/{len(links_list)} - {progress:.1f}%] ✓ ({result['status_code']}) {links_list[idx][:60]}")
                    else:
                        error_msg = result['error'] or f"HTTP {result['status_code']}"
                        print(f"[{completed}/{len(links_list)} - {progress:.1f}%] ✗ ({error_msg}) {links_list[idx][:60]}")

        accessible_count = sum(1 for r in results if r['accessible'])
        broken_count = sum(1 for r in results if not r['accessible'])
        
        return {
            'source_url': url,
            'total': len(links),
            'accessible': accessible_count,
            'broken': broken_count,
            'results': results
        }
    
    def print_summary(self, scan_result):
        """Print a summary of the scan results"""
        if not scan_result:
            return
        
        print(f"\n{'='*80}")
        print("SUMMARY")
        print(f"{'='*80}")
        print(f"Total links found: {scan_result['total']}")
        
        # Handle case when no links are found
        if scan_result['total'] == 0:
            print("No links to check on this page.")
            return
        
        print(f"✓ Accessible links: {scan_result['accessible']} "
              f"({scan_result['accessible']/scan_result['total']*100:.1f}%)")
        print(f"✗ Broken links: {scan_result['broken']} "
              f"({scan_result['broken']/scan_result['total']*100:.1f}%)")
        
        # Show broken links
        if scan_result['broken'] > 0:
            print(f"\n{'='*80}")
            print("BROKEN LINKS:")
            print(f"{'='*80}")
            for result in scan_result['results']:
                if not result['accessible']:
                    error_msg = result['error'] or f"HTTP {result['status_code']}"
                    print(f"✗ {result['url']}")
                    print(f"  Error: {error_msg}\n")

def main():
    parser = argparse.ArgumentParser(
        description='Scan URLs and check if all links are accessible',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://dev.studypug.com/students/ca/
  %(prog)s https://example.com https://another-site.com
  %(prog)s -f urls.txt
  %(prog)s https://example.com -t 15 -d 1
        """
    )
    
    parser.add_argument('urls', nargs='*', help='URLs to scan')
    parser.add_argument('-f', '--file', help='File containing URLs (one per line)')
    parser.add_argument('-t', '--timeout', type=int, default=10,
                       help='Request timeout in seconds (default: 10)')
    parser.add_argument('-d', '--delay', type=float, default=0.0,
                       help='Delay between requests in seconds (default: 0)')
    parser.add_argument('-w', '--workers', type=int, default=10,
                       help='Number of concurrent workers (default: 10)')

    args = parser.parse_args()
    
    # Collect URLs from arguments and/or file
    urls = list(args.urls) if args.urls else []
    
    if args.file:
        try:
            with open(args.file, 'r') as f:
                urls.extend([line.strip() for line in f if line.strip()])
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found")
            sys.exit(1)
    
    if not urls:
        parser.print_help()
        sys.exit(1)
    
    # Create checker and scan URLs
    checker = LinkChecker(timeout=args.timeout, delay=args.delay, workers=args.workers)
    
    total_urls = len(urls)
    for idx, url in enumerate(urls, 1):
        if total_urls > 1:
            print(f"\n{'#'*80}")
            print(f"# Processing URL {idx} of {total_urls}")
            print(f"{'#'*80}")
        
        result = checker.scan_url(url)
        if result:
            checker.print_summary(result)
    
    print(f"\n{'='*80}")
    print("Scan complete!")
    print(f"{'='*80}\n")

if __name__ == '__main__':
    main()
