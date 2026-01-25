"""
Fixed FT.com Scraper - Resolves ChromeDriver Crashes
=====================================================

Common fixes for ChromeDriver crashes on macOS/Linux

Installation:
pip install selenium beautifulsoup4 pandas undetected-chromedriver
"""

import time
import json
from bs4 import BeautifulSoup
import pandas as pd


# ============================================
# SOLUTION 1: Using undetected-chromedriver
# (Most reliable - avoids detection)
# ============================================

try:
    import undetected_chromedriver as uc
    HAS_UC = True
except ImportError:
    print("⚠️ undetected-chromedriver not installed")
    print("Install with: pip install undetected-chromedriver")
    HAS_UC = False


class FTScraperFixed:
    """
    Fixed version with better error handling and ChromeDriver options
    """
    
    def __init__(self, headless=False, use_undetected=True):
        """
        Initialize scraper with robust ChromeDriver setup
        
        Args:
            headless (bool): Run in headless mode
            use_undetected (bool): Use undetected-chromedriver (recommended)
        """
        print("🚀 Initializing FT Scraper (Fixed Version)...")
        
        self.driver = None
        
        if use_undetected and HAS_UC:
            self._init_undetected_chrome(headless)
        else:
            self._init_standard_chrome(headless)
    
    def _init_undetected_chrome(self, headless):
        """Initialize with undetected-chromedriver (best for avoiding detection)"""
        print("🔧 Using undetected-chromedriver...")
        
        options = uc.ChromeOptions()
        
        # Essential options to prevent crashes
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-blink-features=AutomationControlled')
        
        if headless:
            options.add_argument('--headless=new')  # New headless mode
        
        try:
            self.driver = uc.Chrome(options=options, version_main=None)
            self.driver.set_page_load_timeout(30)
            print("✅ Undetected Chrome initialized")
        except Exception as e:
            print(f"❌ Error with undetected-chromedriver: {e}")
            print("Falling back to standard Chrome...")
            self._init_standard_chrome(headless)
    
    def _init_standard_chrome(self, headless):
        """Initialize with standard Selenium Chrome"""
        print("🔧 Using standard ChromeDriver...")
        
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        
        # Critical options to prevent crashes on macOS
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-software-rasterizer')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')
        
        # User agent
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        if headless:
            chrome_options.add_argument('--headless=new')
        
        # Exclude automation flags
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            # Try with webdriver-manager
            from webdriver_manager.chrome import ChromeDriverManager
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
        except ImportError:
            # Fallback to system chromedriver
            print("⚠️ webdriver-manager not found, using system chromedriver")
            self.driver = webdriver.Chrome(options=chrome_options)
        
        # Set timeouts
        self.driver.set_page_load_timeout(30)
        self.driver.implicitly_wait(10)
        
        print("✅ Standard Chrome initialized")
    
    def login(self, email, password):
        """Login to FT.com with better error handling"""
        print("🔐 Attempting login...")
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            # Go to login page
            print("📄 Loading FT homepage...")
            self.driver.get("https://www.ft.com")
            time.sleep(3)  # Give page time to load
            
            # Look for Sign In button (multiple strategies)
            print("🔍 Looking for Sign In button...")
            try:
                # Try different selectors
                sign_in = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.LINK_TEXT, "Sign In"))
                )
            except:
                try:
                    sign_in = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Sign"))
                    )
                except:
                    print("❌ Could not find Sign In button")
                    print("💡 Trying direct login URL...")
                    self.driver.get("https://accounts.ft.com/login")
                    time.sleep(2)
            
            if 'sign_in' in locals():
                sign_in.click()
                time.sleep(2)
            
            # Enter email
            print("✉️ Entering email...")
            try:
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "enter-email"))
                )
                email_input.clear()
                email_input.send_keys(email)
                
                # Click continue
                continue_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                continue_btn.click()
                time.sleep(2)
            except Exception as e:
                print(f"⚠️ Email step error: {e}")
            
            # Enter password
            print("🔑 Entering password...")
            try:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "enter-password"))
                )
                password_input.clear()
                password_input.send_keys(password)
                
                # Submit
                submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                submit_btn.click()
                time.sleep(4)
            except Exception as e:
                print(f"⚠️ Password step error: {e}")
            
            # Check login success
            current_url = self.driver.current_url.lower()
            page_source = self.driver.page_source.lower()
            
            if "myft" in current_url or "sign out" in page_source or "log out" in page_source:
                print("✅ Login successful!")
                return True
            else:
                print("❌ Login may have failed")
                print(f"Current URL: {self.driver.current_url}")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def get_article_soup(self, article_url, max_retries=3):
        """
        Get article with retry logic and better error handling
        """
        print(f"🌐 Fetching article: {article_url}")
        
        for attempt in range(1, max_retries + 1):
            try:
                print(f"   Attempt {attempt}/{max_retries}...")
                
                # Load page
                self.driver.get(article_url)
                
                # Wait for page to load with multiple strategies
                time.sleep(3)
                
                # Try to wait for article element
                try:
                    from selenium.webdriver.common.by import By
                    from selenium.webdriver.support.ui import WebDriverWait
                    from selenium.webdriver.support import expected_conditions as EC
                    
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "article"))
                    )
                except:
                    print("   ⚠️ Article tag not found, continuing anyway...")
                
                # Get page source
                page_source = self.driver.page_source
                
                if len(page_source) < 1000:
                    print("   ⚠️ Page seems incomplete, retrying...")
                    time.sleep(2)
                    continue
                
                # Create soup
                soup = BeautifulSoup(page_source, 'html.parser')
                print("✅ Article fetched successfully")
                
                return soup
                
            except Exception as e:
                print(f"   ❌ Attempt {attempt} failed: {str(e)[:100]}")
                
                if attempt < max_retries:
                    print(f"   🔄 Retrying in 2 seconds...")
                    time.sleep(2)
                else:
                    print("   ❌ All retries exhausted")
                    return None
        
        return None
    
    def extract_article_data(self, soup):
        """Extract article data with fallbacks"""
        print("📊 Extracting article data...")
        
        data = {
            'title': None,
            'author': None,
            'date': None,
            'summary': None,
            'content': None,
            'topics': [],
            'url': self.driver.current_url if self.driver else None
        }
        
        try:
            # Title - try multiple selectors
            title = (soup.find('h1', class_='o-topper__headline') or 
                    soup.find('h1', attrs={'data-testid': 'headline'}) or
                    soup.find('h1'))
            if title:
                data['title'] = title.get_text(strip=True)
            
            # Author
            author = (soup.find('a', class_='o-topper__author') or
                     soup.find('a', attrs={'rel': 'author'}) or
                     soup.find('span', class_='o-topper__author'))
            if author:
                data['author'] = author.get_text(strip=True)
            
            # Date
            date = soup.find('time')
            if date:
                data['date'] = date.get('datetime') or date.get_text(strip=True)
            
            # Summary
            summary = soup.find('p', class_='o-topper__standfirst')
            if summary:
                data['summary'] = summary.get_text(strip=True)
            
            # Content - try multiple selectors
            content_parts = []
            
            # Strategy 1: Look for article content class
            article_body = soup.find('div', class_='article__content-body')
            if article_body:
                paragraphs = article_body.find_all('p')
            else:
                # Strategy 2: Look for article tag
                article = soup.find('article')
                if article:
                    paragraphs = article.find_all('p')
                else:
                    # Strategy 3: All paragraphs
                    paragraphs = soup.find_all('p')
            
            for p in paragraphs:
                text = p.get_text(strip=True)
                if len(text) > 30:  # Only substantial paragraphs
                    content_parts.append(text)
            
            data['content'] = '\n\n'.join(content_parts)
            
            # Topics
            topics = soup.find_all('a', class_='o-topper__topic')
            data['topics'] = [t.get_text(strip=True) for t in topics]
            
            print(f"✅ Extracted: {data['title'] or 'Unknown title'}")
            print(f"   Content length: {len(data['content'])} chars")
            
            return data
            
        except Exception as e:
            print(f"⚠️ Extraction error: {e}")
            return data
    
    def scrape_article(self, article_url):
        """Complete scraping workflow"""
        soup = self.get_article_soup(article_url)
        if soup:
            return self.extract_article_data(soup)
        return None
    
    def close(self):
        """Safely close browser"""
        if self.driver:
            print("🛑 Closing browser...")
            try:
                self.driver.quit()
            except:
                pass


