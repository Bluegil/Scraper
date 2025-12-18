"""
FT.com Scraper with Cookie & SSO Handling
==========================================

Handles:
- Cookie consent banners
- Single Sign-On (SSO) authentication
- Multiple login flows
- Paywalls

Installation:
pip install selenium beautifulsoup4 undetected-chromedriver pandas
"""

import time
import json
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import pandas as pd

try:
    import undetected_chromedriver as uc
    HAS_UC = True
except ImportError:
    print("⚠️ Install undetected-chromedriver: pip install undetected-chromedriver")
    from selenium import webdriver
    HAS_UC = False


class FTScraperWithCookies:
    """
    FT Scraper with automatic cookie consent and SSO handling
    """
    
    def __init__(self, headless=False):
        print("🚀 Initializing FT Scraper with cookie handling...")
        
        if HAS_UC:
            options = uc.ChromeOptions()
        else:
            from selenium.webdriver.chrome.options import Options
            options = Options()
        
        # Essential options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        if headless:
            options.add_argument('--headless=new')
        
        # Initialize driver
        try:
            if HAS_UC:
                self.driver = uc.Chrome(options=options, version_main=None)
            else:
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
        except:
            # Fallback to system chromedriver
            from selenium import webdriver
            self.driver = webdriver.Chrome(options=options)
        
        self.driver.set_page_load_timeout(30)
        self.driver.implicitly_wait(5)
        
        print("✅ Browser initialized")
    
    def accept_cookies(self, timeout=10):
        """
        Automatically accept cookie consent banners
        Tries multiple common selectors
        """
        print("🍪 Checking for cookie consent...")
        
        # Common cookie consent button selectors
        cookie_selectors = [
            # FT specific
            (By.CSS_SELECTOR, "button[data-trackable='consent-banner-accept-all']"),
            (By.CSS_SELECTOR, "button[title='Accept all cookies']"),
            (By.CSS_SELECTOR, "button.o-cookie-message__button--primary"),
            # Generic
            (By.XPATH, "//button[contains(text(), 'Accept')]"),
            (By.XPATH, "//button[contains(text(), 'Accept all')]"),
            (By.XPATH, "//button[contains(text(), 'I agree')]"),
            (By.XPATH, "//button[contains(text(), 'Agree')]"),
            (By.ID, "onetrust-accept-btn-handler"),
            (By.CSS_SELECTOR, "button.accept-cookies"),
            (By.CSS_SELECTOR, "button#accept-cookies"),
        ]
        
        for by, selector in cookie_selectors:
            try:
                button = WebDriverWait(self.driver, timeout).until(
                    EC.element_to_be_clickable((by, selector))
                )
                button.click()
                print("✅ Cookie consent accepted")
                time.sleep(1)
                return True
            except (TimeoutException, NoSuchElementException):
                continue
        
        print("ℹ️  No cookie banner found (or already accepted)")
        return False
    
    def handle_sso_login(self, email, password):
        """
        Handle Single Sign-On authentication flow
        """
        print("🔐 Handling SSO authentication...")
        
        try:
            # Check if we're on an SSO page
            current_url = self.driver.current_url.lower()
            
            if "sso" in current_url or "login" in current_url or "auth" in current_url:
                print("🔍 Detected SSO login page")
                
                # Wait for page to load
                time.sleep(2)
                
                # Try to find email/username field
                email_selectors = [
                    (By.ID, "email"),
                    (By.ID, "username"),
                    (By.NAME, "email"),
                    (By.NAME, "username"),
                    (By.CSS_SELECTOR, "input[type='email']"),
                    (By.CSS_SELECTOR, "input[type='text']"),
                ]
                
                email_input = None
                for by, selector in email_selectors:
                    try:
                        email_input = self.driver.find_element(by, selector)
                        break
                    except NoSuchElementException:
                        continue
                
                if email_input:
                    print("✉️ Entering email/username...")
                    email_input.clear()
                    email_input.send_keys(email)
                    time.sleep(1)
                    
                    # Look for continue/next button
                    try:
                        continue_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                        continue_btn.click()
                        time.sleep(2)
                    except:
                        pass
                    
                    # Now enter password
                    password_selectors = [
                        (By.ID, "password"),
                        (By.NAME, "password"),
                        (By.CSS_SELECTOR, "input[type='password']"),
                    ]
                    
                    password_input = None
                    for by, selector in password_selectors:
                        try:
                            password_input = WebDriverWait(self.driver, 5).until(
                                EC.presence_of_element_located((by, selector))
                            )
                            break
                        except:
                            continue
                    
                    if password_input:
                        print("🔑 Entering password...")
                        password_input.clear()
                        password_input.send_keys(password)
                        time.sleep(1)
                        
                        # Submit
                        try:
                            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                            submit_btn.click()
                            print("📤 Submitting credentials...")
                            time.sleep(3)
                        except:
                            # Try pressing Enter
                            from selenium.webdriver.common.keys import Keys
                            password_input.send_keys(Keys.RETURN)
                            time.sleep(3)
                        
                        return True
            
            return False
            
        except Exception as e:
            print(f"⚠️ SSO handling error: {e}")
            return False
    
    def login(self, email, password):
        """
        Complete login flow with cookie and SSO handling
        """
        print("🔐 Starting login process...")
        
        try:
            # Step 1: Go to FT homepage
            print("📄 Loading FT.com...")
            self.driver.get("https://www.ft.com")
            time.sleep(2)
            
            # Step 2: Accept cookies first
            self.accept_cookies(timeout=5)
            
            # Step 3: Look for Sign In button
            print("🔍 Looking for Sign In...")
            sign_in_found = False
            
            sign_in_selectors = [
                (By.LINK_TEXT, "Sign In"),
                (By.PARTIAL_LINK_TEXT, "Sign"),
                (By.CSS_SELECTOR, "a[href*='login']"),
                (By.CSS_SELECTOR, "a[data-trackable='Sign In']"),
            ]
            
            for by, selector in sign_in_selectors:
                try:
                    sign_in = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((by, selector))
                    )
                    sign_in.click()
                    print("✅ Clicked Sign In")
                    sign_in_found = True
                    time.sleep(2)
                    break
                except:
                    continue
            
            if not sign_in_found:
                print("⚠️ Sign In button not found, going directly to login page")
                self.driver.get("https://accounts.ft.com/login")
                time.sleep(2)
            
            # Step 4: Accept cookies on login page if needed
            self.accept_cookies(timeout=3)
            
            # Step 5: Check if SSO login
            if self.handle_sso_login(email, password):
                print("✅ SSO login completed")
                time.sleep(3)
            else:
                # Step 6: Standard FT login flow
                print("📝 Using standard FT login...")
                
                # Enter email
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
                    print(f"⚠️ Email entry error: {e}")
                
                # Enter password
                try:
                    password_input = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.ID, "enter-password"))
                    )
                    password_input.clear()
                    password_input.send_keys(password)
                    
                    # Submit
                    submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                    submit_btn.click()
                    print("📤 Submitting login...")
                    time.sleep(4)
                except Exception as e:
                    print(f"⚠️ Password entry error: {e}")
            
            # Step 7: Verify login
            time.sleep(2)
            current_url = self.driver.current_url.lower()
            page_source = self.driver.page_source.lower()
            
            # Check for success indicators
            success_indicators = [
                "myft" in current_url,
                "sign out" in page_source,
                "log out" in page_source,
                "my ft" in page_source,
            ]
            
            if any(success_indicators):
                print("✅ Login successful!")
                return True
            else:
                print("⚠️ Login status uncertain")
                print(f"Current URL: {self.driver.current_url}")
                
                # Save screenshot for debugging
                try:
                    self.driver.save_screenshot("login_debug.png")
                    print("📸 Screenshot saved as login_debug.png")
                except:
                    pass
                
                return False
        
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def get_article_soup(self, article_url, max_retries=3):
        """
        Get article with automatic cookie handling
        """
        print(f"🌐 Fetching article: {article_url}")
        
        for attempt in range(1, max_retries + 1):
            try:
                print(f"   Attempt {attempt}/{max_retries}...")
                
                # Load page
                self.driver.get(article_url)
                time.sleep(2)
                
                # Handle cookies on article page
                self.accept_cookies(timeout=3)
                
                # Wait for content
                time.sleep(2)
                
                # Wait for article element
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "article"))
                    )
                except:
                    print("   ℹ️  Article tag not found immediately...")
                
                # Get page source
                page_source = self.driver.page_source
                
                # Check if we hit a paywall or need login
                if "subscribe" in page_source.lower() and len(page_source) < 5000:
                    print("   ⚠️ Possible paywall detected")
                
                # Create soup
                soup = BeautifulSoup(page_source, 'html.parser')
                print("✅ Article fetched")
                
                return soup
                
            except Exception as e:
                print(f"   ❌ Attempt {attempt} error: {str(e)[:100]}")
                
                if attempt < max_retries:
                    time.sleep(2)
                else:
                    return None
        
        return None
    
    def extract_article_data(self, soup):
        """Extract article data"""
        print("📊 Extracting data...")
        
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
            # Title
            title = (soup.find('h1', class_='o-topper__headline') or 
                    soup.find('h1', attrs={'data-testid': 'headline'}) or
                    soup.find('h1'))
            if title:
                data['title'] = title.get_text(strip=True)
            
            # Author
            author = (soup.find('a', class_='o-topper__author') or
                     soup.find('a', attrs={'rel': 'author'}))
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
            
            # Content
            content_parts = []
            
            # Try multiple content selectors
            article_body = (soup.find('div', class_='article__content-body') or
                           soup.find('div', attrs={'data-trackable': 'article-body'}) or
                           soup.find('article'))
            
            if article_body:
                paragraphs = article_body.find_all('p')
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if len(text) > 30:
                        content_parts.append(text)
            
            data['content'] = '\n\n'.join(content_parts)
            
            # Topics
            topics = soup.find_all('a', class_='o-topper__topic')
            data['topics'] = [t.get_text(strip=True) for t in topics]
            
            print(f"✅ Extracted: {data['title'] or 'Unknown'}")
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
    
    def scrape_multiple_articles(self, article_urls):
        """Scrape multiple articles"""
        results = []
        total = len(article_urls)
        
        for i, url in enumerate(article_urls, 1):
            print(f"\n[{i}/{total}] Processing...")
            data = self.scrape_article(url)
            if data:
                results.append(data)
            time.sleep(2)  # Be polite
        
        print(f"\n🎉 Scraped {len(results)}/{total} articles")
        return results
    
    def save_to_json(self, data, filename='ft_articles.json'):
        """Save to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved to {filename}")
    
    def save_to_csv(self, data, filename='ft_articles.csv'):
        """Save to CSV"""
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"💾 Saved to {filename}")
    
    def close(self):
        """Close browser"""
        if self.driver:
            print("🛑 Closing browser...")
            try:
                self.driver.quit()
            except:
                pass


# ============================================
# USAGE EXAMPLES
# ============================================

def example_with_cookies():
    """Example: Full workflow with automatic cookie handling"""
    
    scraper = FTScraperWithCookies(headless=False)
    
    try:
        # Login (cookies handled automatically)
        success = scraper.login("your_email@example.com", "your_password")
        
        if success:
            # Scrape article (cookies handled automatically)
            article_url = "https://www.ft.com/content/598c3bfc-008c-438f-837c-f7ec73a993f6"
            data = scraper.scrape_article(article_url)
            
            if data and data['title']:
                print("\n📰 Article Data:")
                print(f"Title: {data['title']}")
                print(f"Author: {data['author']}")
                print(f"Date: {data['date']}")
                print(f"Content preview: {data['content'][:200]}...")
                
                # Save results
                scraper.save_to_json([data])
            else:
                print("❌ Failed to extract data")
        else:
            print("❌ Login failed")
    
    finally:
        scraper.close()


def example_multiple_articles():
    """Example: Scrape multiple articles"""
    
    scraper = FTScraperWithCookies(headless=True)
    
    try:
        # Login once
        if scraper.login("edgfhunt01@gmail.com", "SafeBet24"):
            
            # Scrape multiple articles
            article_urls = [
                "https://www.ft.com/content/article-1",
                "https://www.ft.com/content/article-2",
                "https://www.ft.com/content/article-3",
            ]
            
            results = scraper.scrape_multiple_articles(article_urls)
            
            # Save all results
            scraper.save_to_json(results, 'ft_articles.json')
            scraper.save_to_csv(results, 'ft_articles.csv')
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame(results)
            print(f"\n📊 Scraped {len(df)} articles")
            print(df[['title', 'author', 'date']].head())
    
    finally:
        scraper.close()


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   FT Scraper with Cookie Handling      ║
    ║   Automatic cookie consent & SSO       ║
    ╚════════════════════════════════════════╝
    
    Features:
    ✅ Automatic cookie consent
    ✅ SSO authentication support
    ✅ Multiple login flow handling
    ✅ Retry logic
    ✅ Export to JSON/CSV
    """)
    
    # Uncomment to run:
    example_with_cookies()
    example_multiple_articles()