# Link Checker Script

A Python script to scan URLs and check if all the links on those pages are accessible.

## Requirements

Install the required dependencies:

```bash
pip install requests beautifulsoup4 --break-system-packages
```

## Usage

### Basic Usage

Scan a single URL:
```bash
python link_checker.py https://example.com
```

Scan multiple URLs:
```bash
python link_checker.py https://example.com https://another-site.com
```

### Scan URLs from a File

Create a text file with one URL per line (e.g., `urls.txt`):
```
https://example.com
https://another-site.com
https://third-site.com
```

Then run:
```bash
python link_checker.py -f urls.txt
```

### Options

- `-t, --timeout` - Set request timeout in seconds (default: 10)
- `-d, --delay` - Set delay between requests in seconds (default: 0.5)
- `-f, --file` - Read URLs from a file (one per line)

### Examples

```bash
# Scan a specific URL
python link_checker.py https://dev.studypug.com/students/ca/

# Scan multiple URLs from a file
python link_checker.py -f urls.txt

# Custom timeout and delay
python link_checker.py https://example.com -t 15 -d 1

# Scan multiple URLs
python link_checker.py -f urls.txt
```

## Features

- ✓ Extracts all HTTP/HTTPS links from web pages
- ✓ Converts relative URLs to absolute URLs
- ✓ Checks accessibility of each link
- ✓ Reports HTTP status codes
- ✓ Real-time progress tracking with percentage completion
- ✓ Shows which URL is being processed (X of Y)
- ✓ Identifies broken links with error messages
- ✓ Provides summary statistics
- ✓ Configurable timeouts and delays
- ✓ Supports multiple URLs in one run

## Output

The script provides:
1. **URL counter** - Shows which URL is being processed (e.g., "Processing URL 3 of 57")
2. **Link extraction** - Shows how many unique links were found
3. **Real-time progress** - Shows percentage complete and status for each link checked
4. **Summary report** - Total, accessible, and broken link counts with percentages
5. **Broken links list** - Detailed list of all broken links with error messages

## Example Output

```
################################################################################
# Processing URL 1 of 57
################################################################################

================================================================================
Scanning: https://dev.studypug.com/students/ca/
================================================================================

Extracting links...
Found 25 unique links

Checking link accessibility...
[1/25 - 4.0%] Checking: https://dev.studypug.com/about... ✓ (200)
[2/25 - 8.0%] Checking: https://dev.studypug.com/contact... ✓ (200)
[3/25 - 12.0%] Checking: https://dev.studypug.com/broken... ✗ (HTTP 404)
...
[25/25 - 100.0%] Checking: https://dev.studypug.com/footer... ✓ (200)

================================================================================
SUMMARY
================================================================================
Total links found: 25
✓ Accessible links: 23 (92.0%)
✗ Broken links: 2 (8.0%)

================================================================================
BROKEN LINKS:
================================================================================
✗ https://dev.studypug.com/broken-page
  Error: HTTP 404

✗ https://old-domain.com/page
  Error: Connection timeout

================================================================================
Scan complete!
================================================================================
```

## Notes

- The script adds a delay between requests (default 0.5s) to avoid overwhelming servers
- HEAD requests are tried first for efficiency, falling back to GET if needed
- Only HTTP and HTTPS links are checked (skips mailto:, javascript:, etc.)
- Relative URLs are automatically converted to absolute URLs
