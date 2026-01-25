"""
Financial Times (ft.com) Web Scraper
=====================================

IMPORTANT LEGAL NOTICE:
- FT.com content is copyrighted and protected
- Check FT's Terms of Service before scraping
- Only scrape content you have legitimate access to via your subscription
- Respect robots.txt and rate limits
- Consider using FT's official API if available

This script demonstrates technical approaches for educational purposes.

Requirements:
pip install selenium beautifulsoup4 requests webdriver-manager pandas
"""

import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd


class FTScraper:
    """
    Scraper for Financial Times articles with login support.
    Uses Selenium for JavaScript-heavy pages and authentication.
    """
    
    def __init__(self, headless=True):
        """
        Initialize the scraper with Chrome WebDriver
        
        Args:
            headless (bool): Run browser in headless mode (no GUI)
        """
        print("🚀 Initializing FT Scraper...")
        
        # Configure Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Initialize driver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(10)
        
        print("✅ Browser initialized")
    
    def login(self, email, password):
        """
        Login to FT.com
        
        Args:
            email (str): Your FT account email
            password (str): Your FT account password
        
        Returns:
            bool: True if login successful, False otherwise
        """
        print("🔐 Attempting to login to FT.com...")
        
        try:
            # Go to FT homepage
            self.driver.get("https://www.ft.com")
            time.sleep(2)
            
            # Click Sign In button
            print("📝 Looking for sign in button...")
            sign_in_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "Sign In"))
            )
            sign_in_button.click()
            time.sleep(2)
            
            # Enter email
            print("✉️ Entering email...")
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "enter-email"))
            )
            email_input.clear()
            email_input.send_keys(email)
            
            # Click continue
            continue_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            continue_button.click()
            time.sleep(2)
            
            # Enter password
            print("🔑 Entering password...")
            password_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "enter-password"))
            )
            password_input.clear()
            password_input.send_keys(password)
            
            # Submit login
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            submit_button.click()
            time.sleep(3)
            
            # Verify login success
            if "myft" in self.driver.current_url.lower() or "Sign Out" in self.driver.page_source:
                print("✅ Login successful!")
                return True
            else:
                print("❌ Login may have failed - check credentials")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def get_article_soup(self, article_url):
        """
        Get BeautifulSoup object for an article
        
        Args:
            article_url (str): URL of the FT article
        
        Returns:
            BeautifulSoup: Parsed HTML content
        """
        print(f"🌐 Fetching article: {article_url}")
        
        try:
            self.driver.get(article_url)
            time.sleep(3)  # Wait for page to load
            
            # Wait for article content to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "article"))
            )
            
            # Get page source and create BeautifulSoup object
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            print("✅ Article fetched and parsed")
            return soup
            
        except Exception as e:
            print(f"❌ Error fetching article: {e}")
            return None
    
    def extract_article_data(self, soup):
        """
        Extract structured data from article soup
        
        Args:
            soup (BeautifulSoup): Parsed article HTML
        
        Returns:
            dict: Extracted article data
        """
        print("📊 Extracting article data...")
        
        data = {
            'title': None,
            'author': None,
            'date': None,
            'summary': None,
            'content': None,
            'topics': [],
            'url': self.driver.current_url
        }
        
        try:
            # Extract title
            title_elem = soup.find('h1', class_='o-topper__headline')
            if not title_elem:
                title_elem = soup.find('h1')
            if title_elem:
                data['title'] = title_elem.get_text(strip=True)
            
            # Extract author
            author_elem = soup.find('a', class_='o-topper__author')
            if not author_elem:
                author_elem = soup.find('a', {'rel': 'author'})
            if author_elem:
                data['author'] = author_elem.get_text(strip=True)
            
            # Extract date
            date_elem = soup.find('time')
            if date_elem:
                data['date'] = date_elem.get('datetime') or date_elem.get_text(strip=True)
            
            # Extract summary/standfirst
            summary_elem = soup.find('p', class_='o-topper__standfirst')
            if summary_elem:
                data['summary'] = summary_elem.get_text(strip=True)
            
            # Extract main content
            content_parts = []
            article = soup.find('article')
            if article:
                paragraphs = article.find_all('p', class_='article__content-body')
                if not paragraphs:
                    paragraphs = article.find_all('p')
                
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 20:  # Filter out short/empty paragraphs
                        content_parts.append(text)
            
            data['content'] = '\n\n'.join(content_parts)
            
            # Extract topics/tags
            topics = soup.find_all('a', class_='o-topper__topic')
            data['topics'] = [topic.get_text(strip=True) for topic in topics]
            
            print(f"✅ Extracted: {data['title']}")
            return data
            
        except Exception as e:
            print(f"⚠️ Error extracting data: {e}")
            return data
    
    def scrape_article(self, article_url):
        """
        Complete workflow: fetch article and extract data
        
        Args:
            article_url (str): URL of FT article
        
        Returns:
            dict: Extracted article data
        """
        soup = self.get_article_soup(article_url)
        if soup:
            return self.extract_article_data(soup)
        return None
    
    def scrape_multiple_articles(self, article_urls):
        """
        Scrape multiple articles
        
        Args:
            article_urls (list): List of article URLs
        
        Returns:
            list: List of extracted article data
        """
        articles_data = []
        total = len(article_urls)
        
        for i, url in enumerate(article_urls, 1):
            print(f"\n[{i}/{total}] Processing article...")
            data = self.scrape_article(url)
            if data:
                articles_data.append(data)
            
            # Be polite - wait between requests
            if i < total:
                time.sleep(2)
        
        print(f"\n🎉 Scraped {len(articles_data)} articles successfully!")
        return articles_data
    
    def search_articles(self, query, max_results=10):
        """
        Search FT and get article URLs
        
        Args:
            query (str): Search query
            max_results (int): Maximum number of results
        
        Returns:
            list: List of article URLs
        """
        print(f"🔍 Searching for: {query}")
        
        try:
            search_url = f"https://www.ft.com/search?q={query.replace(' ', '+')}"
            self.driver.get(search_url)
            time.sleep(3)
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find article links
            article_links = []
            results = soup.find_all('a', class_='js-teaser-heading-link')
            
            for result in results[:max_results]:
                href = result.get('href')
                if href and href.startswith('/content/'):
                    full_url = f"https://www.ft.com{href}"
                    article_links.append(full_url)
            
            print(f"✅ Found {len(article_links)} article URLs")
            return article_links
            
        except Exception as e:
            print(f"❌ Search error: {e}")
            return []
    
    def save_to_json(self, data, filename='ft_articles.json'):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved to {filename}")
    
    def save_to_csv(self, data, filename='ft_articles.csv'):
        """Save scraped data to CSV file"""
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"💾 Saved to {filename}")
    
    def close(self):
        """Close the browser"""
        print("🛑 Closing browser...")
        self.driver.quit()


