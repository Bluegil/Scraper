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
    
    def __init__(self, headless=False):
        print("🚀 Initializing FT Scraper with OAuth support...")
        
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
        
        # IMPORTANT: Keep user data to persist logins
        # This allows reusing Google/Apple sessions
        # options.add_argument('--user-data-dir=/tmp/chrome-profile')
        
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
            from selenium import webdriver
            self.driver = webdriver.Chrome(options=options)
        
        self.driver.set_page_load_timeout(30)
        self.driver.implicitly_wait(5)
        
        print("✅ Browser initialized")
    
    def accept_cookies(self, timeout=10):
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
            time.sleep(2)
            self.accept_cookies(timeout=5)
            
            # Click Sign In
            print("📝 Looking for Sign In...")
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
            time.sleep(3)
            
            # Now we're on Google's login page
            print("📧 Entering Google email...")
            
            # Switch to Google OAuth window if popup
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[-1])
            
            # Enter email
            try:
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email']"))
                )
                email_input.clear()
                email_input.send_keys(google_email)
                email_input.send_keys(Keys.RETURN)
                time.sleep(3)
            except Exception as e:
                print(f"⚠️ Email entry error: {e}")
            
            # Enter password
            print("🔑 Entering Google password...")
            try:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
                )
                password_input.clear()
                password_input.send_keys(google_password)
                password_input.send_keys(Keys.RETURN)
                time.sleep(4)
            except Exception as e:
                print(f"⚠️ Password entry error: {e}")
            
            # Handle 2FA if needed
            self._handle_google_2fa()
            
            # Wait for redirect back to FT
            print("⏳ Waiting for OAuth redirect...")
            time.sleep(5)
            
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
            google_email="edghunt01@gmail.com",
            google_password="your_password_here"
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
            email="edghunt01@gmail.com",
            password="SafeBet24"
        )
        
        if success:
            data = scraper.scrape_article("https://www.ft.com/content/...")
            if data:
                print(f"\nTitle: {data['title']}")
    
    finally:
        scraper.close()


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   FT Scraper with OAuth Support        ║
    ║   Google | Apple | Email/Password      ║
    ╚════════════════════════════════════════╝
    
    Choose your login method:
    1. login_with_google()  - Google OAuth
    2. login_with_apple()   - Apple Sign In
    3. login_with_email()   - Standard login
    
    Uncomment the example you want to use!
    """)
    
    # Uncomment one:
    #example_google_login()
    # example_apple_login()
    example_email_login()