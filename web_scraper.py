"""
Web Image Scraper
A general-purpose web scraping tool for downloading images from dynamic websites.
"""

import io
import pathlib
import hashlib
import argparse
from typing import List, Set
import pandas as pd
import requests
from bs4 import BeautifulSoup
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time


class WebImageScraper:
    """A class to scrape images from websites using Selenium and BeautifulSoup."""
    
    def __init__(self, url: str, output_folder: str = "images", headless: bool = True):
        """
        Initialize the scraper.
        
        Args:
            url: The target URL to scrape
            output_folder: Directory to save downloaded images
            headless: Run browser in headless mode (no GUI)
        """
        self.url = url
        self.output_folder = pathlib.Path(output_folder)
        self.headless = headless
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        
    def get_page_content(self) -> str:
        """
        Load page content using Selenium to handle dynamic content.
        
        Returns:
            HTML content of the page
        """
        chrome_options = Options()
        chrome_options.add_argument(f"user-agent={self.user_agent}")
        
        if self.headless:
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--disable-gpu")
        
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=chrome_options)
        
        try:
            driver.get(self.url)
            print("📜 Scrolling to load dynamic content...")
            
            # Scroll multiple times to load lazy-loaded images
            last_height = driver.execute_script("return document.body.scrollHeight")
            for i in range(5):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    print(f"✓ Scrolling completed after {i + 1} attempts")
                    break
                last_height = new_height
                
            page_content = driver.page_source
        finally:
            driver.quit()
            
        return page_content
    
    def parse_image_urls(self, content: str, domain_filter: str = None) -> List[str]:
        """
        Parse HTML content to extract image URLs.
        
        Args:
            content: HTML content to parse
            domain_filter: Optional domain to filter images (e.g., 'example.com')
            
        Returns:
            List of unique image URLs
        """
        soup = BeautifulSoup(content, 'html.parser')
        results: Set[str] = set()
        
        image_tags = soup.find_all('img', src=True)
        
        for img_tag in image_tags:
            image_url = img_tag.get('src')
            
            if image_url:
                # Handle relative URLs
                if image_url.startswith('//'):
                    image_url = 'https:' + image_url
                elif image_url.startswith('/'):
                    from urllib.parse import urljoin
                    image_url = urljoin(self.url, image_url)
                
                # Apply domain filter if specified
                if domain_filter:
                    if domain_filter in image_url:
                        clean_url = image_url.split('?')[0]
                        results.add(clean_url)
                else:
                    # Accept all valid image URLs
                    if image_url.startswith('http'):
                        clean_url = image_url.split('?')[0]
                        results.add(clean_url)
        
        return list(results)
    
    def save_urls_to_csv(self, image_urls: List[str], filename: str = "image_links.csv"):
        """
        Save image URLs to a CSV file.
        
        Args:
            image_urls: List of image URLs
            filename: Output CSV filename
        """
        df = pd.DataFrame({"image_url": image_urls})
        df.to_csv(filename, index=False, encoding="utf-8")
        print(f"✅ {len(image_urls)} URLs saved to {filename}")
    
    def download_image(self, image_url: str) -> bool:
        """
        Download and save an image.
        
        Args:
            image_url: URL of the image to download
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.get(
                image_url,
                headers={"User-Agent": self.user_agent},
                timeout=10
            )
            response.raise_for_status()
            
            image_content = response.content
            image_file = io.BytesIO(image_content)
            
            image = Image.open(image_file).convert("RGB")
            
            # Generate unique filename using hash
            filename = hashlib.sha1(image_content).hexdigest()[:10] + ".png"
            file_path = self.output_folder / filename
            
            image.save(file_path, "PNG", optimize=True)
            print(f"🖼️  Saved: {filename}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Download error for {image_url}: {e}")
            return False
        except Exception as e:
            print(f"❌ Processing error for {image_url}: {e}")
            return False
    
    def scrape(self, domain_filter: str = None, save_csv: bool = True):
        """
        Execute the complete scraping process.
        
        Args:
            domain_filter: Optional domain to filter images
            save_csv: Whether to save URLs to CSV
        """
        # Create output directory
        self.output_folder.mkdir(parents=True, exist_ok=True)
        print(f"📁 Output directory: {self.output_folder.resolve()}")
        
        # Get page content
        print("🌐 Loading page content...")
        content = self.get_page_content()
        
        # Parse image URLs
        print("🔎 Extracting image URLs...")
        image_urls = self.parse_image_urls(content, domain_filter)
        
        if not image_urls:
            print("❌ No images found. Check URL or domain filter.")
            return
        
        print(f"✅ Found {len(image_urls)} unique image URLs")
        
        # Save URLs to CSV
        if save_csv:
            self.save_urls_to_csv(image_urls)
        
        # Download images
        print("\n⬇️  Downloading images...")
        successful = 0
        for image_url in image_urls:
            if self.download_image(image_url):
                successful += 1
        
        print(f"\n✨ Scraping complete! {successful}/{len(image_urls)} images downloaded.")


def main():
    """Main entry point with CLI support."""
    parser = argparse.ArgumentParser(
        description="Web Image Scraper - Download images from dynamic websites"
    )
    parser.add_argument(
        "url",
        help="Target URL to scrape"
    )
    parser.add_argument(
        "-o", "--output",
        default="images",
        help="Output folder for downloaded images (default: images)"
    )
    parser.add_argument(
        "-d", "--domain",
        help="Filter images by domain (e.g., 'example.com')"
    )
    parser.add_argument(
        "--no-headless",
        action="store_true",
        help="Show browser window (disable headless mode)"
    )
    parser.add_argument(
        "--no-csv",
        action="store_true",
        help="Don't save URLs to CSV file"
    )
    
    args = parser.parse_args()
    
    scraper = WebImageScraper(
        url=args.url,
        output_folder=args.output,
        headless=not args.no_headless
    )
    
    scraper.scrape(
        domain_filter=args.domain,
        save_csv=not args.no_csv
    )


if __name__ == "__main__":
    main()