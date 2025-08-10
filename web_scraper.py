import requests
import trafilatura
from typing import Optional
import time

class WebScraper:
    """Handle web scraping operations"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.timeout = 30
        self.delay = 1  # Delay between requests
    
    def scrape_website(self, url: str) -> Optional[str]:
        """
        Scrape website content using trafilatura for clean text extraction
        """
        try:
            # Add delay to be respectful
            time.sleep(self.delay)
            
            # Download the webpage
            downloaded = trafilatura.fetch_url(url)
            
            if not downloaded:
                print(f"Failed to download content from {url}")
                return None
            
            # Extract main text content
            text = trafilatura.extract(downloaded)
            
            if not text:
                print(f"Failed to extract text from {url}")
                return None
            
            return text
            
        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return None
    
    def scrape_multiple_urls(self, urls: list) -> dict:
        """
        Scrape multiple URLs and return results dictionary
        """
        results = {}
        
        for url in urls:
            print(f"Scraping: {url}")
            content = self.scrape_website(url)
            results[url] = content
            
            # Add delay between requests
            time.sleep(self.delay)
        
        return results
    
    def get_page_metadata(self, url: str) -> dict:
        """
        Extract metadata from webpage
        """
        try:
            downloaded = trafilatura.fetch_url(url)
            if not downloaded:
                return {}
            
            metadata = trafilatura.extract_metadata(downloaded)
            
            return {
                'title': metadata.title if metadata else '',
                'author': metadata.author if metadata else '',
                'date': metadata.date if metadata else '',
                'description': metadata.description if metadata else ''
            }
            
        except Exception as e:
            print(f"Error getting metadata from {url}: {str(e)}")
            return {}