# ============================================
# SIMPLE USAGE EXAMPLES
# ============================================

def example_single_article():
    """Scrape a single article"""
    
    # Use undetected chrome (recommended)
    scraper = FTScraperFixed(headless=False, use_undetected=True)
    
    try:
        # Login
        success = scraper.login("edghunt01@gmail.com", "SafeBet24")
        
        if success:
            # Scrape article
            article_url = "https://www.ft.com/content/598c3bfc-008c-438f-837c-f7ec73a993f6"
            data = scraper.scrape_article(article_url)
            
            if data and data['title']:
                print("\n📰 Article Info:")
                print(f"Title: {data['title']}")
                print(f"Author: {data['author']}")
                print(f"Date: {data['date']}")
                print(f"Content: {data['content'][:200]}...")
            else:
                print("❌ No data extracted")
        
    finally:
        scraper.close()


def example_without_login():
    """Try scraping without login (may hit paywall)"""
    
    scraper = FTScraperFixed(headless=True, use_undetected=True)
    
    try:
        # Some FT articles are free - try those first
        free_article = "https://www.ft.com/content/free-article-id"
        data = scraper.scrape_article(free_article)
        
        if data:
            print(f"Title: {data['title']}")
    
    finally:
        scraper.close()


# ============================================
# TROUBLESHOOTING GUIDE
# ============================================