# ============================================
# USAGE EXAMPLES
# ============================================

def example_1_scrape_single_article():
    """Example: Scrape a single article"""
    
    scraper = FTScraper(headless=True)  # Set True to hide browser
    
    try:
        # Login (replace with your credentials)
        scraper.login("edghunt01@gmail.com", "SafeBet24")
        
        # Scrape a specific article
        article_url = "https://www.ft.com/content/598c3bfc-008c-438f-837c-f7ec73a993f6"
        article_data = scraper.scrape_article(article_url)
        
        if article_data:
            print("\n📰 Article Data:")
            print(f"Title: {article_data['title']}")
            print(f"Author: {article_data['author']}")
            print(f"Date: {article_data['date']}")
            print(f"Content length: {len(article_data['content'])} characters")
            
            # Get the soup object for further analysis
            soup = scraper.get_article_soup(article_url)
            # Now you can use soup for custom data science analysis
            
    finally:
        scraper.close()


def example_2_search_and_scrape():
    """Example: Search for articles and scrape them"""
    
    scraper = FTScraper(headless=True)
    
    try:
        # Login
        scraper.login("edghunt01@gmail.com", "SafeBet24")
        
        # Search for articles
        article_urls = scraper.search_articles("artificial intelligence", max_results=5)
        
        # Scrape all found articles
        articles_data = scraper.scrape_multiple_articles(article_urls)
        
        # Save results
        scraper.save_to_json(articles_data)
        scraper.save_to_csv(articles_data)
        
        # Data science ready!
        df = pd.DataFrame(articles_data)
        print("\n📊 DataFrame Info:")
        print(df.info())
        
    finally:
        scraper.close()


def example_3_custom_analysis():
    """Example: Get soup objects for custom analysis"""
    
    scraper = FTScraper(headless=True)
    
    try:
        scraper.login("your_email@example.com", "your_password")
        
        article_url = "https://www.ft.com/content/YOUR-ARTICLE-ID"
        soup = scraper.get_article_soup(article_url)
        
        # Custom BeautifulSoup analysis
        if soup:
            # Find all links in article
            links = soup.find_all('a')
            print(f"Found {len(links)} links")
            
            # Find all images
            images = soup.find_all('img')
            print(f"Found {len(images)} images")
            
            # Extract specific elements
            quotes = soup.find_all('blockquote')
            for quote in quotes:
                print(f"Quote: {quote.get_text(strip=True)}")
            
            # Your custom data mining logic here...
            
    finally:
        scraper.close()


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   Financial Times Web Scraper          ║
    ║   For Data Science & Data Mining       ║
    ╚════════════════════════════════════════╝
    
    ⚠️  IMPORTANT:
    - Ensure you have a valid FT subscription
    - Respect FT's Terms of Service
    - Use responsibly and ethically
    - Add delays between requests
    - Consider using FT's official API
    """)
    
    # Uncomment the example you want to run:
    example_1_scrape_single_article()
    # example_2_search_and_scrape()
    # example_3_custom_analysis()
    
    print("\n✅ Ready to use! Uncomment an example function to start.")