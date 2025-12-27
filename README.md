# Web Image Scraper 🖼️

A powerful Python tool for scraping and downloading images from dynamic websites using Selenium and BeautifulSoup.

## Features

- 🚀 **Dynamic Content Support**: Uses Selenium to handle JavaScript-rendered content
- 🔍 **Smart Scrolling**: Automatically scrolls to load lazy-loaded images
- 🎯 **Domain Filtering**: Filter images by specific domains
- 💾 **CSV Export**: Save image URLs to CSV for later use
- 🔒 **Safe Downloads**: Validates and converts images before saving
- 🎨 **Clean Code**: Object-oriented design with type hints
- ⚡ **CLI Support**: Easy command-line interface

## Installation

### Prerequisites

- Python 3.7+
- Chrome browser installed
- ChromeDriver (automatically managed by Selenium 4+)

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python web_scraper.py "https://example.com/products"
```

### Advanced Options

```bash
# Save to custom folder
python web_scraper.py "https://example.com" -o my_images

# Filter by domain
python web_scraper.py "https://example.com" -d "cdn.example.com"

# Show browser window (disable headless mode)
python web_scraper.py "https://example.com" --no-headless

# Don't save URLs to CSV
python web_scraper.py "https://example.com" --no-csv
```

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `url` | Target URL to scrape (required) | - |
| `-o`, `--output` | Output folder for images | `images` |
| `-d`, `--domain` | Filter images by domain | None |
| `--no-headless` | Show browser window | False |
| `--no-csv` | Skip CSV export | False |

## Usage as a Library

You can also use the scraper in your Python code:

```python
from web_scraper import WebImageScraper

# Initialize scraper
scraper = WebImageScraper(
    url="https://example.com",
    output_folder="downloads",
    headless=True
)

# Run scraping
scraper.scrape(domain_filter="cdn.example.com")
```

## How It Works

1. **Load Page**: Selenium opens the target URL in Chrome
2. **Scroll**: Automatically scrolls to trigger lazy-loaded content
3. **Parse HTML**: BeautifulSoup extracts all image URLs
4. **Filter**: Optionally filters by domain
5. **Download**: Downloads each image with proper error handling
6. **Save**: Stores images with unique hash-based filenames

## Output

- **Images**: Saved as PNG files in the output folder
- **CSV File**: `image_links.csv` with all discovered URLs
- **Filenames**: 10-character SHA1 hash + `.png` extension

## Requirements

See `requirements.txt` for the complete list:

```
selenium>=4.0.0
beautifulsoup4>=4.11.0
requests>=2.28.0
pandas>=1.5.0
Pillow>=9.0.0
```

## Troubleshooting

### ChromeDriver Issues

If you encounter ChromeDriver errors, ensure:
- Chrome browser is installed
- Selenium 4+ is installed (auto-manages ChromeDriver)
- Or manually install ChromeDriver matching your Chrome version

### No Images Found

- Verify the URL is accessible
- Check if a domain filter is too restrictive
- Try running without headless mode to see the page
- The website might block automated access

### Memory Issues

For websites with many images:
- Process in batches
- Reduce scroll iterations in the code
- Use domain filtering to limit results

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Disclaimer

This tool is for educational purposes. Always respect websites' `robots.txt` files and terms of service. Be responsible and don't overload servers with requests.

## Author

Created for web scraping automation tasks.

---

⭐ If you find this useful, please star the repository!