def troubleshooting_guide():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║         CHROMEDRIVER CRASH FIXES                         ║
    ╚══════════════════════════════════════════════════════════╝
    
    1️⃣ INSTALL UNDETECTED CHROMEDRIVER (Best solution):
       pip install undetected-chromedriver
    
    2️⃣ UPDATE CHROME & CHROMEDRIVER:
       • Update Google Chrome to latest version
       • pip install --upgrade selenium webdriver-manager
    
    3️⃣ CHECK CHROME VERSION:
       • Open Chrome → Settings → About Chrome
       • Make sure ChromeDriver version matches
    
    4️⃣ TRY DIFFERENT HEADLESS MODE:
       • Use headless=False to see what's happening
       • Or use --headless=new flag
    
    5️⃣ PERMISSIONS (macOS):
       • System Settings → Security & Privacy
       • Allow chromedriver to run
    
    6️⃣ CLEAR CHROME CACHE:
       • Close all Chrome instances
       • Remove ~/Library/Application Support/Google/Chrome
    
    7️⃣ USE FIREFOX AS ALTERNATIVE:
       • pip install geckodriver-autoinstaller
       • Use Firefox instead of Chrome
    
    ╔══════════════════════════════════════════════════════════╗
    ║         COMMON ERROR SOLUTIONS                           ║
    ╚══════════════════════════════════════════════════════════╝
    
    Error: "Message:" (empty message)
    → ChromeDriver crash - use undetected-chromedriver
    
    Error: "element not interactable"
    → Add time.sleep() or better waits
    
    Error: "session deleted because of page crash"
    → Add --disable-dev-shm-usage flag
    
    Error: "unknown error: Chrome failed to start"
    → Check Chrome installation & permissions
    """)


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   FT Scraper - Fixed Version           ║
    ║   Resolves ChromeDriver Crashes        ║
    ╚════════════════════════════════════════╝
    """)
    
    # Show troubleshooting guide
    troubleshooting_guide()
    
    print("\n" + "="*60)
    print("Ready to use! Uncomment example_single_article() to start")
    print("="*60)
    
    # Uncomment to run:
    example_single_article()