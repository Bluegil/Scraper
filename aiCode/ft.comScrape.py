import React, { useState } from 'react';
import { Lock, Key, Cookie, Code, AlertTriangle, CheckCircle, Globe } from 'lucide-react';

export default function LoginScrapingGuide() {
  const [activeTab, setActiveTab] = useState('sessions');

  const tabs = {
    sessions: {
      title: 'Session-Based Login',
      icon: <Cookie className="w-5 h-5" />,
      content: (
        <div className="space-y-4">
          <h3 className="text-xl font-semibold text-blue-600">Using Sessions (Most Common)</h3>
          <p className="text-gray-700">
            Sessions persist cookies automatically across requests, maintaining your logged-in state.
          </p>

          <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
            <div className="text-green-400"># Step 1: Import libraries</div>
            <div>import requests</div>
            <div>from bs4 import BeautifulSoup</div>
            <div className="mt-3 text-green-400"># Step 2: Create a session</div>
            <div>session = requests.Session()</div>
            <div className="mt-3 text-green-400"># Step 3: Get the login page (to extract CSRF tokens)</div>
            <div>login_url = "https://accounts.ft.com/login?location=https%3A%2F%2Fwww.ft.com"</div>
            <div>response = session.get(login_url)</div>
            <div>soup = BeautifulSoup(response.text, 'html.parser')</div>
            <div className="mt-3 text-green-400"># Step 4: Extract hidden fields (like CSRF token)</div>
            <div>csrf_token = soup.find('input', &#123;'name': 'csrf_token'&#125;)['value']</div>
            <div className="mt-3 text-green-400"># Step 5: Prepare login data</div>
            <div>login_data = &#123;</div>
            <div className="ml-4">'edghunt01@gmail.com': 'your_username',</div>
            <div className="ml-4">'SafeBet24': 'your_password',</div>
            <div className="ml-4">'csrf_token': csrf_token  <span className="text-gray-400"># If needed</span></div>
            <div>&#125;</div>
            <div className="mt-3 text-green-400"># Step 6: Post login credentials</div>
            <div>response = session.post(login_url, data=login_data)</div>
            <div className="mt-3 text-green-400"># Step 7: Check if login was successful</div>
            <div>if "Welcome" in response.text:</div>
            <div className="ml-4">print("Login successful!")</div>
            <div className="mt-3 text-green-400"># Step 8: Now scrape protected pages</div>
            <div>protected_page = session.get("https://www.ft.com/content/598c3bfc-008c-438f-837c-f7ec73a993f6")</div>
            <div>soup = BeautifulSoup(protected_page.text, 'html.parser')</div>
            <div className="mt-3 text-green-400"># Extract your data...</div>
            <div>data = soup.find('div', class_='user-data')</div>
          </div>

          <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
            <p className="text-sm font-semibold mb-2"> Key Points:</p>
            <ul className="text-sm space-y-1 text-gray-700">
              <li>Use the same <code className="bg-gray-200 px-1 rounded">session</code> object for all requests</li>
              <li>Cookies are automatically stored and sent with each request</li>
              <li>Always GET the login page first to extract hidden tokens</li>
            </ul>
          </div>
        </div>
      )
    },
    forms: {
      title: 'Form Analysis',
      icon: <Code className="w-5 h-5" />,
      content: (
        <div className="space-y-4">
          <h3 className="text-xl font-semibold text-blue-600">Analyzing Login Forms</h3>
          
          <div className="space-y-4">
            <div>
              <h4 className="font-semibold mb-2">Step 1: Find the Form</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div>response = requests.get("https://example.com/login")</div>
                <div>soup = BeautifulSoup(response.text, 'html.parser')</div>
                <div className="mt-2 text-green-400"># Find the login form</div>
                <div>form = soup.find('form', &#123;'id': 'login-form'&#125;)</div>
                <div><span className="text-gray-400"># Or by action attribute</span></div>
                <div>form = soup.find('form', &#123;'action': '/login'&#125;)</div>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Step 2: Extract All Input Fields</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div>login_data = &#123;&#125;</div>
                <div className="mt-2 text-green-400"># Get all input fields</div>
                <div>inputs = form.find_all('input')</div>
                <div>for input_field in inputs:</div>
                <div className="ml-4">name = input_field.get('name')</div>
                <div className="ml-4">value = input_field.get('value', '')</div>
                <div className="ml-4">if name:</div>
                <div className="ml-8">login_data[name] = value</div>
                <div className="mt-2 text-green-400"># Override with your credentials</div>
                <div>login_data['username'] = 'your_username'</div>
                <div>login_data['password'] = 'your_password'</div>
                <div className="mt-2">print(login_data)  <span className="text-gray-400"># See what will be sent</span></div>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Step 3: Get Form Action URL</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div>from urllib.parse import urljoin</div>
                <div className="mt-2">action = form.get('action')</div>
                <div>method = form.get('method', 'post').lower()</div>
                <div className="mt-2 text-green-400"># Create full URL</div>
                <div>base_url = "https://example.com"</div>
                <div>post_url = urljoin(base_url, action)</div>
                <div className="mt-2">print(f"Will POST to: &#123;post_url&#125;")</div>
              </div>
            </div>
          </div>

          <div className="bg-yellow-50 border-l-4 border-yellow-500 p-4 rounded">
            <p className="text-sm font-semibold mb-2">⚠️ Common Hidden Fields:</p>
            <ul className="text-sm space-y-1 text-gray-700">
              <li>• <code className="bg-gray-200 px-1 rounded">csrf_token</code> or <code className="bg-gray-200 px-1 rounded">_token</code></li>
              <li>• <code className="bg-gray-200 px-1 rounded">authenticity_token</code> (Rails)</li>
              <li>• <code className="bg-gray-200 px-1 rounded">__RequestVerificationToken</code> (.NET)</li>
              <li>• <code className="bg-gray-200 px-1 rounded">_csrf</code> or <code className="bg-gray-200 px-1 rounded">csrfmiddlewaretoken</code> (Django)</li>
            </ul>
          </div>
        </div>
      )
    },
    headers: {
      title: 'Headers & Cookies',
      icon: <Key className="w-5 h-5" />,
      content: (
        <div className="space-y-4">
          <h3 className="text-xl font-semibold text-blue-600">Advanced: Headers & Manual Cookies</h3>

          <div className="space-y-4">
            <div>
              <h4 className="font-semibold mb-2">Setting Custom Headers</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div>headers = &#123;</div>
                <div className="ml-4">'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',</div>
                <div className="ml-4">'Accept': 'text/html,application/xhtml+xml',</div>
                <div className="ml-4">'Accept-Language': 'en-US,en;q=0.9',</div>
                <div className="ml-4">'Referer': 'https://example.com/login',</div>
                <div className="ml-4">'Origin': 'https://example.com'</div>
                <div>&#125;</div>
                <div className="mt-2">session.headers.update(headers)</div>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Manual Cookie Management</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div className="text-green-400"># Extract cookies from response</div>
                <div>response = session.post(login_url, data=login_data)</div>
                <div>cookies = session.cookies.get_dict()</div>
                <div>print(cookies)  <span className="text-gray-400"># See what cookies were set</span></div>
                <div className="mt-3 text-green-400"># Manually set cookies (if needed)</div>
                <div>session.cookies.set('session_id', 'abc123', domain='example.com')</div>
                <div className="mt-3 text-green-400"># Or use a cookie jar</div>
                <div>from http.cookiejar import CookieJar</div>
                <div>jar = CookieJar()</div>
                <div>session = requests.Session()</div>
                <div>session.cookies = jar</div>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Verify Login Success</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div>response = session.post(login_url, data=login_data)</div>
                <div className="mt-2 text-green-400"># Method 1: Check response URL</div>
                <div>if response.url == "https://example.com/dashboard":</div>
                <div className="ml-4">print("Redirected - login successful")</div>
                <div className="mt-2 text-green-400"># Method 2: Check for specific text</div>
                <div>if "logout" in response.text.lower():</div>
                <div className="ml-4">print("Login successful")</div>
                <div className="mt-2 text-green-400"># Method 3: Check status code</div>
                <div>if response.status_code == 200:</div>
                <div className="ml-4">print("Request successful")</div>
                <div className="mt-2 text-green-400"># Method 4: Look for error messages</div>
                <div>soup = BeautifulSoup(response.text, 'html.parser')</div>
                <div>error = soup.find('div', class_='error-message')</div>
                <div>if not error:</div>
                <div className="ml-4">print("No errors - likely successful")</div>
              </div>
            </div>
          </div>
        </div>
      )
    },
    oauth: {
      title: 'API Tokens & OAuth',
      icon: <Lock className="w-5 h-5" />,
      content: (
        <div className="space-y-4">
          <h3 className="text-xl font-semibold text-blue-600">Token-Based Authentication</h3>
          <p className="text-gray-700">
            Many modern sites use API tokens or OAuth instead of form-based login.
          </p>

          <div className="space-y-4">
            <div>
              <h4 className="font-semibold mb-2">Bearer Token Authentication</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div className="text-green-400"># Get token from API</div>
                <div>auth_url = "https://api.example.com/auth/login"</div>
                <div>credentials = &#123;</div>
                <div className="ml-4">'username': 'user',</div>
                <div className="ml-4">'password': 'pass'</div>
                <div>&#125;</div>
                <div className="mt-2">response = requests.post(auth_url, json=credentials)</div>
                <div>token = response.json()['access_token']</div>
                <div className="mt-3 text-green-400"># Use token in subsequent requests</div>
                <div>headers = &#123;</div>
                <div className="ml-4">'Authorization': f'Bearer &#123;token&#125;'</div>
                <div>&#125;</div>
                <div className="mt-2">data = requests.get("https://api.example.com/data", headers=headers)</div>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">API Key Authentication</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div className="text-green-400"># Method 1: In headers</div>
                <div>headers = &#123;</div>
                <div className="ml-4">'X-API-Key': 'your_api_key_here'</div>
                <div>&#125;</div>
                <div>response = requests.get(url, headers=headers)</div>
                <div className="mt-3 text-green-400"># Method 2: In query parameters</div>
                <div>params = &#123;</div>
                <div className="ml-4">'api_key': 'your_api_key_here'</div>
                <div>&#125;</div>
                <div>response = requests.get(url, params=params)</div>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Basic Authentication</h4>
              <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1">
                <div>from requests.auth import HTTPBasicAuth</div>
                <div className="mt-2">response = requests.get(</div>
                <div className="ml-4">url,</div>
                <div className="ml-4">auth=HTTPBasicAuth('username', 'password')</div>
                <div>)</div>
                <div className="mt-3 text-green-400"># Or shorthand</div>
                <div>response = requests.get(url, auth=('username', 'password'))</div>
              </div>
            </div>
          </div>

          <div className="bg-green-50 border-l-4 border-green-500 p-4 rounded">
            <p className="text-sm font-semibold mb-2">✅ When to Use APIs Instead:</p>
            <ul className="text-sm space-y-1 text-gray-700">
              <li>• Always check if the site offers an official API</li>
              <li>• APIs are more stable and have better documentation</li>
              <li>• You won't violate Terms of Service</li>
              <li>• Much easier to maintain long-term</li>
            </ul>
          </div>
        </div>
      )
    },
    complete: {
      title: 'Complete Example',
      icon: <CheckCircle className="w-5 h-5" />,
      content: (
        <div className="space-y-4">
          <h3 className="text-xl font-semibold text-blue-600">Full Working Example</h3>

          <div className="bg-gray-800 text-white p-4 rounded font-mono text-sm space-y-1 overflow-x-auto">
            <div>import requests</div>
            <div>from bs4 import BeautifulSoup</div>
            <div>import time</div>
            <div className="mt-3">class WebsiteScraper:</div>
            <div className="ml-4">def __init__(self, base_url):</div>
            <div className="ml-8">self.base_url = base_url</div>
            <div className="ml-8">self.session = requests.Session()</div>
            <div className="ml-8">self.session.headers.update(&#123;</div>
            <div className="ml-12">'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'</div>
            <div className="ml-8">&#125;)</div>
            <div className="mt-3 ml-4">def login(self, username, password):</div>
            <div className="ml-8 text-green-400"># Step 1: Get login page</div>
            <div className="ml-8">login_url = f"&#123;self.base_url&#125;/login"</div>
            <div className="ml-8">response = self.session.get(login_url)</div>
            <div className="ml-8">soup = BeautifulSoup(response.text, 'html.parser')</div>
            <div className="mt-2 ml-8 text-green-400"># Step 2: Extract CSRF token</div>
            <div className="ml-8">csrf = soup.find('input', &#123;'name': 'csrf_token'&#125;)</div>
            <div className="ml-8">csrf_token = csrf['value'] if csrf else None</div>
            <div className="mt-2 ml-8 text-green-400"># Step 3: Prepare login data</div>
            <div className="ml-8">login_data = &#123;</div>
            <div className="ml-12">'username': username,</div>
            <div className="ml-12">'password': password</div>
            <div className="ml-8">&#125;</div>
            <div className="ml-8">if csrf_token:</div>
            <div className="ml-12">login_data['csrf_token'] = csrf_token</div>
            <div className="mt-2 ml-8 text-green-400"># Step 4: Submit login</div>
            <div className="ml-8">response = self.session.post(login_url, data=login_data)</div>
            <div className="mt-2 ml-8 text-green-400"># Step 5: Verify login</div>
            <div className="ml-8">if "dashboard" in response.url or "welcome" in response.text.lower():</div>
            <div className="ml-12">print("✅ Login successful!")</div>
            <div className="ml-12">return True</div>
            <div className="ml-8">else:</div>
            <div className="ml-12">print("❌ Login failed!")</div>
            <div className="ml-12">return False</div>
            <div className="mt-3 ml-4">def scrape_page(self, page_url):</div>
            <div className="ml-8 text-green-400"># Scrape a protected page</div>
            <div className="ml-8">response = self.session.get(page_url)</div>
            <div className="ml-8">soup = BeautifulSoup(response.text, 'html.parser')</div>
            <div className="ml-8">return soup</div>
            <div className="mt-3 ml-4">def extract_data(self, soup):</div>
            <div className="ml-8 text-green-400"># Extract your data</div>
            <div className="ml-8">data = []</div>
            <div className="ml-8">items = soup.find_all('div', class_='data-item')</div>
            <div className="ml-8">for item in items:</div>
            <div className="ml-12">title = item.find('h2').text.strip()</div>
            <div className="ml-12">content = item.find('p').text.strip()</div>
            <div className="ml-12">data.append(&#123;'title': title, 'content': content&#125;)</div>
            <div className="ml-8">return data</div>
            <div className="mt-3 text-green-400"># Usage</div>
            <div>scraper = WebsiteScraper("https://example.com")</div>
            <div>if scraper.login("username", "password"):</div>
            <div className="ml-4">soup = scraper.scrape_page("https://example.com/protected")</div>
            <div className="ml-4">data = scraper.extract_data(soup)</div>
            <div className="ml-4">print(data)</div>
          </div>
        </div>
      )
    },
    troubleshooting: {
      title: 'Troubleshooting',
      icon: <AlertTriangle className="w-5 h-5" />,
      content: (
        <div className="space-y-4">
          <h3 className="text-xl font-semibold text-blue-600">Common Issues & Solutions</h3>

          <div className="space-y-4">
            {[
              {
                problem: "Login works in browser but not in script",
                solution: "The site may be checking User-Agent or other headers. Copy headers from your browser's Developer Tools (Network tab) and add them to your requests."
              },
              {
                problem: "Getting redirected back to login page",
                solution: "Make sure you're using a Session object to maintain cookies. Check if there's a CSRF token or other hidden fields you're missing."
              },
              {
                problem: "CSRF token errors",
                solution: "Always GET the login page first to extract the CSRF token, then include it in your POST request. The token may be in a hidden input field or meta tag."
              },
              {
                problem: "Cloudflare or bot detection",
                solution: "Sites using Cloudflare or bot protection may block automated requests. Consider using selenium/playwright for JavaScript-heavy sites, or look for an official API."
              },
              {
                problem: "Two-factor authentication (2FA)",
                solution: "If the site requires 2FA, you may need to manually handle the second factor or use API tokens/app passwords if available."
              },
              {
                problem: "JavaScript-rendered content",
                solution: "If the login form or content is loaded with JavaScript, use Selenium or Playwright instead of requests+BeautifulSoup."
              }
            ].map((item, idx) => (
              <div key={idx} className="border-l-4 border-orange-500 bg-orange-50 p-4 rounded">
                <h4 className="font-semibold text-gray-800 mb-2">❌ {item.problem}</h4>
                <p className="text-sm text-gray-700">✅ <strong>Solution:</strong> {item.solution}</p>
              </div>
            ))}
          </div>

          <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded">
            <h4 className="font-semibold text-red-800 mb-2">🚨 Legal & Ethical Considerations</h4>
            <ul className="text-sm space-y-1 text-gray-700">
              <li>• Always read and comply with Terms of Service</li>
              <li>• Never share or expose login credentials</li>
              <li>• Use your own account, not others'</li>
              <li>• Respect rate limits and add delays</li>
              <li>• Consider GDPR and privacy regulations</li>
              <li>• Check for official APIs first - they're usually preferred</li>
            </ul>
          </div>
        </div>
      )
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-blue-100 p-6">
      <div className="max-w-6xl mx-auto">
        <header className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-2">
            <Lock className="w-10 h-10 text-purple-600" />
            <h1 className="text-4xl font-bold text-gray-800">
              Web Scraping with Login
            </h1>
          </div>
          <p className="text-gray-600">Complete guide to authenticated web scraping</p>
        </header>

        {/* Tab Navigation */}
        <div className="bg-white rounded-lg shadow-md mb-6 overflow-x-auto">
          <div className="flex">
            {Object.entries(tabs).map(([key, tab]) => (
              <button
                key={key}
                onClick={() => setActiveTab(key)}
                className={`flex items-center gap-2 px-6 py-4 font-medium transition-colors whitespace-nowrap ${
                  activeTab === key
                    ? 'bg-purple-500 text-white'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                {tab.icon}
                <span>{tab.title}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Content Area */}
        <div className="bg-white rounded-lg shadow-md p-8">
          {tabs[activeTab].content}
        </div>

        {/* Quick Tips Footer */}
        <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-blue-100 p-4 rounded-lg">
            <h4 className="font-semibold text-blue-800 mb-2">💡 Pro Tip</h4>
            <p className="text-sm text-gray-700">Use browser DevTools Network tab to see exactly what data is being sent during login</p>
          </div>
          <div className="bg-green-100 p-4 rounded-lg">
            <h4 className="font-semibold text-green-800 mb-2">🔍 Debugging</h4>
            <p className="text-sm text-gray-700">Print response.text and response.cookies to see what you're actually getting back</p>
          </div>
          <div className="bg-purple-100 p-4 rounded-lg">
            <h4 className="font-semibold text-purple-800 mb-2">⚡ Speed</h4>
            <p className="text-sm text-gray-700">Reuse the same session across multiple pages to avoid logging in repeatedly</p>
          </div>
        </div>
      </div>
    </div>
  );
}