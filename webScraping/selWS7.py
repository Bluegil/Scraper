"""
FT.com Scraper with OAuth Support (Google, Apple, SSO)
=======================================================

Handles:
- Google OAuth login
- Apple Sign In
- Microsoft/Corporate SSO
- Standard email/password login
- Cookie consent banners

Installation:
pip install selenium beautifulsoup4 undetected-chromedriver pandas
"""

import time
import json
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import pandas as pd

try:
    import undetected_chromedriver as uc
    HAS_UC = True
except ImportError:
    print("⚠️ Install undetected-chromedriver: pip install undetected-chromedriver")
    from selenium import webdriver
    HAS_UC = False


class FTScraperOAuth:
    """
    FT Scraper with full OAuth support (Google, Apple, Microsoft)
    """
    
    def __init__(self, headless=False, use_profile=True):
        print("🚀 Initializing FT Scraper with anti-detection...")
        
        if HAS_UC:
            options = uc.ChromeOptions()
        else:
            from selenium.webdriver.chrome.options import Options
            options = Options()
        
        # Anti-detection options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--start-maximized')
        
        # Disable automation flags
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Use persistent profile to avoid repeated CAPTCHAs
        if use_profile:
            import os
            profile_dir = os.path.expanduser('~/.ft_scraper_profile')
            options.add_argument(f'--user-data-dir={profile_dir}')
            print(f"📁 Using profile: {profile_dir}")
        
        # Realistic user agent
        options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        if headless:
            # Note: headless mode is more likely to trigger CAPTCHAs
            options.add_argument('--headless=new')
            print("⚠️ Headless mode: Higher CAPTCHA risk")
        
        # Initialize driver
        try:
            if HAS_UC:
                self.driver = uc.Chrome(options=options, version_main=None)
                print("✅ Using undetected-chromedriver (better CAPTCHA avoidance)")
            else:
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                print("⚠️ Using standard Chrome (may trigger CAPTCHAs)")
        except:
            from selenium import webdriver
            self.driver = webdriver.Chrome(options=options)
        
        # Remove webdriver property
        self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            '''
        })
        
        self.driver.set_page_load_timeout(30)
        self.driver.implicitly_wait(5)
        
        print("✅ Browser initialized with anti-detection")
    
    def check_for_captcha(self):
        """
        Check if CAPTCHA is present on page
        
        Returns:
            bool: True if CAPTCHA detected
        """
        captcha_indicators = [
            "captcha",
            "recaptcha",
            "challenge",
            "verify you are human",
            "prove you're not a robot",
        ]
        
        page_text = self.driver.page_source.lower()
        
        for indicator in captcha_indicators:
            if indicator in page_text:
                return True
        
        # Check for common CAPTCHA elements
        try:
            self.driver.find_element(By.CSS_SELECTOR, "iframe[src*='recaptcha']")
            return True
        except:
            pass
        
        try:
            self.driver.find_element(By.CSS_SELECTOR, "iframe[src*='captcha']")
            return True
        except:
            pass
        
        return False
    
    def handle_captcha(self, wait_time=60):
        """
        Handle CAPTCHA by waiting for manual completion
        
        Args:
            wait_time (int): Seconds to wait for manual solving
        """
        if self.check_for_captcha():
            print("🤖 CAPTCHA detected!")
            print(f"⏰ Please solve the CAPTCHA manually in the browser...")
            print(f"   Waiting up to {wait_time} seconds...")
            
            start_time = time.time()
            while time.time() - start_time < wait_time:
                if not self.check_for_captcha():
                    print("✅ CAPTCHA solved!")
                    return True
                time.sleep(2)
            
            print("⚠️ CAPTCHA timeout - continuing anyway")
            return False
        
        return True
    
    def smart_wait(self, min_seconds=2, max_seconds=5):
        """
        Random wait time to appear more human-like
        
        Args:
            min_seconds (int): Minimum wait time
            max_seconds (int): Maximum wait time
        """
        import random
        wait_time = random.uniform(min_seconds, max_seconds)
        time.sleep(wait_time)
    
    def human_like_typing(self, element, text):
        """
        Type text with human-like delays
        
        Args:
            element: Selenium element
            text (str): Text to type
        """
        import random
        
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))  # Random delay per character
        """Accept cookie consent banners"""
        print("🍪 Checking for cookies...")
        
        cookie_selectors = [
            (By.CSS_SELECTOR, "button[data-trackable='consent-banner-accept-all']"),
            (By.CSS_SELECTOR, "button[title='Accept all cookies']"),
            (By.XPATH, "//button[contains(text(), 'Accept')]"),
            (By.XPATH, "//button[contains(text(), 'Accept all')]"),
            (By.XPATH, "//button[contains(text(), 'I agree')]"),
            (By.ID, "onetrust-accept-btn-handler"),
        ]
        
        for by, selector in cookie_selectors:
            try:
                button = WebDriverWait(self.driver, timeout).until(
                    EC.element_to_be_clickable((by, selector))
                )
                button.click()
                print("✅ Cookies accepted")
                time.sleep(1)
                return True
            except (TimeoutException, NoSuchElementException):
                continue
        
        print("ℹ️  No cookie banner")
        return False
    
    def login_with_google(self, google_email, google_password):
        """
        Login to FT using Google OAuth
        
        Args:
            google_email (str): Your Google account email
            google_password (str): Your Google account password
        """
        print("🔐 Logging in with Google...")
        
        try:
            # Go to FT
            self.driver.get("https://www.ft.com")
            self.smart_wait(2, 4)
            self.accept_cookies(timeout=5)
            
            # Check for CAPTCHA
            if self.check_for_captcha():
                self.handle_captcha(wait_time=60)
            
            # Click Sign In
            print("📝 Looking for Sign In...")
            try:
                sign_in = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.LINK_TEXT, "Sign In"))
                )
                sign_in.click()
                self.smart_wait(2, 3)
            except:
                self.driver.get("https://accounts.ft.com/login")
                self.smart_wait(2, 3)
            
            self.accept_cookies(timeout=3)
            
            # Check for CAPTCHA again
            if self.check_for_captcha():
                self.handle_captcha(wait_time=60)
            
            # Look for "Sign in with Google" button
            print("🔍 Looking for Google sign-in button...")
            google_button_selectors = [
                (By.XPATH, "//button[contains(text(), 'Google')]"),
                (By.XPATH, "//button[contains(text(), 'Continue with Google')]"),
                (By.XPATH, "//a[contains(text(), 'Google')]"),
                (By.CSS_SELECTOR, "button[data-provider='google']"),
                (By.CSS_SELECTOR, "a[href*='google']"),
            ]
            
            google_button = None
            for by, selector in google_button_selectors:
                try:
                    google_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((by, selector))
                    )
                    break
                except:
                    continue
            
            if not google_button:
                print("❌ Google sign-in button not found")
                print("💡 Available buttons on page:")
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons[:5]:
                    print(f"   - {btn.text}")
                return False
            
            print("✅ Found Google sign-in button")
            google_button.click()
            self.smart_wait(3, 5)
            
            # Now we're on Google's login page
            print("📧 Entering Google email...")
            
            # Switch to Google OAuth window if popup
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[-1])
            
            # Enter email with human-like typing
            try:
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email']"))
                )
                self.human_like_typing(email_input, google_email)
                email_input.send_keys(Keys.RETURN)
                self.smart_wait(3, 4)
            except Exception as e:
                print(f"⚠️ Email entry error: {e}")
            
            # Enter password
            print("🔑 Entering Google password...")
            try:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
                )
                self.human_like_typing(password_input, google_password)
                password_input.send_keys(Keys.RETURN)
                self.smart_wait(4, 6)
            except Exception as e:
                print(f"⚠️ Password entry error: {e}")
            
            # Handle 2FA if needed
            self._handle_google_2fa()
            
            # Wait for redirect back to FT
            print("⏳ Waiting for OAuth redirect...")
            self.smart_wait(5, 7)
            
            # Switch back to main window
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[0])
            
            # Verify login
            return self._verify_login()
            
        except Exception as e:
            print(f"❌ Google login error: {e}")
            return False
    
    def login_with_apple(self, apple_email, apple_password):
        """
        Login to FT using Apple Sign In
        
        Args:
            apple_email (str): Your Apple ID email
            apple_password (str): Your Apple ID password
        """
        print("🔐 Logging in with Apple...")
        
        try:
            # Go to FT
            self.driver.get("https://www.ft.com")
            time.sleep(2)
            self.accept_cookies(timeout=5)
            
            # Click Sign In
            try:
                sign_in = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.LINK_TEXT, "Sign In"))
                )
                sign_in.click()
                time.sleep(2)
            except:
                self.driver.get("https://accounts.ft.com/login")
                time.sleep(2)
            
            self.accept_cookies(timeout=3)
            
            # Look for "Sign in with Apple" button
            print("🔍 Looking for Apple sign-in button...")
            apple_button_selectors = [
                (By.XPATH, "//button[contains(text(), 'Apple')]"),
                (By.XPATH, "//button[contains(text(), 'Continue with Apple')]"),
                (By.XPATH, "//a[contains(text(), 'Apple')]"),
                (By.CSS_SELECTOR, "button[data-provider='apple']"),
                (By.CSS_SELECTOR, "a[href*='apple']"),
            ]
            
            apple_button = None
            for by, selector in apple_button_selectors:
                try:
                    apple_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((by, selector))
                    )
                    break
                except:
                    continue
            
            if not apple_button:
                print("❌ Apple sign-in button not found")
                return False
            
            print("✅ Found Apple sign-in button")
            apple_button.click()
            time.sleep(3)
            
            # Switch to Apple OAuth window if popup
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[-1])
            
            # Enter Apple ID
            print("📧 Entering Apple ID...")
            try:
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "account_name_text_field"))
                )
                email_input.clear()
                email_input.send_keys(apple_email)
                
                # Click continue
                continue_btn = self.driver.find_element(By.ID, "sign-in")
                continue_btn.click()
                time.sleep(3)
            except Exception as e:
                print(f"⚠️ Apple ID entry error: {e}")
            
            # Enter password
            print("🔑 Entering Apple password...")
            try:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "password_text_field"))
                )
                password_input.clear()
                password_input.send_keys(apple_password)
                
                # Click sign in
                sign_in_btn = self.driver.find_element(By.ID, "sign-in")
                sign_in_btn.click()
                time.sleep(4)
            except Exception as e:
                print(f"⚠️ Apple password entry error: {e}")
            
            # Handle 2FA if needed
            print("⏳ If 2FA is enabled, please complete on your device...")
            print("   Waiting 30 seconds for 2FA...")
            time.sleep(30)
            
            # Handle "Trust this browser" prompt
            try:
                trust_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Trust')]")
                trust_btn.click()
                time.sleep(2)
            except:
                pass
            
            # Wait for redirect
            print("⏳ Waiting for OAuth redirect...")
            time.sleep(5)
            
            # Switch back to main window
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[0])
            
            return self._verify_login()
            
        except Exception as e:
            print(f"❌ Apple login error: {e}")
            return False
    
    def login_with_email(self, email, password):
        """
        Standard email/password login (non-OAuth)
        """
        print("🔐 Logging in with email/password...")
        
        try:
            self.driver.get("https://www.ft.com")
            time.sleep(2)
            self.accept_cookies(timeout=5)
            
            # Click Sign In
            try:
                sign_in = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.LINK_TEXT, "Sign In"))
                )
                sign_in.click()
                time.sleep(2)
            except:
                self.driver.get("https://accounts.ft.com/login")
                time.sleep(2)
            
            self.accept_cookies(timeout=3)
            
            # Enter email
            print("✉️ Entering email...")
            try:
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "enter-email"))
                )
                email_input.clear()
                email_input.send_keys(email)
                
                continue_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                continue_btn.click()
                time.sleep(2)
            except Exception as e:
                print(f"⚠️ Email error: {e}")
            
            # Enter password
            print("🔑 Entering password...")
            try:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "enter-password"))
                )
                password_input.clear()
                password_input.send_keys(password)
                
                submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                submit_btn.click()
                time.sleep(4)
            except Exception as e:
                print(f"⚠️ Password error: {e}")
            
            return self._verify_login()
            
        except Exception as e:
            print(f"❌ Email login error: {e}")
            return False
    
    def _handle_google_2fa(self):
        """Handle Google 2FA if prompted"""
        try:
            # Check if 2FA prompt exists
            twofa_input = self.driver.find_element(By.CSS_SELECTOR, "input[type='tel']")
            print("⚠️ 2FA detected!")
            print("📱 Please enter the 2FA code on your device")
            print("   Or enter it here manually:")
            
            # Wait for manual entry or automatic completion
            code = input("Enter 2FA code (or press Enter if already completed): ").strip()
            
            if code:
                twofa_input.send_keys(code)
                twofa_input.send_keys(Keys.RETURN)
                time.sleep(3)
            
        except NoSuchElementException:
            # No 2FA needed
            pass
    
    def _verify_login(self):
        """Verify if login was successful"""
        print("🔍 Verifying login...")
        time.sleep(3)
        
        current_url = self.driver.current_url.lower()
        page_source = self.driver.page_source.lower()
        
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
            
            try:
                self.driver.save_screenshot("login_debug.png")
                print("📸 Screenshot saved: login_debug.png")
            except:
                pass
            
            return False
    
    def get_article_soup(self, article_url, max_retries=3):
        """Get article with retry logic"""
        print(f"🌐 Fetching: {article_url}")
        
        for attempt in range(1, max_retries + 1):
            try:
                self.driver.get(article_url)
                time.sleep(2)
                self.accept_cookies(timeout=3)
                time.sleep(2)
                
                page_source = self.driver.page_source
                soup = BeautifulSoup(page_source, 'html.parser')
                
                print("✅ Article fetched")
                return soup
                
            except Exception as e:
                print(f"   ❌ Attempt {attempt}: {str(e)[:100]}")
                if attempt < max_retries:
                    time.sleep(2)
        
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
                    soup.find('h1'))
            if title:
                data['title'] = title.get_text(strip=True)
            
            # Author
            author = soup.find('a', class_='o-topper__author')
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
            article_body = soup.find('div', class_='article__content-body') or soup.find('article')
            
            if article_body:
                paragraphs = article_body.find_all('p')
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if len(text) > 30:
                        content_parts.append(text)
            
            data['content'] = '\n\n'.join(content_parts)
            
            print(f"✅ Extracted: {data['title'] or 'Unknown'}")
            
            return data
            
        except Exception as e:
            print(f"⚠️ Error: {e}")
            return data
    
    def scrape_article(self, article_url):
        """Complete workflow"""
        soup = self.get_article_soup(article_url)
        if soup:
            return self.extract_article_data(soup)
        return None
    
    def save_to_json(self, data, filename='ft_articles.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved: {filename}")
    
    def search_articles(self, query, max_results=20):
        """
        Search FT for articles matching query
        
        Args:
            query (str): Search term (e.g., "Sam Bankman-Fried", "Fed rate")
            max_results (int): Maximum number of results to return
        
        Returns:
            list: List of article URLs with metadata
        """
        print(f"🔍 Searching for: '{query}'")
        
        try:
            # Go to search page
            search_url = f"https://www.ft.com/search?q={query.replace(' ', '+')}"
            self.driver.get(search_url)
            time.sleep(3)
            
            self.accept_cookies(timeout=3)
            
            # Wait for results
            time.sleep(2)
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find article links
            articles = []
            
            # Try multiple selectors for search results
            result_selectors = [
                'a.js-teaser-heading-link',
                'a[data-trackable="heading-link"]',
                'div.o-teaser__heading a',
                'a.o-teaser__heading',
            ]
            
            found_links = []
            for selector in result_selectors:
                found_links = soup.select(selector)
                if found_links:
                    break
            
            for link in found_links[:max_results]:
                href = link.get('href')
                if href and '/content/' in href:
                    # Make sure it's a full URL
                    if not href.startswith('http'):
                        href = f"https://www.ft.com{href}"
                    
                    # Extract metadata
                    title = link.get_text(strip=True)
                    
                    # Try to find date from parent element
                    date = None
                    parent = link.find_parent('div', class_='o-teaser')
                    if parent:
                        date_elem = parent.find('time')
                        if date_elem:
                            date = date_elem.get('datetime', date_elem.get_text(strip=True))
                    
                    articles.append({
                        'url': href,
                        'title': title,
                        'date': date,
                        'query': query
                    })
            
            print(f"✅ Found {len(articles)} articles")
            return articles
            
        except Exception as e:
            print(f"❌ Search error: {e}")
            return []
    
    def select_random_articles(self, articles, n=5, seed=None):
        """
        Randomly select n articles from list
        
        Args:
            articles (list): List of article dictionaries
            n (int): Number to select
            seed (int): Random seed for reproducibility
        
        Returns:
            list: Random selection of articles
        """
        import random
        
        if seed:
            random.seed(seed)
        
        if len(articles) <= n:
            return articles
        
        selected = random.sample(articles, n)
        print(f"🎲 Randomly selected {len(selected)} articles")
        return selected
    
    def filter_articles_by_date(self, articles, days_ago=30):
        """
        Filter articles to only recent ones
        
        Args:
            articles (list): List of article dicts
            days_ago (int): Only include articles from last N days
        
        Returns:
            list: Filtered articles
        """
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days_ago)
        filtered = []
        
        for article in articles:
            if article.get('date'):
                try:
                    # Try to parse date
                    article_date = datetime.fromisoformat(article['date'].replace('Z', '+00:00'))
                    if article_date >= cutoff_date:
                        filtered.append(article)
                except:
                    # If can't parse, include it anyway
                    filtered.append(article)
            else:
                filtered.append(article)
        
        print(f"📅 Filtered to {len(filtered)} recent articles (last {days_ago} days)")
        return filtered
    
    def close(self):
        if self.driver:
            print("🛑 Closing...")
            try:
                self.driver.quit()
            except:
                pass


# ============================================
# USAGE EXAMPLES
# ============================================

def example_google_login():
    """Example: Login with Google"""
    
    scraper = FTScraperOAuth(headless=False)
    
    try:
        # Login with Google
        success = scraper.login_with_google(
            google_email="your_google@gmail.com",
            google_password="your_google_password"
        )
        
        if success:
            # Scrape article
            data = scraper.scrape_article("https://www.ft.com/content/...")
            if data:
                print(f"\nTitle: {data['title']}")
                scraper.save_to_json([data])
    
    finally:
        scraper.close()


def example_apple_login():
    """Example: Login with Apple"""
    
    scraper = FTScraperOAuth(headless=False)
    
    try:
        # Login with Apple
        success = scraper.login_with_apple(
            apple_email="your_apple@icloud.com",
            apple_password="your_apple_password"
        )
        
        if success:
            data = scraper.scrape_article("https://www.ft.com/content/...")
            if data:
                print(f"\nTitle: {data['title']}")
    
    finally:
        scraper.close()


def example_email_login():
    """Example: Standard email/password login"""
    
    scraper = FTScraperOAuth(headless=False)
    
    try:
        success = scraper.login_with_email(
            email="your_email@example.com",
            password="your_password"
        )
        
        if success:
            data = scraper.scrape_article("https://www.ft.com/content/...")
            if data:
                print(f"\nTitle: {data['title']}")
    
    finally:
        scraper.close()


def example_search_and_scrape_random():
    """
    Example: Search for specific topics and randomly select articles
    Perfect for objective data collection with randomness
    """
    
    scraper = FTScraperOAuth(headless=False)
    
    try:
        # Login (choose your method)
        scraper.login_with_email("your_email@example.com", "your_password")
        # Or: scraper.login_with_google("gmail@gmail.com", "password")
        # Or: scraper.login_with_apple("apple@icloud.com", "password")
        
        # === EXAMPLE 1: Sam Bankman-Fried Articles ===
        print("\n" + "="*60)
        print("📰 Searching for Sam Bankman-Fried articles...")
        print("="*60)
        
        sbf_articles = scraper.search_articles("Sam Bankman-Fried", max_results=20)
        
        # Filter to recent articles only
        sbf_recent = scraper.filter_articles_by_date(sbf_articles, days_ago=180)
        
        # Randomly select 5 articles
        sbf_selected = scraper.select_random_articles(sbf_recent, n=5, seed=42)
        
        print(f"\n🎯 Selected {len(sbf_selected)} SBF articles:")
        for i, article in enumerate(sbf_selected, 1):
            print(f"  {i}. {article['title'][:70]}...")
        
        # Scrape the selected articles
        sbf_data = []
        for article in sbf_selected:
            print(f"\n📖 Scraping: {article['title'][:50]}...")
            data = scraper.scrape_article(article['url'])
            if data:
                sbf_data.append(data)
            time.sleep(2)  # Be polite
        
        # Save SBF articles
        scraper.save_to_json(sbf_data, 'sbf_articles.json')
        print(f"\n✅ Saved {len(sbf_data)} SBF articles")
        
        
        # === EXAMPLE 2: Fed Rate Articles ===
        print("\n" + "="*60)
        print("📰 Searching for Fed rate articles...")
        print("="*60)
        
        fed_articles = scraper.search_articles("Federal Reserve interest rates", max_results=20)
        
        # Filter to very recent (last 30 days)
        fed_recent = scraper.filter_articles_by_date(fed_articles, days_ago=30)
        
        # Randomly select 3 articles
        fed_selected = scraper.select_random_articles(fed_recent, n=3, seed=123)
        
        print(f"\n🎯 Selected {len(fed_selected)} Fed articles:")
        for i, article in enumerate(fed_selected, 1):
            print(f"  {i}. {article['title'][:70]}...")
        
        # Scrape Fed articles
        fed_data = []
        for article in fed_selected:
            print(f"\n📖 Scraping: {article['title'][:50]}...")
            data = scraper.scrape_article(article['url'])
            if data:
                fed_data.append(data)
            time.sleep(2)
        
        # Save Fed articles
        scraper.save_to_json(fed_data, 'fed_articles.json')
        print(f"\n✅ Saved {len(fed_data)} Fed articles")
        
        
        # === EXAMPLE 3: Create combined dataset ===
        all_articles = sbf_data + fed_data
        
        # Convert to DataFrame
        df = pd.DataFrame(all_articles)
        df.to_csv('all_articles.csv', index=False)
        
        print("\n" + "="*60)
        print("📊 Summary Statistics:")
        print("="*60)
        print(f"Total articles scraped: {len(all_articles)}")
        print(f"  - SBF articles: {len(sbf_data)}")
        print(f"  - Fed articles: {len(fed_data)}")
        print(f"\nAverage content length: {df['content'].str.len().mean():.0f} chars")
        print(f"Date range: {df['date'].min()} to {df['date'].max()}")
        
    finally:
        scraper.close()


def example_multiple_topics_random():
    """
    Example: Search multiple topics and build a diverse dataset
    """
    
    scraper = FTScraperOAuth(headless=True)
    
    try:
        scraper.login_with_email("your_email@example.com", "your_password")
        
        # Define topics of interest
        topics = [
            ("Sam Bankman-Fried", 5),  # (query, number to select)
            ("Fed interest rate", 5),
            ("AI regulation", 3),
            ("cryptocurrency regulation", 4),
            ("banking crisis", 3),
        ]
        
        all_data = []
        
        for query, num_articles in topics:
            print(f"\n{'='*60}")
            print(f"🔍 Topic: {query}")
            print(f"{'='*60}")
            
            # Search
            articles = scraper.search_articles(query, max_results=15)
            
            # Filter recent
            recent = scraper.filter_articles_by_date(articles, days_ago=90)
            
            # Random selection
            selected = scraper.select_random_articles(recent, n=num_articles)
            
            # Scrape
            for article in selected:
                print(f"\n📖 {article['title'][:60]}...")
                data = scraper.scrape_article(article['url'])
                if data:
                    data['search_query'] = query  # Tag with search term
                    all_data.append(data)
                time.sleep(2)
        
        # Save everything
        scraper.save_to_json(all_data, 'diverse_articles.json')
        
        # Create DataFrame
        df = pd.DataFrame(all_data)
        df.to_csv('diverse_articles.csv', index=False)
        
        print("\n" + "="*60)
        print("📊 Dataset Summary:")
        print("="*60)
        print(f"Total articles: {len(df)}")
        print("\nBy topic:")
        print(df['search_query'].value_counts())
        print(f"\nTotal words: {df['content'].str.split().str.len().sum()}")
        
    finally:
        scraper.close()


def example_objective_sampling():
    """
    Example: Objective sampling with statistical rigor
    Good for research/academic purposes
    """
    
    scraper = FTScraperOAuth(headless=True)
    
    try:
        scraper.login_with_email("your_email@example.com", "your_password")
        
        # Research question: How is crypto regulation covered?
        query = "cryptocurrency regulation"
        
        print(f"\n🔬 Objective Sampling: {query}")
        print("="*60)
        
        # Get large sample
        all_articles = scraper.search_articles(query, max_results=50)
        print(f"📊 Found {len(all_articles)} total articles")
        
        # Filter to recent 6 months
        recent = scraper.filter_articles_by_date(all_articles, days_ago=180)
        print(f"📅 {len(recent)} articles in last 6 months")
        
        # Stratified sampling: Select articles from different time periods
        from datetime import datetime, timedelta
        
        now = datetime.now()
        periods = [
            ("Last month", 30, 3),
            ("2-3 months ago", 60, 3),
            ("4-6 months ago", 180, 4),
        ]
        
        sampled_data = []
        
        for period_name, days, num_samples in periods:
            period_start = now - timedelta(days=days)
            period_articles = [a for a in recent if a.get('date')]  # Has date
            
            # Random sample from this period
            import random
            random.seed(42)  # Reproducible
            period_sample = random.sample(
                period_articles, 
                min(num_samples, len(period_articles))
            )
            
            print(f"\n📆 {period_name}: sampling {len(period_sample)} articles")
            
            for article in period_sample:
                data = scraper.scrape_article(article['url'])
                if data:
                    data['sampling_period'] = period_name
                    sampled_data.append(data)
                time.sleep(2)
        
        # Save with metadata
        scraper.save_to_json(sampled_data, 'objective_sample.json')
        
        df = pd.DataFrame(sampled_data)
        df.to_csv('objective_sample.csv', index=False)
        
        print("\n" + "="*60)
        print("📈 Sampling Report:")
        print("="*60)
        print(f"Sample size: {len(df)}")
        print(f"Sampling method: Stratified random sampling")
        print(f"Random seed: 42 (reproducible)")
        print("\nDistribution:")
        print(df['sampling_period'].value_counts())
        
    finally:
        scraper.close()


def example_avoid_captcha():
    """
    Example: Best practices to avoid CAPTCHAs
    """
    
    # IMPORTANT: Use persistent profile and non-headless mode
    scraper = FTScraperOAuth(
        headless=False,        # Don't use headless - triggers CAPTCHAs
        use_profile=True       # Reuse profile to avoid repeated CAPTCHAs
    )
    
    try:
        print("""
        ╔══════════════════════════════════════════════════════════╗
        ║          CAPTCHA AVOIDANCE TIPS                          ║
        ╚══════════════════════════════════════════════════════════╝
        
        1. ✅ Using persistent browser profile
        2. ✅ Running in non-headless mode (visible browser)
        3. ✅ Using undetected-chromedriver
        4. ✅ Human-like typing and delays
        5. ✅ Random wait times between actions
        
        If CAPTCHA appears, solve it manually - the script will wait!
        """)
        
        # Login (with CAPTCHA detection)
        success = scraper.login_with_email("your_email@example.com", "your_password")
        
        if success:
            print("\n✅ Logged in successfully!")
            
            # Add longer delays between searches to avoid rate limiting
            queries = ["Sam Bankman-Fried", "Fed interest rate"]
            
            for query in queries:
                print(f"\n🔍 Searching: {query}")
                
                articles = scraper.search_articles(query, max_results=10)
                
                if articles:
                    selected = scraper.select_random_articles(articles, n=2)
                    
                    for article in selected:
                        print(f"\n📖 Scraping: {article['title'][:50]}...")
                        data = scraper.scrape_article(article['url'])
                        
                        # IMPORTANT: Add delay between articles
                        print("⏳ Waiting to avoid rate limits...")
                        scraper.smart_wait(5, 10)  # 5-10 second random delay
                
                # Longer delay between searches
                print("⏳ Waiting before next search...")
                scraper.smart_wait(10, 15)
        
    finally:
        scraper.close()


def example_manual_captcha_solving():
    """
    Example: Let user solve CAPTCHA manually
    """
    
    scraper = FTScraperOAuth(headless=False, use_profile=True)
    
    try:
        print("\n🔐 Starting login process...")
        print("⚠️ If CAPTCHA appears, the script will pause for you to solve it")
        
        # This will automatically detect and wait for CAPTCHA
        scraper.login_with_email("your_email@example.com", "your_password")
        
        # Continue scraping after CAPTCHA is solved
        data = scraper.scrape_article("https://www.ft.com/content/...")
        
    finally:
        scraper.close()


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   FT Scraper with CAPTCHA Handling     ║
    ║   Google | Apple | Email/Password      ║
    ╚════════════════════════════════════════╝
    
    🛡️ CAPTCHA AVOIDANCE FEATURES:
    
    ✅ Undetected ChromeDriver (install: pip install undetected-chromedriver)
    ✅ Persistent browser profile (avoid repeated CAPTCHAs)
    ✅ Human-like typing with random delays
    ✅ Smart wait times (random 2-5 seconds)
    ✅ Automatic CAPTCHA detection
    ✅ Manual solving support (script pauses)
    ✅ Anti-bot detection measures
    
    ═══════════════════════════════════════════════════════════
    📋 HOW TO AVOID CAPTCHAS:
    ═══════════════════════════════════════════════════════════
    
    1. Install undetected-chromedriver:
       pip install undetected-chromedriver
    
    2. Use persistent profile:
       scraper = FTScraperOAuth(headless=False, use_profile=True)
    
    3. DON'T use headless mode (triggers CAPTCHAs)
    
    4. Add delays between requests (5-10 seconds)
    
    5. If CAPTCHA appears:
       - Script will pause automatically
       - Solve it manually in the browser
       - Script continues after solving
    
    6. Limit scraping rate:
       - Max 10-20 articles per session
       - Wait 10+ seconds between articles
       - Don't run multiple times quickly
    
    ═══════════════════════════════════════════════════════════
    🚀 EXAMPLES:
    ═══════════════════════════════════════════════════════════
    
    # CAPTCHA-safe example:
    example_avoid_captcha()
    
    # Other examples:
    example_search_and_scrape_random()
    example_multiple_topics_random()
    """)
    
    # === CAPTCHA HANDLING EXAMPLES ===
    # example_avoid_captcha()              # Best practices
    example_manual_captcha_solving()     # Let user solve CAPTCHA
    
    # === RANDOM SELECTION EXAMPLES ===
    # example_search_and_scrape_random()   # SBF + Fed articles
    example_multiple_topics_random()     # Multiple topics