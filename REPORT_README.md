# Link Checker Report Generator

A comprehensive reporting tool for the link checker that generates multiple report formats (JSON, CSV, HTML, Markdown).

## Features

✨ **Multiple Report Formats:**
- **JSON** - Detailed structured data with all results
- **CSV** - Broken links list for easy spreadsheet analysis
- **HTML** - Beautiful interactive web report
- **Markdown** - GitHub-friendly documentation format

📊 **Comprehensive Statistics:**
- Overall summary across all scanned pages
- Individual page statistics
- Success rates and broken link counts
- Detailed error messages for each broken link

🎨 **Professional HTML Reports:**
- Responsive design
- Color-coded status indicators
- Summary dashboard with key metrics
- Detailed breakdowns per page

## Installation

```bash
# Install dependencies
pip install requests beautifulsoup4
```

## Usage

### Basic Usage

Scan URLs and generate all report formats:

```bash
# Single URL
python generate_report.py https://example.com

# Multiple URLs
python generate_report.py https://example.com https://another-site.com

# From file
python generate_report.py -f sample_urls.txt
```

### Generate Specific Report Format

```bash
# Only HTML report
python generate_report.py -f sample_urls.txt --format html

# Only CSV report
python generate_report.py -f sample_urls.txt --format csv

# Only Markdown report
python generate_report.py -f sample_urls.txt --format md

# Only JSON report
python generate_report.py -f sample_urls.txt --format json
```

### Custom Options

```bash
# Custom output directory
python generate_report.py -f sample_urls.txt -o my_reports

# Custom timeout and delay
python generate_report.py -f sample_urls.txt -t 15 -d 1

# Complete example
python generate_report.py -f sample_urls.txt -o reports -t 15 -d 1 --format all
```

## Command Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--file` | `-f` | File containing URLs (one per line) | - |
| `--timeout` | `-t` | Request timeout in seconds | 10 |
| `--delay` | `-d` | Delay between requests in seconds | 0.5 |
| `--output` | `-o` | Output directory for reports | reports |
| `--format` | - | Report format: all, json, csv, html, md | all |

## Output Files

All reports are timestamped to avoid overwriting:

```
reports/
├── link_check_report_20231222_143050.json    # Detailed JSON data
├── broken_links_20231222_143050.csv          # CSV list of broken links
├── link_check_report_20231222_143050.md      # Markdown report
└── link_check_report_20231222_143050.html    # HTML report
```

## Report Formats

### 1. JSON Report

Contains complete structured data:
```json
{
  "summary": {
    "timestamp": "2023-12-22T14:30:50.123456",
    "total_pages_scanned": 57,
    "total_links_found": 1250,
    "total_accessible": 1230,
    "total_broken": 20,
    "pages_with_broken_links": 5,
    "pages_all_links_ok": 52,
    "success_rate": 98.4
  },
  "detailed_results": [...]
}
```

### 2. CSV Report

Simple spreadsheet format with broken links:
```csv
Source URL,Broken Link,Error,Status Code
https://example.com,https://example.com/broken,HTTP 404,404
```

### 3. Markdown Report

GitHub-friendly documentation:
```markdown
# Link Checker Report

**Generated:** 2023-12-22T14:30:50

## Overall Summary
- **Total Pages Scanned:** 57
- **Total Links Found:** 1250
- **Accessible Links:** 1230 (98.4%)
...
```

### 4. HTML Report

Professional web-based report with:
- Summary dashboard with key metrics
- Color-coded status indicators
- Responsive grid layout
- Detailed breakdowns per page
- Easy-to-read formatting

## Example Workflow

```bash
# 1. Scan all URLs from sample file
python generate_report.py -f sample_urls.txt

# 2. Open HTML report in browser
open reports/link_check_report_*.html

# 3. Import CSV into spreadsheet for analysis
# 4. Share Markdown report in documentation
# 5. Use JSON for automated processing
```

## Tips

1. **Use the HTML report** for quick visual overview and presentations
2. **Use the CSV report** for tracking broken links in spreadsheets
3. **Use the Markdown report** for documentation and GitHub
4. **Use the JSON report** for automated processing and integrations

## Sample Output Structure

```
Starting link check scan for 57 URL(s)...
================================================================================

################################################################################
# Processing URL 1 of 57
################################################################################

================================================================================
Scanning: https://dev.studypug.com/ca/ca-ela-grade-1/
================================================================================

Extracting links...
Found 25 unique links

Checking link accessibility...
[1/25 - 4.0%] Checking: https://dev.studypug.com/about... ✓ (200)
...

================================================================================
SUMMARY
================================================================================
Total links found: 25
✓ Accessible links: 25 (100.0%)
✗ Broken links: 0 (0.0%)

================================================================================
Generating reports...
================================================================================

✓ JSON report saved: reports/link_check_report_20231222_143050.json
✓ CSV report saved: reports/broken_links_20231222_143050.csv
✓ Markdown report saved: reports/link_check_report_20231222_143050.md
✓ HTML report saved: reports/link_check_report_20231222_143050.html

================================================================================
✓ All reports generated successfully!
================================================================================
```

## Advanced Usage

### Process Large URL Lists

For large lists, increase delay to be respectful to servers:

```bash
python generate_report.py -f large_url_list.txt -d 2 -t 20
```

### Quick Check (HTML only)

For quick visual checks, generate only HTML:

```bash
python generate_report.py -f urls.txt --format html && open reports/link_check_report_*.html
```

### CI/CD Integration

Use in automated pipelines:

```bash
# Generate JSON report for automated processing
python generate_report.py -f production_urls.txt --format json

# Parse JSON and fail build if broken links > threshold
python check_broken_threshold.py reports/link_check_report_*.json --max-broken 10
```

## Troubleshooting

**Issue:** Import error for `link_checker`
- **Solution:** Ensure `link_checker.py` is in the same directory

**Issue:** Permission denied when saving reports
- **Solution:** Check write permissions in output directory

**Issue:** Timeout errors
- **Solution:** Increase timeout with `-t 20` or higher

**Issue:** Server rate limiting
- **Solution:** Increase delay with `-d 2` or higher
