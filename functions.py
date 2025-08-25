# functions.py
import os
import json
import time
from config import *
import csv
from typing import Optional, List, Dict, Any
from selenium.common.exceptions import WebDriverException
import logging
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException

try:
    import undetected_chromedriver as uc
except Exception:
    uc = None

def start_browser():
    """Try local ChromeDriver first, if fails use WebDriverManager."""
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # Use provided profile if set
    if PROFILE_PATH:
        options.add_argument(f"--user-data-dir={PROFILE_PATH}")

    driver = None
    driver = None
    # Prefer undetected_chromedriver if available
    if uc is not None:
        try:
            print("Trying undetected_chromedriver (uc)...")
            driver = uc.Chrome(options=options)
            print("✅ undetected_chromedriver started successfully.")
        except Exception as e:
            print(f"❌ uc failed: {e}")

    if driver is None:
        try:
            # 1️⃣ First try: Use local ChromeDriver
            print("Trying local ChromeDriver...")
            driver = webdriver.Chrome(service=Service(LOCAL_CHROMEDRIVER_PATH), options=options)
            print("✅ Local ChromeDriver started successfully.")
        except Exception as e:
            print(f"❌ Local ChromeDriver failed: {e}")
            print("➡️ Falling back to WebDriverManager...")
            # 2️⃣ Fallback: WebDriverManager
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
            print("✅ WebDriverManager installed ChromeDriver successfully.")

    try:
        driver.get(URL)
        print(f"Opened website: {URL}")

        # Wait and click initial button if present, else skip
        try:
            wait = WebDriverWait(driver, 7)
            button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/div/div/div[1]/div[2]/a[2]")))
            button.click()
            print("✅ Clicked the initial popup/button successfully.")
        except Exception:
            print("ℹ️ Initial popup/button not found, continuing to login process.")

    except Exception as e:
        print(f"❌ Error while loading page or clicking button: {e}")

    return driver



def is_logged_in(driver):
    try:
        account_text = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//button[@id='account-menu-account-button']/span"))
        ).text.strip()
        return account_text != "Account"
    except Exception:
        return False

def handle_manual_login(driver):
    input("🔐 Please log in manually in the browser, then press Enter to continue...")
    if is_logged_in(driver):
        print("✅ Manual login detected.")
        # save_cookies requires a path; use the configured cookie_path from config
        try:
            save_cookies(driver, cookie_path)
        except Exception:
            # fallback: attempt to save to default filename
            save_cookies(driver, 'cookies.json')
    else:
        print("❌ Manual login failed. Exiting.")
        raise Exception("Manual login unsuccessful.")

def attempt_login_with_credentials(driver, cookie_path: str = None):
    wait = WebDriverWait(driver, 15)

    try:
        account_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='account-menu-account-button']/span")))
        account_button.click()
        print("✅ Clicked on Account button.")

        signin_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/site/customer/myaccount' and contains(text(), 'Account')]")))
        signin_link.click()
        print("✅ Clicked on Sign In link.")

        signin_button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div[2]/div/div/div/div[1]/div[1]/span/a[1]")))
        signin_button.click()
        print("✅ Clicked on Sign In button.")

        email_input = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@id='fld-e']")))
        email_input.send_keys(Email)
        print("✅ Entered email.")

        submit_email = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".cia-form button[type='submit']")))
        submit_email.click()
        print("✅ Submitted email.")

        password_radio = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@id='password-radio']")))
        password_radio.click()
        print("✅ Selected password option.")

        password_input = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@id='fld-p1']")))
        password_input.send_keys(Password)
        print("✅ Entered password.")

        final_submit = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']")))
        final_submit.click()
        print("✅ Submitted login form.")

        # Wait a bit and check for login error
        time.sleep(5)

        # Check for login error alert
        try:
            error_element = driver.find_element(By.XPATH, "//div[contains(@class,'c-alert-error')]")
            if error_element.is_displayed():
                print("❌ Login failed due to incorrect credentials.")
                return False
        except:
            pass

        if is_logged_in(driver):
            print("✅ Logged in successfully with credentials.")
            # Save cookies if a path was provided or fallback
            try:
                if cookie_path:
                    save_cookies(driver, cookie_path)
                else:
                    save_cookies(driver, 'cookies.json')
            except Exception:
                pass
            return True
        else:
            print("❌ Login did not succeed.")
            return False

    except Exception as e:
        print(f"❌ Exception during credential login: {e}")
        return False


def is_logged_in(driver):
    try:
        account_text = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//button[@id='account-menu-account-button']/span"))
        ).text.strip()
        return account_text != "Account"
    except Exception:
        return False

def handle_manual_login(driver):
    input("🔐 Please log in manually in the browser, then press Enter to continue...")
    if is_logged_in(driver):
        print("✅ Manual login detected.")
        # save_cookies requires a path; use the configured cookie_path from config
        try:
            save_cookies(driver, cookie_path)
        except Exception:
            # fallback: attempt to save to default filename
            save_cookies(driver, 'cookies.json')
    else:
        print("❌ Manual login failed. Exiting.")
        raise Exception("Manual login unsuccessful.")

def attempt_login_with_credentials(driver, cookie_path: str = None):
    wait = WebDriverWait(driver, 15)

    try:
        account_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='account-menu-account-button']/span")))
        account_button.click()
        print("✅ Clicked on Account button.")

        signin_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/site/customer/myaccount' and contains(text(), 'Account')]")))
        signin_link.click()
        print("✅ Clicked on Sign In link.")

        signin_button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div[2]/div/div/div/div[1]/div[1]/span/a[1]")))
        signin_button.click()
        print("✅ Clicked on Sign In button.")

        email_input = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@id='fld-e']")))
        email_input.send_keys(Email)
        print("✅ Entered email.")

        submit_email = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".cia-form button[type='submit']")))
        submit_email.click()
        print("✅ Submitted email.")

        password_radio = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@id='password-radio']")))
        password_radio.click()
        print("✅ Selected password option.")

        password_input = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@id='fld-p1']")))
        password_input.send_keys(Password)
        print("✅ Entered password.")

        final_submit = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']")))
        final_submit.click()
        print("✅ Submitted login form.")

        # Wait a bit and check for login error
        time.sleep(5)

        # Check for login error alert
        try:
            error_element = driver.find_element(By.XPATH, "//div[contains(@class,'c-alert-error')]")
            if error_element.is_displayed():
                print("❌ Login failed due to incorrect credentials.")
                return False
        except:
            pass

        if is_logged_in(driver):
            print("✅ Logged in successfully with credentials.")
            # Save cookies if a path was provided or fallback
            try:
                if cookie_path:
                    save_cookies(driver, cookie_path)
                else:
                    save_cookies(driver, 'cookies.json')
            except Exception:
                pass
            return True
        else:
            print("❌ Login did not succeed.")
            return False

    except Exception as e:
        print(f"❌ Exception during credential login: {e}")
        return False



def save_cookies(driver, cookie_path: str, domain_filter: Optional[str] = None) -> bool:
    """
    Save cookies from the WebDriver to a JSON file.
    
    Args:
        driver: WebDriver instance
        cookie_path: Path to save cookies file
        domain_filter: Optional domain to filter cookies (e.g., '.example.com')
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Get all cookies from the driver
        cookies = driver.get_cookies()
        
        # Filter cookies by domain if specified
        if domain_filter:
            cookies = [cookie for cookie in cookies if domain_filter in cookie.get('domain', '')]
        
        # Create parent directory if cookie_path contains one
        parent_dir = os.path.dirname(cookie_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        
        # Add metadata
        cookie_data = {
            'cookies': cookies,
            'saved_at': driver.execute_script("return new Date().toISOString();"),
            'current_url': driver.current_url,
            'domain_filter': domain_filter
        }
        
        # Save to file with proper encoding
        with open(cookie_path, 'w', encoding='utf-8') as file:
            json.dump(cookie_data, file, indent=2, ensure_ascii=False)
        
        print(f"✅ Successfully saved {len(cookies)} cookies to {cookie_path}")
        return True
        
    except WebDriverException as e:
        print(f"❌ WebDriver error while saving cookies: {e}")
        return False
    except (IOError, OSError) as e:
        print(f"❌ File system error while saving cookies: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error while saving cookies: {e}")
        return False


def load_cookies(driver, cookie_path: str, navigate_to_domain: bool = True) -> bool:
    """
    Load cookies from a JSON file into the WebDriver.
    
    Args:
        driver: WebDriver instance
        cookie_path: Path to cookies file
        navigate_to_domain: Whether to navigate to the domain before adding cookies
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not os.path.exists(cookie_path):
        print(f"ℹ️ No cookies file found at {cookie_path}")
        return False
    
    try:
        # Read cookie data
        with open(cookie_path, 'r', encoding='utf-8') as file:
            cookie_data = json.load(file)
        
        # Handle both old format (direct list) and new format (dict with metadata)
        if isinstance(cookie_data, list):
            cookies = cookie_data
            print("ℹ️ Loading cookies from old format")
        else:
            cookies = cookie_data.get('cookies', [])
            saved_at = cookie_data.get('saved_at', 'Unknown')
            print(f"ℹ️ Loading cookies saved at: {saved_at}")
        
        if not cookies:
            print("⚠️ No cookies found in file")
            return False
        
        # Track success/failure
        loaded_count = 0
        failed_count = 0
        
        # Get current domain for validation
        current_domain = None
        try:
            current_url = driver.current_url
            if current_url and current_url != 'data:,':
                current_domain = driver.execute_script("return window.location.hostname;")
        except:
            pass
        
        for cookie in cookies:
            try:
                # Validate cookie structure
                if not isinstance(cookie, dict) or 'name' not in cookie:
                    print(f"⚠️ Skipping invalid cookie: {cookie}")
                    failed_count += 1
                    continue
                
                # Check if we need to navigate to the cookie's domain
                cookie_domain = cookie.get('domain', '').lstrip('.')
                if navigate_to_domain and cookie_domain and current_domain != cookie_domain:
                    try:
                        # Navigate to the cookie's domain
                        protocol = 'https' if cookie.get('secure', False) else 'http'
                        driver.get(f"{protocol}://{cookie_domain}")
                        current_domain = cookie_domain
                        print(f"🌐 Navigated to {cookie_domain}")
                    except Exception as e:
                        print(f"⚠️ Could not navigate to {cookie_domain}: {e}")
                
                # Clean cookie data - remove fields that might cause issues
                clean_cookie = {
                    'name': cookie['name'],
                    'value': cookie['value'],
                    'domain': cookie.get('domain'),
                    'path': cookie.get('path', '/'),
                    'secure': cookie.get('secure', False),
                    'httpOnly': cookie.get('httpOnly', False)
                }
                
                # Add expiry if present and valid
                if 'expiry' in cookie and isinstance(cookie['expiry'], (int, float)):
                    clean_cookie['expiry'] = int(cookie['expiry'])
                
                # Remove None values
                clean_cookie = {k: v for k, v in clean_cookie.items() if v is not None}
                
                # Add cookie to driver
                driver.add_cookie(clean_cookie)
                loaded_count += 1
                
            except WebDriverException as e:
                print(f"⚠️ Failed to add cookie '{cookie.get('name', 'unknown')}': {e}")
                failed_count += 1
                continue
            except Exception as e:
                print(f"⚠️ Unexpected error adding cookie '{cookie.get('name', 'unknown')}': {e}")
                failed_count += 1
                continue
        
        # Report results
        total_cookies = len(cookies)
        if loaded_count > 0:
            print(f"✅ Successfully loaded {loaded_count}/{total_cookies} cookies")
        if failed_count > 0:
            print(f"⚠️ Failed to load {failed_count}/{total_cookies} cookies")
        
        return loaded_count > 0
        
    except (IOError, OSError) as e:
        print(f"❌ File system error while loading cookies: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in cookies file: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error while loading cookies: {e}")
        return False


# Helper function to clean expired cookies
def clean_expired_cookies(cookie_path: str) -> bool:
    """
    Remove expired cookies from the saved cookie file.
    
    Args:
        cookie_path: Path to cookies file
    
    Returns:
        bool: True if successful, False otherwise
    """
    import time
    
    if not os.path.exists(cookie_path):
        return False
    
    try:
        with open(cookie_path, 'r', encoding='utf-8') as file:
            cookie_data = json.load(file)
        
        cookies = cookie_data.get('cookies', []) if isinstance(cookie_data, dict) else cookie_data
        current_time = int(time.time())
        
        # Filter out expired cookies
        valid_cookies = []
        for cookie in cookies:
            expiry = cookie.get('expiry')
            if expiry is None or expiry > current_time:
                valid_cookies.append(cookie)
        
        removed_count = len(cookies) - len(valid_cookies)
        
        if removed_count > 0:
            # Update cookie data
            if isinstance(cookie_data, dict):
                cookie_data['cookies'] = valid_cookies
            else:
                cookie_data = valid_cookies
            
            # Save cleaned cookies
            with open(cookie_path, 'w', encoding='utf-8') as file:
                json.dump(cookie_data, file, indent=2, ensure_ascii=False)
            
            print(f"🧹 Removed {removed_count} expired cookies")
        
        return True
        
    except Exception as e:
        print(f"❌ Error cleaning expired cookies: {e}")
        return False


def login_flow(driver, cookie_path):
    """
    Simple login flow: cookies -> refresh -> check -> credentials -> manual
    
    Args:
        driver: WebDriver instance (already on the target page)
        cookie_path: Path to cookies file
    
    Returns:
        bool: True if login successful, False otherwise
    """
    import time
    
    # Step 1: Load cookies into current page
    print("🍪 Loading cookies...")
    try:
        load_cookies(driver, cookie_path, navigate_to_domain=False)
    except Exception as e:
        print(f"⚠️ Failed to load cookies: {e}")
    
    # Step 2: Refresh the page
    print("🔄 Refreshing page...")
    driver.refresh()
    time.sleep(5)  # Wait for page to load
    
    # Step 3: Check if logged in
    if is_logged_in(driver):
        print("✅ Logged in successfully using cookies")
        return True
    
    print("⚠️ Cookie login failed, trying credentials...")
    
    # Step 4: Try credential login
    try:
        if attempt_login_with_credentials(driver):
            print("✅ Logged in successfully using credentials")
            # Save cookies after successful credential login
            save_cookies(driver, cookie_path)
            return True
    except Exception as e:
        print(f"⚠️ Credential login failed: {e}")
    
    # Step 5: Manual login fallback
    print("👤 Please login manually...")
    return handle_manual_login(driver, cookie_path)
def try_cookie_login(driver, base_url: str, cookie_path: str) -> bool:
    """
    Attempt login using saved cookies.
    
    Args:
        driver: WebDriver instance
        base_url: The base URL
        cookie_path: Path to cookies file
    
    Returns:
        bool: True if successful, False otherwise
    """
    import time
    
    try:
        # Load cookies
        if not load_cookies(driver, cookie_path, navigate_to_domain=True):
            print("⚠️ No cookies available or failed to load")
            return False
        
        # Navigate back to base URL after cookie loading
        driver.get(base_url)
        time.sleep(3)  # Wait for page to load with cookies
        
        # Check if logged in
        if is_logged_in(driver):
            print("✅ Successfully logged in using cookies")
            return True
        else:
            print("⚠️ Cookies loaded but login verification failed")
            return False
            
    except Exception as e:
        print(f"⚠️ Cookie login failed: {e}")
        return False


def try_credential_login(driver, max_retries: int = 3, cookie_path: str = None) -> bool:
    """
    Attempt login using stored credentials.
    
    Args:
        driver: WebDriver instance
        max_retries: Maximum number of retry attempts
    
    Returns:
        bool: True if successful, False otherwise
    """
    import time
    
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                print(f"🔄 Retry attempt {attempt + 1}/{max_retries}")
                time.sleep(2)  # Brief delay between attempts
            
            if attempt_login_with_credentials(driver, cookie_path=cookie_path):
                print("✅ Successfully logged in using credentials")
                return True
            else:
                print(f"⚠️ Credential login attempt {attempt + 1} failed")
                
        except Exception as e:
            print(f"⚠️ Credential login attempt {attempt + 1} error: {e}")
            
    print("❌ All credential login attempts failed")
    return False


def try_manual_login(driver, cookie_path: str) -> bool:
    """
    Handle manual login process.
    
    Args:
        driver: WebDriver instance
        cookie_path: Path to save cookies after manual login
    
    Returns:
        bool: True if successful, False otherwise
    """
    import time
    
    try:
        print("\n" + "="*50)
        print("🔓 Manual Login Required")
        print("="*50)
        print("Please complete the login process manually in the browser.")
        print("Press ENTER after you have successfully logged in...")
        
        # Wait for user confirmation
        input()
        
        # Navigate to base_url to ensure any session state is loaded
        try:
            driver.get(URL)
            time.sleep(2)
        except Exception:
            pass

        # Verify login
        max_checks = 5
        for i in range(max_checks):
            if is_logged_in(driver):
                print("✅ Manual login successful!")
                
                # Save cookies for future use
                if save_cookies(driver, cookie_path):
                    print("💾 Login session saved for future use")
                
                return True
            else:
                if i < max_checks - 1:
                    print(f"⏳ Verifying login... ({i + 1}/{max_checks})")
                    time.sleep(2)
        
        print("❌ Login verification failed after manual input")
        return False
        
    except KeyboardInterrupt:
        print("\n❌ Manual login cancelled by user")
        return False
    except Exception as e:
        print(f"❌ Error during manual login: {e}")
        return False


def is_logged_in(driver) -> bool:
    """Return True when BestBuy shows a logged-in account state.

    Checks (in order):
    - presence of the account menu span with text != 'Account'
    - visible links/buttons containing 'sign out' (case-insensitive)
    - current URL contains known account paths
    """
    try:
        # 1) BestBuy account menu text
        try:
            elem = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, "//button[@id='account-menu-account-button']/span"))
            )
            text = (elem.text or "").strip()
            if text and text.lower() != "account":
                return True
        except Exception:
            pass

        # 2) Look for Sign Out text in anchors or buttons
        try:
            lower_text = lambda s: s.lower() if s else ""
            anchors = driver.find_elements(By.XPATH, "//a|//button")
            for a in anchors:
                try:
                    if 'sign out' in lower_text(a.text):
                        return True
                except:
                    continue
        except Exception:
            pass

        # 3) URL heuristics
        try:
            current_url = (driver.current_url or '').lower()
            if any(p in current_url for p in ['/myaccount', '/account', '/profile', '/orders']):
                return True
        except Exception:
            pass

        return False
    except Exception as e:
        print(f"⚠️ Error checking login status: {e}")
        return False

def process_products_from_csv(driver, csv_file_path, unavailable_csv_path="unavailable_products.csv"):
    """
    Process products from CSV file: navigate to each product, add to cart
    
    Args:
        driver: WebDriver instance
        csv_file_path: Path to products.csv file
        unavailable_csv_path: Path to save unavailable products
    
    Returns:
        dict: Statistics about processed products
    """
    if not os.path.exists(csv_file_path):
        print(f"❌ Products CSV file not found: {csv_file_path}")
        return {"success": 0, "failed": 0, "unavailable": 0}
    
    products = []
    unavailable_products = []
    stats = {"success": 0, "failed": 0, "unavailable": 0}
    successful_products = []
    
    # Read products from CSV
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                products.append({
                    'url': row.get('product_url', '').strip(),
                    'quantity': int(row.get('quantity', 1))
                })
        print(f"📋 Loaded {len(products)} products from CSV")
    except Exception as e:
        print(f"❌ Error reading CSV file: {e}")
        return stats
    
    # Process each product
    # Load previously successful products to skip
    bought_csv = 'successful_products.csv'
    bought_urls = _load_product_urls_from_csv(bought_csv)

    for i, product in enumerate(products, 1):
        print(f"\n🔄 Processing product {i}/{len(products)}")
        print(f"🔗 URL: {product['url']}")
        print(f"📦 Quantity: {product['quantity']}")
        # Skip if already bought previously
        if product['url'] in bought_urls:
            print("ℹ️ Product already bought previously — skipping")
            continue

        result = process_single_product(driver, product['url'], product['quantity'])

        if result == "success":
            stats["success"] += 1
            print(f"✅ Product {i} added to cart successfully")
            # Immediately record this product as successful to avoid reprocessing on future runs
            appended = _append_products_to_csv([{'url': product['url'], 'quantity': product['quantity']}], 'successful_products.csv')
            if appended:
                print(f"💾 Added to successful_products.csv: {product['url']}")
            # If this URL was previously marked unavailable, remove it from that list
            removed = _remove_product_url_from_csv(unavailable_csv_path, product['url'])
            if removed:
                print(f"♻️ Removed from {unavailable_csv_path}: {product['url']}")
        elif result == "unavailable":
            stats["unavailable"] += 1
            unavailable_products.append(product)
            print(f"⚠️ Product {i} is unavailable")
        else:
            stats["failed"] += 1
            print(f"❌ Failed to process product {i}")
        
        # Brief pause between products
        time.sleep(2)
    
    # Save unavailable products to CSV
    if unavailable_products:
        # append without duplicates
        appended = _append_products_to_csv(unavailable_products, unavailable_csv_path)
        print(f"💾 Appended {appended} new unavailable products to {unavailable_csv_path}")

    # Save successful products to their CSV for future runs
    if successful_products:
        appended_success = _append_products_to_csv(successful_products, 'successful_products.csv')
        print(f"💾 Appended {appended_success} new successful products to successful_products.csv")
    
    # Print final statistics
    print_processing_summary(stats, len(products))
    
    # Navigate to cart (auto proceed without waiting for user input)
    navigate_to_cart(driver, auto_proceed=True)
    
    return stats


def process_single_product(driver, product_url, quantity):
    """
    Process a single product: navigate, check availability, add to cart
    
    Args:
        driver: WebDriver instance
        product_url: URL of the product
        quantity: Quantity (will be handled in cart page later)
    
    Returns:
        str: "success", "unavailable", or "failed"
    """
    try:
        # Navigate to product page
        print("🌐 Navigating to product page...")
        driver.get(product_url)
        
    # Wait for page to load and key product elements
        wait = WebDriverWait(driver, 20)
        try:
            wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1, .sku-title, .product-title"))
            )
        except Exception:
            # continue even if title not found quickly
            pass

        # Additional short pause for dynamic content
        time.sleep(3)

        # Allow purchase area to render before deciding availability
        try:
            WebDriverWait(driver, 8).until(
                EC.presence_of_element_located((By.TAG_NAME, "button"))
            )
        except Exception:
            # proceed anyway
            time.sleep(2)

        # NEW STRATEGY: First check for a 'Pickup' option which reliably indicates availability.
        pickup_selectors = ["//*[@data-test-id='pickup']", "//*[@id='pickup']", "//button[@data-test-id='pickup']"]
        pickup_found = None
        for px in pickup_selectors:
            try:
                el = WebDriverWait(driver, 4).until(EC.presence_of_element_located((By.XPATH, px)))
                if el and el.is_displayed():
                    pickup_found = el
                    print(f"✅ Pickup selector matched: {px}")
                    break
            except Exception:
                continue

        if not pickup_found:
            print("❌ Pickup option not found — skipping Add to Cart and moving to next product")
            return "unavailable"

        # Click all pickup buttons (if multiple) to reveal store/availability UI reliably
        try:
            print("🟢 Clicking all Pickup buttons to confirm availability and reveal actions...")
            clicked_any = False
            for px in pickup_selectors:
                try:
                    elems = driver.find_elements(By.XPATH, px)
                    for e in elems:
                        try:
                            if e and e.is_displayed():
                                try:
                                    if e.is_enabled():
                                        e.click()
                                    else:
                                        driver.execute_script("arguments[0].click();", e)
                                except Exception:
                                    try:
                                        driver.execute_script("arguments[0].click();", e)
                                    except Exception:
                                        continue
                                clicked_any = True
                                print(f"✅ Clicked pickup element for selector: {px}")
                                time.sleep(0.6)
                        except Exception:
                            continue
                except Exception:
                    continue

            if not clicked_any:
                # Fallback: click the first discovered pickup_found if present
                try:
                    pickup_found.click()
                    print("✅ Clicked fallback pickup element")
                except Exception:
                    try:
                        driver.execute_script("arguments[0].click();", pickup_found)
                    except Exception as e:
                        print(f"⚠️ Failed to click pickup button: {e}")

            time.sleep(1)  # short pause for UI to update after clicks
        except Exception as e:
            print(f"⚠️ Error when clicking pickup buttons: {e}")

        # After clicking pickup, attempt to find and click Add to Cart
        # Prefer to find the add-to-cart button inside the same product container
        def find_add_to_cart_in_context(driver, context_el=None):
            """Search for an add-to-cart button inside a given context element.

            If context_el is None, return None.
            """
            try:
                if context_el is None:
                    return None

                # Prefer data-test-id first within the context
                try:
                    candidates = context_el.find_elements(By.XPATH, ".//button[@data-test-id='add-to-cart']")
                    for c in candidates:
                        try:
                            if c.is_displayed() and c.is_enabled():
                                return c
                        except Exception:
                            continue
                except Exception:
                    pass

                # Fallback: button with inner span text 'Add to cart' inside context
                try:
                    candidates = context_el.find_elements(By.XPATH, ".//button[.//span[normalize-space()='Add to cart']]")
                    for c in candidates:
                        try:
                            if c.is_displayed() and c.is_enabled():
                                return c
                        except Exception:
                            continue
                except Exception:
                    pass

                return None
            except Exception:
                return None

        # Try to locate a nearby product container from the pickup element
        context_button = None
        context_el = None
        try:
            # first try to find an ancestor with class 'col-xs-9' (user mentioned this)
            try:
                context_el = pickup_found.find_element(By.XPATH, "ancestor::div[contains(@class,'col-xs-9')][1]")
            except Exception:
                context_el = None

            # other fallbacks: nearest ancestor with role main or product container
            if context_el is None:
                try:
                    context_el = pickup_found.find_element(By.XPATH, "ancestor::div[contains(@class,'product') or contains(@class,'product-actions')][1]")
                except Exception:
                    context_el = None

            if context_el:
                context_button = find_add_to_cart_in_context(driver, context_el)

        except Exception:
            context_button = None

        # If not found in context, fall back to global search
        if context_button is None:
            is_available, button_element = is_product_available(driver)
        else:
            is_available, button_element = True, context_button
        if not is_available:
            print("⚠️ Pickup clicked but Add to Cart not detected — marking unavailable")
            return "unavailable"

        if not button_element:
            print("❌ Add to Cart button not found after clicking pickup")
            return "failed"

        if add_to_cart_with_retry(driver, button_element, quantity=quantity):
            handle_slide_bar_popup(driver)
            return "success"
        else:
            return "failed"
        
    except TimeoutException:
        print("⏰ Timeout waiting for page to load")
        return "failed"
    except Exception as e:
        print(f"❌ Error processing product: {e}")
        return "failed"

def is_product_available(driver):
    """
    Check if product is available for purchase and return the add to cart button
    
    Args:
        driver: WebDriver instance
    
    Returns:
        tuple: (bool, WebElement or None) - (is_available, button_element)
               - (True, button_element) if available and button found
               - (False, None) if unavailable
    """
    
    # Common indicators that product is unavailable
    unavailable_indicators = [
        "out of stock",
        "currently unavailable", 
        "sold out",
        "not available",
        "coming soon",
        "temporarily unavailable",
        "notify me when available",
        "email me when available",
        "waitlist",
        "pre-order",
        "unavailable",
        "not in stock",
        "backorder"
    ]
    
    # Positive indicators that product is available
    available_indicators = [
        "add to cart",
        "add to bag", 
        "add to basket",
        "buy now",
        "purchase now",
        "order now",
        "shop now",
        "get it now",
        "buy it now",
        "add item",
        "select options",
        "add product",
        "purchase"
    ]
    
    try:
        print(f"🔍 Starting flexible availability check...")

        # Strategy 1: Look for buttons with specific data attributes (most reliable)
        data_selectors = [
            "//button[@data-test-id='add-to-cart']",
            "//button[@data-testid='add-to-cart']",
            "//button[contains(@data-test-id, 'add') and contains(@data-test-id, 'cart')]",
            "//input[@data-test-id='add-to-cart']",
            "//button[@data-automation='add-to-cart']",
            "//button[@data-track-action='add-to-cart']",
            "//button[contains(@data-test, 'addToCart')]",
            "//button[contains(@data-qa, 'add-to-cart')]"
        ]

        print("🎯 Strategy 1: Checking data attribute selectors...")
        for selector in data_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for element in elements:
                    try:
                        if element.is_displayed():
                            print(f"✓ Found data-attribute button: {selector}")
                            if element.is_enabled():
                                text = (element.text or element.get_attribute('value') or '').strip()
                                print(f"✅ Product available (data-attribute button): '{text}'")
                                return True, element
                            else:
                                text = (element.text or element.get_attribute('value') or '').strip()
                                print(f"🚫 Button disabled: '{text}'")
                                return False, None
                    except Exception:
                        continue
            except Exception as e:
                print(f"❌ Error with selector {selector}: {e}")
                continue

        # Strategy 2: Look for common purchase button patterns
        print("🎯 Strategy 2: Checking common button patterns...")
        button_selectors = [
            "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart')]",
            "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to bag')]",
            "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'buy now')]",
            "//button[.//span[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart')]]",
            "//button[.//span[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to bag')]]",
            "//input[@type='submit' and contains(translate(@value, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart')]",
            "//button[contains(translate(@aria-label, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart')]"
        ]

        for selector in button_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for element in elements:
                    try:
                        if element.is_displayed():
                            text = (element.text or element.get_attribute('value') or element.get_attribute('aria-label') or '').strip()
                            print(f"✓ Found text-based button: '{text}' using {selector[:50]}...")
                            if element.is_enabled():
                                text_l = text.lower()
                                is_unavailable = any(ind in text_l for ind in unavailable_indicators)
                                if not is_unavailable:
                                    print(f"✅ Product available (text-based button): '{text}'")
                                    return True, element
                                else:
                                    print(f"🚫 Button indicates unavailability: '{text}'")
                            else:
                                print(f"🚫 Button disabled: '{text}'")
                    except Exception:
                        continue
            except Exception as e:
                print(f"❌ Error with button selector: {e}")
                continue

        # Strategy 3: Look for any buttons in common container areas and analyze them
        print("🎯 Strategy 3: Checking buttons in common container areas...")
        container_selectors = [
            "//div[contains(@class, 'product')]//button",
            "//div[contains(@class, 'buy')]//button",
            "//div[contains(@class, 'cart')]//button",
            "//div[contains(@class, 'purchase')]//button",
            "//section//button[contains(@class, 'btn') or contains(@class, 'button')]",
            "//form//button[contains(@class, 'btn') or contains(@class, 'button')]",
            "//div[@role='main']//button",
            "//main//button",
            "//div[contains(@class, 'product-actions')]//button",
            "//div[contains(@class, 'add-to-cart')]//button"
        ]

        for container_selector in container_selectors:
            try:
                buttons = driver.find_elements(By.XPATH, container_selector)
                print(f"📋 Found {len(buttons)} buttons in container")

                for btn in buttons:
                    try:
                        if not btn.is_displayed():
                            continue

                        btn_text = (btn.text or '').strip()
                        btn_value = (btn.get_attribute('value') or '').strip()
                        btn_aria_label = (btn.get_attribute('aria-label') or '').strip()
                        btn_title = (btn.get_attribute('title') or '').strip()
                        data_test_id = btn.get_attribute('data-test-id') or ''
                        btn_class = btn.get_attribute('class') or ''

                        span_text = ''
                        try:
                            spans = btn.find_elements(By.TAG_NAME, 'span')
                            span_texts = [s.text.strip() for s in spans if s.text.strip()]
                            span_text = ' '.join(span_texts)
                        except:
                            pass

                        all_text = ' '.join([btn_text, btn_value, btn_aria_label, btn_title, span_text, data_test_id, btn_class]).strip()
                        all_text_l = all_text.lower()

                        if all_text:
                            print(f"🔍 Analyzing button: '{all_text[:100]}...' (enabled: {btn.is_enabled()})")

                            for ind in unavailable_indicators:
                                if ind in all_text_l:
                                    print(f"🚫 Product unavailable (container button): '{all_text[:50]}...' - found '{ind}'")
                                    return False, None

                            for ind in available_indicators:
                                if ind in all_text_l:
                                    if btn.is_enabled():
                                        print(f"✅ Product available (container button): '{all_text[:50]}...' - found '{ind}'")
                                        return True, btn
                                    else:
                                        print(f"🚫 Button disabled but has purchase text: '{all_text[:50]}...'")
                    except Exception:
                        continue
            except Exception as e:
                print(f"❌ Error checking container {container_selector}: {e}")
                continue

        # Strategy 4: Check page source for unavailable indicators
        print("🎯 Strategy 4: Checking page source for unavailable indicators...")
        try:
            page_text = driver.page_source.lower()
            for indicator in unavailable_indicators:
                if indicator in page_text:
                    try:
                        visible_text = driver.find_element(By.TAG_NAME, 'body').text.lower()
                        if indicator in visible_text:
                            print(f"🚫 Product unavailable: Found '{indicator}' in visible page content")
                            return False, None
                    except:
                        print(f"🚫 Product unavailable: Found '{indicator}' in page source")
                        return False, None
        except Exception as e:
            print(f"❌ Error checking page source: {e}")

        # Strategy 5: Look for any enabled button that might be a purchase button
        print("🎯 Strategy 5: Looking for any potential purchase buttons...")
        try:
            all_buttons = driver.find_elements(By.TAG_NAME, 'button')
            enabled_buttons = [b for b in all_buttons if b.is_displayed() and b.is_enabled()]
            print(f"📋 Found {len(enabled_buttons)} enabled, visible buttons on page")

            purchase_keywords = ['add', 'buy', 'purchase', 'order', 'cart', 'bag', 'basket', 'shop']

            for btn in enabled_buttons:
                try:
                    all_text = ' '.join([
                        btn.text or '',
                        btn.get_attribute('value') or '',
                        btn.get_attribute('aria-label') or '',
                        btn.get_attribute('title') or '',
                        btn.get_attribute('data-test-id') or '',
                        btn.get_attribute('class') or ''
                    ]).strip().lower()

                    skip_terms = ['search', 'filter', 'sort', 'cancel', 'close', 'back', 'menu', 'toggle', 'expand', 'next', 'previous', 'slide']
                    if any(term in all_text for term in skip_terms):
                        continue

                    if any(keyword in all_text for keyword in purchase_keywords):
                        display_text = btn.text or btn.get_attribute('value') or btn.get_attribute('aria-label') or 'button'
                        print(f"✅ Product likely available (generic purchase button): '{display_text}'")
                        return True, btn
                except Exception:
                    continue
        except Exception as e:
            print(f"❌ Error in final button check: {e}")

        print("🚫 No clear purchase mechanism found - assuming unavailable")
        return False, None
            
    except Exception as e:
        print(f"⚠️ Error checking availability: {e}")
        return False, None
        
        # Strategy 3: Look for any buttons in common container areas and analyze them
        print("🎯 Strategy 3: Checking buttons in common container areas...")
        container_selectors = [
            "//div[contains(@class, 'product')]//button",
            "//div[contains(@class, 'buy')]//button",
            "//div[contains(@class, 'cart')]//button", 
            "//div[contains(@class, 'purchase')]//button",
            "//section//button[contains(@class, 'btn') or contains(@class, 'button')]",
            "//form//button[contains(@class, 'btn') or contains(@class, 'button')]",
            "//div[@role='main']//button",
            "//main//button",
            "//div[contains(@class, 'product-actions')]//button",
            "//div[contains(@class, 'add-to-cart')]//button"
        ]
        
        for container_selector in container_selectors:
            try:
                buttons = driver.find_elements(By.XPATH, container_selector)
                print(f"📋 Found {len(buttons)} buttons in container")
                
                for btn in buttons:
                    if not btn.is_displayed():
                        continue
                        
                    # Get all text sources
                    btn_text = (btn.text or '').strip()
                    btn_value = (btn.get_attribute('value') or '').strip()
                    btn_aria_label = (btn.get_attribute('aria-label') or '').strip()
                    btn_title = (btn.get_attribute('title') or '').strip()
                    data_test_id = btn.get_attribute('data-test-id') or ''
                    btn_class = btn.get_attribute('class') or ''
                    
                    # Check span text
                    span_text = ''
                    try:
                        spans = btn.find_elements(By.TAG_NAME, 'span')
                        span_texts = [s.text.strip() for s in spans if s.text.strip()]
                        span_text = ' '.join(span_texts)
                    except:
                        pass
                    
                    # Combine all text sources
                    all_text = ' '.join([btn_text, btn_value, btn_aria_label, btn_title, span_text, data_test_id, btn_class]).strip()
                    all_text_l = all_text.lower()
                    
                    if all_text:
                        print(f"🔍 Analyzing button: '{all_text[:100]}...' (enabled: {btn.is_enabled()})")
                        
                        # Check for unavailable indicators first
                        for ind in unavailable_indicators:
                            if ind in all_text_l:
                                print(f"🚫 Product unavailable (container button): '{all_text[:50]}...' - found '{ind}'")
                                return False, None
                        
                        # Check for available indicators
                        for ind in available_indicators:
                            if ind in all_text_l:
                                if btn.is_enabled():
                                    print(f"✅ Product available (container button): '{all_text[:50]}...' - found '{ind}'")
                                    return True, btn  # Return the actual button element
                                else:
                                    print(f"🚫 Button disabled but has purchase text: '{all_text[:50]}...'")
                                    
            except Exception as e:
                print(f"❌ Error checking container {container_selector}: {e}")
                continue
        
        # Strategy 4: Check page source for unavailable indicators
        print("🎯 Strategy 4: Checking page source for unavailable indicators...")
        try:
            page_text = driver.page_source.lower()
            for indicator in unavailable_indicators:
                if indicator in page_text:
                    # Double check it's not just in a script or metadata
                    try:
                        visible_text = driver.find_element(By.TAG_NAME, 'body').text.lower()
                        if indicator in visible_text:
                            print(f"🚫 Product unavailable: Found '{indicator}' in visible page content")
                            return False, None
                    except:
                        # If we can't get body text, assume it's unavailable
                        print(f"🚫 Product unavailable: Found '{indicator}' in page source")
                        return False, None
        except Exception as e:
            print(f"❌ Error checking page source: {e}")
        
        # Strategy 5: Look for any enabled button that might be a purchase button
        print("🎯 Strategy 5: Looking for any potential purchase buttons...")
        try:
            all_buttons = driver.find_elements(By.TAG_NAME, 'button')
            enabled_buttons = [b for b in all_buttons if b.is_displayed() and b.is_enabled()]
            print(f"📋 Found {len(enabled_buttons)} enabled, visible buttons on page")
            
            purchase_keywords = ['add', 'buy', 'purchase', 'order', 'cart', 'bag', 'basket', 'shop']
            
            for btn in enabled_buttons:
                try:
                    all_text = ' '.join([
                        btn.text or '',
                        btn.get_attribute('value') or '',
                        btn.get_attribute('aria-label') or '',
                        btn.get_attribute('title') or '',
                        btn.get_attribute('data-test-id') or '',
                        btn.get_attribute('class') or ''
                    ]).strip().lower()
                    
                    # Skip obvious non-purchase buttons
                    skip_terms = ['search', 'filter', 'sort', 'cancel', 'close', 'back', 'menu', 'toggle', 'expand', 'next', 'previous', 'slide']
                    if any(term in all_text for term in skip_terms):
                        continue
                    
                    # Look for purchase-related terms
                    if any(keyword in all_text for keyword in purchase_keywords):
                        display_text = btn.text or btn.get_attribute('value') or btn.get_attribute('aria-label') or 'button'
                        print(f"✅ Product likely available (generic purchase button): '{display_text}'")
                        return True, btn  # Return the actual button element
                        
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"❌ Error in final button check: {e}")
        
        print("🚫 No clear purchase mechanism found - assuming unavailable")
        return False, None
            
    except Exception as e:
        print(f"⚠️ Error checking availability: {e}")
        return False, None


def add_to_cart_with_retry(driver, button_element, max_retries=3, quantity=1):
    """
    Attempt to click the add to cart button with retry logic
    
    Args:
        driver: WebDriver instance
        button_element: The button element returned by is_product_available
        max_retries: Maximum number of retry attempts
        quantity: Quantity to add (if quantity input exists)
    
    Returns:
        bool: True if successfully added to cart, False otherwise
    """
    import time
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
    
    print(f"🛒 Attempting to add {quantity} item(s) to cart...")
    
    for attempt in range(max_retries):
        try:
            print(f"🔄 Attempt {attempt + 1}/{max_retries}")
            
            # Handle quantity if needed and quantity > 1
            if quantity > 1:
                print(f"🔢 Setting quantity to {quantity}...")
                quantity_selectors = [
                    "//input[@data-test-id='quantity-input']",
                    "//input[@data-testid='quantity']", 
                    "//input[contains(@name, 'quantity')]",
                    "//input[contains(@id, 'quantity')]",
                    "//input[@type='number']",
                    "//select[contains(@name, 'quantity')]//option[@value='{}']".format(quantity)
                ]
                
                quantity_set = False
                for qty_selector in quantity_selectors:
                    try:
                        if 'select' in qty_selector:
                            # Handle dropdown
                            qty_element = driver.find_element(By.XPATH, qty_selector)
                            qty_element.click()
                            quantity_set = True
                            print(f"✓ Set quantity using dropdown: {qty_selector}")
                            break
                        else:
                            # Handle input field
                            qty_element = driver.find_element(By.XPATH, qty_selector)
                            if qty_element.is_displayed() and qty_element.is_enabled():
                                qty_element.clear()
                                qty_element.send_keys(str(quantity))
                                quantity_set = True
                                print(f"✓ Set quantity using input: {qty_selector}")
                                break
                    except Exception as e:
                        continue
                
                if not quantity_set:
                    print(f"⚠️ Could not set quantity to {quantity}, proceeding with default")
                
                # Small delay after setting quantity
                time.sleep(0.5)
            
            # Ensure button is still valid and clickable
            if button_element and button_element.is_displayed() and button_element.is_enabled():
                # Scroll to button if needed
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button_element)
                time.sleep(0.5)
                
                # Get button info for logging
                button_text = button_element.text or button_element.get_attribute('value') or button_element.get_attribute('aria-label') or 'Add to Cart'
                print(f"🎯 Clicking button: '{button_text}'")
                
                # Try different click methods
                click_methods = [
                                ("WebDriver click", lambda: button_element.click()),
                                ("Action click", lambda: ActionChains(driver).move_to_element(button_element).click(button_element).perform()),
                                ("JavaScript click", lambda: driver.execute_script("arguments[0].click();", button_element))
                ]
                
                original_url = driver.current_url
                for method_name, click_method in click_methods:
                    try:
                        print(f"🖱️ Trying {method_name}...")
                        click_method()
                        
                        # Wait for some indication that the click worked
                        success_indicators = [
                            "//div[contains(text(), 'Added to cart') or contains(text(), 'added to cart')]",
                            "//div[contains(text(), 'Added to bag') or contains(text(), 'added to bag')]", 
                            "//div[contains(@class, 'success') and (contains(text(), 'cart') or contains(text(), 'added'))]",
                            "//div[contains(@class, 'notification') and contains(text(), 'cart')]",
                            "//span[contains(text(), 'Added') or contains(text(), 'added')]",
                            "//*[contains(@data-test-id, 'cart-count') and text() != '0']",
                            "//a[contains(@href, 'cart')]//span[text() != '0' and text() != '']"
                        ]
                        
                        # Wait for success indication (but don't wait too long)
                        success_found = False
                        wait_time = 3
                        
                        for indicator in success_indicators:
                            try:
                                WebDriverWait(driver, wait_time).until(
                                    EC.presence_of_element_located((By.XPATH, indicator))
                                )
                                print(f"✅ Success! Item added to cart (indicator: {indicator[:50]}...)")
                                return True
                            except TimeoutException:
                                continue
                                
                        # If no specific success indicator, check for unwanted navigation
                        time.sleep(0.8)  # Brief pause
                        current_url = driver.current_url
                        # If we were redirected to a cart page but no confirmation element, treat as failure
                        if '/cart' in current_url and current_url != original_url:
                            print(f"⚠️ Click caused navigation to cart ({current_url}) without explicit confirmation")
                            # attempt to detect confirmation one more time quickly
                            try:
                                for indicator in success_indicators:
                                    WebDriverWait(driver, 1).until(
                                        EC.presence_of_element_located((By.XPATH, indicator))
                                    )
                                    print(f"✅ Success! Item added to cart after nav (indicator: {indicator[:50]}...)")
                                    return True
                            except Exception:
                                # Not successfully added
                                print("❌ Navigation to cart detected without add confirmation - treating as failure")
                                return False

                        # Otherwise assume click succeeded
                        print(f"✅ Button clicked successfully with {method_name} (no specific success indicator found)")
                        return True
                        
                    except Exception as click_error:
                        print(f"❌ {method_name} failed: {click_error}")
                        continue
                
                print(f"⚠️ All click methods failed for attempt {attempt + 1}")
                        
            else:
                print(f"❌ Button is no longer clickable (attempt {attempt + 1})")
            
            # Wait before retry
            if attempt < max_retries - 1:
                print(f"⏰ Waiting 2 seconds before retry...")
                time.sleep(2)
                
        except StaleElementReferenceException:
            print(f"⚠️ Button element became stale (attempt {attempt + 1}), trying to re-find it...")
            # Try to re-find the button
            is_available, button_element = is_product_available(driver)
            if not is_available or not button_element:
                print(f"❌ Could not re-find button after stale element error")
                return False
                
        except Exception as e:
            print(f"❌ Unexpected error in attempt {attempt + 1}: {e}")
            
    print(f"❌ Failed to add item to cart after {max_retries} attempts")
    return False


def process_product(driver, url, quantity=1):
    """
    Complete function to process a product - check availability and add to cart
    
    Args:
        driver: WebDriver instance  
        url: Product URL
        quantity: Quantity to add
    
    Returns:
        str: 'success', 'unavailable', or 'failed'
    """
    try:
        print(f"🔗 URL: {url}")
        print(f"📦 Quantity: {quantity}")
        print(f"🌐 Navigating to product page...")

        driver.get(url)

        # Wait until page body is present and a short pause for dynamic content
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, 'body')))
        except Exception:
            pass
        time.sleep(1.2)

        # First, wait for the container/class that is consistent across products
        try:
            print("⏳ Waiting for container with class 'col-xs-9'...")
            WebDriverWait(driver, 8).until(
                EC.presence_of_element_located((By.CLASS_NAME, 'col-xs-9'))
            )
            print("✅ Found container class 'col-xs-9'")
        except Exception:
            print("⚠️ Container 'col-xs-9' not found within timeout - falling back to generic availability check")
            # Fallback to existing availability logic
            is_available, button_element = is_product_available(driver)
            if not is_available:
                print("⚠️ Product is unavailable (fallback)")
                return 'unavailable'
            if not button_element:
                print("❌ Product appears available but no button found (fallback)")
                return 'failed'
            success = add_to_cart_with_retry(driver, button_element, quantity=quantity)
            return 'success' if success else 'failed'

        # Now check the specific span xpath text provided by the user
        span_xpath = "/html/body/div[5]/div[4]/div[2]/div/div[7]/div[1]/div/div/button/span"
        try:
            print(f"🔍 Waiting for span at xpath: {span_xpath}")
            span_el = WebDriverWait(driver, 6).until(EC.presence_of_element_located((By.XPATH, span_xpath)))
            span_text = (span_el.text or '').strip()
            print(f"ℹ️ Found span text: '{span_text}'")
        except Exception:
            print("⚠️ Specific span xpath not found - falling back to generic availability check")
            is_available, button_element = is_product_available(driver)
            if not is_available:
                print("⚠️ Product is unavailable (fallback)")
                return 'unavailable'
            if not button_element:
                print("❌ Product appears available but no button found (fallback)")
                return 'failed'
            success = add_to_cart_with_retry(driver, button_element, quantity=quantity)
            return 'success' if success else 'failed'

        # Compare text exactly (case-insensitive) to 'Add to cart'
        if span_text.lower() == 'add to cart':
            print("✅ 'Add to cart' detected — attempting to click the button")
            # Click the parent button of the span
            try:
                parent_button = span_el.find_element(By.XPATH, './ancestor::button[1]')
            except Exception:
                try:
                    parent_button = span_el.find_element(By.XPATH, '..')
                except Exception:
                    parent_button = None

            if not parent_button:
                print("⚠️ Could not locate parent button for the span - trying generic add-to-cart click")
                success = click_add_to_cart(driver)
                return 'success' if success else 'failed'

            # Ensure clickable and try to click
            try:
                WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, span_xpath + '/..')))
            except Exception:
                # proceed anyway
                pass

            try:
                try:
                    parent_button.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", parent_button)

                # Give a moment for any on-page confirmation
                time.sleep(1)
                if _wait_for_add_confirmation(driver, timeout=6):
                    print("✅ Product added to cart successfully")
                    return 'success'
                # If confirmation not detected, assume success and continue
                print("ℹ️ Clicked 'Add to cart' button; no explicit confirmation seen — proceeding")
                return 'success'
            except Exception as e:
                print(f"❌ Failed to click 'Add to cart' button: {e}")
                return 'failed'
        else:
            print(f"⚠️ Product not available: button span text is '{span_text}'")
            return 'unavailable'

    except Exception as e:
        print(f"❌ Error processing product: {e}")
        return 'failed'

def click_add_to_cart(driver):
    """
    Click the "Add to Cart" button
    
    Args:
        driver: WebDriver instance
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Prefer stable attribute selector first, then text-based fallbacks and class-based
    add_selectors = [
        # User-provided strong selector
        "//button[@data-test-id='add-to-cart']",
        # Exact span text inside button
        "//button[.//span[normalize-space()='Add to cart']]",
        # Strict: attribute + text
        "//button[@data-test-id='add-to-cart' and .//span[normalize-space()='Add to cart']]",
        # Class based fallback (less stable)
        "//button[contains(@class,'cursor-pointer') and contains(@class,'w-full') and not(@disabled)]",
        "/html/body/div[5]/div[4]/div[2]/div/div[11]/div[1]/div/div/button",
        "//button[contains(@class,'add-to-cart') and not(@disabled)]",
        "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart') and not(@disabled)]",
        "//button[@data-button-name='add-to-cart']",
        "//button[contains(@aria-label,'Add to Cart') or contains(translate(@aria-label, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart')]",
        "//button[contains(@data-test-id,'add-to-cart') or contains(@data-test,'add-to-cart')]",
        "//input[@type='button' and contains(translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'add to cart')]",
        "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart')]",
    ]

    try:
        print("🛒 Clicking 'Add to Cart' button...")

        add_button = None
        candidates = []
        # try selectors and collect candidates
        for sel in add_selectors:
            try:
                els = driver.find_elements(By.XPATH, sel)
                for el in els:
                    if el and el.is_displayed():
                        candidates.append((sel, el))
            except Exception:
                continue

        # as a last resort, look for any button with 'add to cart' text (case-insensitive)
        if not candidates:
            try:
                all_buttons = driver.find_elements(By.TAG_NAME, 'button')
                for b in all_buttons:
                    try:
                        txt = (b.text or '').strip().lower()
                        if 'add to cart' in txt or 'add to bag' in txt:
                            candidates.append(('text-match', b))
                    except Exception:
                        continue
            except Exception:
                pass

        if not candidates:
            print("⏰ Timeout waiting for any Add to Cart selector or candidate")
            return False

        # Optionally prioritize a primary xpath if present in candidates
        primary_xpath = "/html/body/div[5]/div[4]/div[2]/div/div[11]/div[1]/div/div/button"
        for sel, el in candidates:
            try:
                if sel == primary_xpath or (sel == 'text-match' and el.get_attribute('outerHTML')):
                    add_button = el
                    break
            except Exception:
                continue

        # fallback: pick first visible candidate
        if not add_button and candidates:
            add_button = candidates[0][1]

        # Scroll to button if needed
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", add_button)
            time.sleep(0.3)
        except Exception:
            pass

        # Try multiple click strategies - prefer native and action before JS
        strategies = [
            'native',    # element.click()
            'action',    # ActionChains click
            'enter',     # send ENTER
            'js',        # JS click (last resort)
        ]

        for attempt in range(1, 5):
            for strat in strategies:
                try:
                    print(f"🟢 Click attempt {attempt} using strategy '{strat}'")
                    if strat == 'native':
                        add_button.click()
                    elif strat == 'js':
                        driver.execute_script("arguments[0].click();", add_button)
                    elif strat == 'action':
                        ActionChains(driver).move_to_element(add_button).click(add_button).perform()
                    elif strat == 'enter':
                        try:
                            add_button.send_keys(Keys.ENTER)
                        except Exception:
                            try:
                                add_button.click()
                            except Exception:
                                pass
                            driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ENTER)

                    time.sleep(0.6)
                    if _wait_for_add_confirmation(driver, timeout=6):
                        print("✅ Add to Cart confirmed by page")
                        return True
                except Exception as e:
                    print(f"⚠️ Strategy '{strat}' failed on attempt {attempt}: {e}")
                    # If stale element, re-locate candidates and pick first visible
                    time.sleep(0.4)
                    # Re-collect candidates
                    new_candidates = []
                    for sel in add_selectors:
                        try:
                            els = driver.find_elements(By.XPATH, sel)
                            for el in els:
                                if el and el.is_displayed():
                                    new_candidates.append((sel, el))
                        except Exception:
                            continue
                    if not new_candidates:
                        try:
                            all_buttons = driver.find_elements(By.TAG_NAME, 'button')
                            for b in all_buttons:
                                try:
                                    txt = (b.text or '').strip().lower()
                                    if 'add to cart' in txt or 'add to bag' in txt:
                                        new_candidates.append(('text-match', b))
                                except Exception:
                                    continue
                        except Exception:
                            pass
                    if new_candidates:
                        add_button = new_candidates[0][1]
                        candidates = new_candidates

        # Last resort: try clicking any other visible candidate elements
        for sel, candidate_el in candidates:
            try:
                try:
                    driver.execute_script("arguments[0].click();", candidate_el)
                except Exception:
                    try:
                        ActionChains(driver).move_to_element(candidate_el).click(candidate_el).perform()
                    except Exception:
                        continue
                time.sleep(0.6)
                if _wait_for_add_confirmation(driver, timeout=5):
                    print(f"✅ Add to Cart confirmed by fallback candidate {sel}")
                    return True
            except Exception:
                continue

        print("❌ All click attempts failed or no confirmation seen")
        return False

    except Exception as e:
        print(f"❌ Error clicking Add to Cart button: {e}")
        return False


def _wait_for_add_confirmation(driver, timeout=6):
    """
    Wait for common on-page indicators that an item was added to cart.
    Returns True when any indicator appears within timeout, else False.
    """
    start = time.time()
    poll = 0.5

    # Possible selectors/messages to indicate success
    confirmation_xpaths = [
        "//div[contains(.,'Added to Cart') or contains(.,'added to cart')]",
        "//div[contains(@class,'added-to-cart') or contains(@class,'cart-notification')]",
        "//div[contains(.,'Added to Your Cart')]",
    ]

    # Cart icon/count xpaths (observe changes)
    cart_count_xpaths = [
        "//header//a[contains(@href,'/cart')]/span",
        "//a[contains(@href,'/cart') and .//span]",
    ]

    initial_counts = []
    for cx in cart_count_xpaths:
        try:
            el = driver.find_element(By.XPATH, cx)
            initial_counts.append((cx, (el.text or '').strip()))
        except Exception:
            continue

    while time.time() - start < timeout:
        # check confirmation xpaths
        for xp in confirmation_xpaths:
            try:
                el = driver.find_element(By.XPATH, xp)
                if el and el.is_displayed():
                    return True
            except Exception:
                pass

        # check cart count changes
        for cx, before in initial_counts:
            try:
                el = driver.find_element(By.XPATH, cx)
                after = (el.text or '').strip()
                if after and after != before:
                    return True
            except Exception:
                continue

        time.sleep(poll)

    return False


def handle_slide_bar_popup(driver):
    """
    Handle slide bar popup and click continue shipping button
    
    Args:
        driver: WebDriver instance
    """
    continue_shipping_xpath = "//*[@id='close']"
    
    try:
        # Wait for slide bar to appear (short timeout as it may not always appear)
        print("🔍 Checking for slide bar popup...")
        
        continue_button = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, continue_shipping_xpath))
        )
        
        print("📋 Slide bar detected, clicking continue shipping...")
        continue_button.click()
        print("✅ Continue shipping button clicked")
        
        # Wait a moment for popup to close
        time.sleep(2)
        
    except TimeoutException:
        print("ℹ️ No slide bar popup detected, continuing...")
    except Exception as e:
        print(f"⚠️ Error handling slide bar popup: {e}")


def save_unavailable_products(unavailable_products, csv_path):
    """
    Save unavailable products to CSV file
    
    Args:
        unavailable_products: List of unavailable product dictionaries
        csv_path: Path to save the CSV file
    """
    try:
        with open(csv_path, 'w', newline='', encoding='utf-8') as file:
            fieldnames = ['product_url', 'quantity']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            
            writer.writeheader()
            for product in unavailable_products:
                writer.writerow({
                    'product_url': product['url'],
                    'quantity': product['quantity']
                })
        
        print(f"💾 Saved {len(unavailable_products)} unavailable products to {csv_path}")
        
    except Exception as e:
        print(f"❌ Error saving unavailable products: {e}")


def print_processing_summary(stats, total_products):
    """
    Print processing summary statistics
    
    Args:
        stats: Dictionary with processing statistics
        total_products: Total number of products processed
    """
    print("\n" + "="*50)
    print("📊 PROCESSING SUMMARY")
    print("="*50)
    print(f"Total Products: {total_products}")
    print(f"✅ Successfully Added: {stats['success']}")
    print(f"⚠️ Unavailable: {stats['unavailable']}")
    print(f"❌ Failed: {stats['failed']}")
    print("="*50)


def _load_product_urls_from_csv(csv_path):
    """Return a set of product_url strings from a CSV file if it exists."""
    urls = set()
    if not os.path.exists(csv_path):
        return urls
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                url = (row.get('product_url') or '').strip()
                if url:
                    urls.add(url)
    except Exception:
        pass
    return urls


def _append_products_to_csv(products, csv_path):
    """Append product dicts {'url','quantity'} to csv_path without duplicating existing entries."""
    if not products:
        return 0
    fieldnames = ['product_url', 'quantity']
    existing = _load_product_urls_from_csv(csv_path)
    to_write = []
    for p in products:
        url = p.get('url', '').strip()
        if not url or url in existing:
            continue
        to_write.append({'product_url': url, 'quantity': p.get('quantity', 1)})
        existing.add(url)

    if not to_write:
        return 0

    write_header = not os.path.exists(csv_path)
    try:
        with open(csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            for row in to_write:
                writer.writerow(row)
        return len(to_write)
    except Exception:
        return 0


def _remove_product_url_from_csv(csv_path, url_to_remove):
    """Remove a product URL from a CSV file if it exists. Returns True if removed."""
    if not os.path.exists(csv_path):
        return False
    try:
        # Read all rows
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = [r for r in reader]

        changed = False
        new_rows = []
        for r in rows:
            if (r.get('product_url') or '').strip() == url_to_remove.strip():
                changed = True
                continue
            new_rows.append(r)

        if not changed:
            return False

        # Write back
        fieldnames = ['product_url', 'quantity']
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in new_rows:
                writer.writerow({'product_url': row.get('product_url', ''), 'quantity': row.get('quantity', 1)})
        return True
    except Exception:
        return False


def navigate_to_cart(driver, auto_proceed: bool = False):
    """
    Navigate to shopping cart and wait for user input
    
    Args:
        driver: WebDriver instance
    """
    cart_xpaths = [
        "/html/body/div[4]/div/div[1]/header/div[3]/div/div[4]/div/div/div/div/a",
        "/html/body/div[4]/div/div[1]/header/div[4]/div/div[4]/div/div/div/div",
        "/html/body/div[4]/div/div[1]/header/div[4]/div/div[4]/div/div/div/div/a/svg",
        "//a[contains(@href, '/cart') or contains(@aria-label,'Cart')]",
    ]
    
    try:
        print("\n🛒 Navigating to shopping cart...")
        
        # Try known cart xpaths
        clicked = False
        for cx in cart_xpaths:
            try:
                el = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.XPATH, cx)))
                try:
                    el.click()
                    clicked = True
                    print("✅ Cart opened successfully via xpath")
                    break
                except Exception:
                    try:
                        driver.execute_script("arguments[0].click();", el)
                        clicked = True
                        print("✅ Cart opened successfully via JS click")
                        break
                    except Exception:
                        continue
            except Exception:
                continue

        if not clicked:
            # fallback: navigate directly
            driver.get(URL.rstrip('/') + '/cart')
            print("🧾 Navigated to /cart as fallback")
        
        # Wait for cart page to load
        time.sleep(3)
        
        print("\n" + "="*50)
        print("🛒 CART OPENED")
        print("="*50)
        print("Review your cart items above.")
        if auto_proceed:
            print("ℹ️ auto_proceed=True -> continuing without waiting for user input")
            return
        print("Press ENTER when you're ready to close the browser...")
        # Wait for user input
        input()
        
    except TimeoutException:
        print("⏰ Timeout waiting for cart button")
        if auto_proceed:
            print("ℹ️ auto_proceed=True -> will continue despite timeout")
            return
        print("Press ENTER to close browser anyway...")
        input()
    except Exception as e:
        print(f"❌ Error opening cart: {e}")
        if auto_proceed:
            print("ℹ️ auto_proceed=True -> continuing despite error")
            return
        print("Press ENTER to close browser...")
        input()  

from selenium.webdriver.support.ui import Select


def load_config(config_path="checkout_config.json"):
    """
    Load configuration from JSON file
    
    Args:
        config_path: Path to config file
    
    Returns:
        dict: Configuration data
    """
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {config_path}")
        return create_default_config(config_path)
    except json.JSONDecodeError as e:
        print(f"❌ Error reading config file: {e}")
        return {}


def create_default_config(config_path="checkout_config.json"):
    """
    Create a default configuration file template
    
    Args:
        config_path: Path where to create config file
    
    Returns:
        dict: Default configuration
    """
    default_config = {
        "account": {
            "email": "your_email@gmail.com",
            "password": "your_password"
        },
        "shipping": {
            "first_name": "John",
            "last_name": "Doe",
            "address_line1": "123 Main Street",
            "address_line2": "Apt 4B",
            "city": "New York",
            "state": "NY",
            "zip_code": "10001",
            "phone": "555-123-4567"
        },
        "billing": {
            "use_shipping_address": True,
            "first_name": "John",
            "last_name": "Doe", 
            "address_line1": "123 Main Street",
            "address_line2": "Apt 4B",
            "city": "New York",
            "state": "NY",
            "zip_code": "10001",
            "phone": "555-123-4567"
        },
        "payment": {
            "card_number": "1234 5678 9012 3456",
            "expiry_month": "12",
            "expiry_year": "2028",
            "cvv": "123",
            "cardholder_name": "John Doe"
        },
        "preferences": {
            "wait_timeout": 10,
            "retry_attempts": 3,
            "auto_proceed": False,
            "save_screenshots": True
        }
    }
    
    try:
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=4)
        print(f"✅ Created default config file: {config_path}")
        print("📝 Please update the config file with your actual details!")
    except Exception as e:
        print(f"❌ Error creating config file: {e}")
    
    return default_config


def safe_click(driver, element=None, xpath=None, css=None, element_id=None, wait_timeout=10):
    """
    Safely click an element with multiple strategies
    
    Args:
        driver: WebDriver instance
        element: WebElement to click (if already found)
        xpath: XPath selector
        css: CSS selector
        element_id: Element ID
        wait_timeout: Wait timeout in seconds
    
    Returns:
        bool: True if clicked successfully, False otherwise
    """
    try:
        target_element = element
        
        if not target_element:
            # Find element using provided selector
            if xpath:
                target_element = WebDriverWait(driver, wait_timeout).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
            elif css:
                target_element = WebDriverWait(driver, wait_timeout).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, css))
                )
            elif element_id:
                target_element = WebDriverWait(driver, wait_timeout).until(
                    EC.element_to_be_clickable((By.ID, element_id))
                )
            else:
                print("❌ No selector provided for clicking")
                return False
        
        # Scroll to element
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target_element)
        time.sleep(0.5)
        
        # Try different click methods - prefer native and action before JS
        click_methods = [
            ("WebDriver click", lambda: target_element.click()),
            ("ActionChains click", lambda: ActionChains(driver).move_to_element(target_element).click(target_element).perform()),
            ("JavaScript click", lambda: driver.execute_script("arguments[0].click();", target_element)),
        ]
        
        for method_name, click_method in click_methods:
            try:
                click_method()
                print(f"✅ Successfully clicked using {method_name}")
                return True
            except Exception as e:
                print(f"⚠️ {method_name} failed: {e}")
                continue
        
        return False
        
    except Exception as e:
        print(f"❌ Error in safe_click: {e}")
        return False


def safe_input(driver, value, xpath=None, css=None, element_id=None, wait_timeout=10, clear_first=True):
    """
    Safely input text into a field
    
    Args:
        driver: WebDriver instance
        value: Text to input
        xpath: XPath selector
        css: CSS selector  
        element_id: Element ID
        wait_timeout: Wait timeout in seconds
        clear_first: Clear field before typing
    
    Returns:
        bool: True if input successful, False otherwise
    """
    def _set_value_js(el, val):
        try:
            driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('input')); arguments[0].dispatchEvent(new Event('change'));", el, str(val))
            return True
        except Exception:
            return False

    try:
        element = None
        # First try standard locate (visible & clickable)
        try:
            if xpath:
                element = WebDriverWait(driver, wait_timeout).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
            elif css:
                element = WebDriverWait(driver, wait_timeout).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, css))
                )
            elif element_id:
                element = WebDriverWait(driver, wait_timeout).until(
                    EC.element_to_be_clickable((By.ID, element_id))
                )
            else:
                print("❌ No selector provided for input")
                return False
        except Exception:
            element = None

        # If not found in main document, try inside iframes
        if element is None:
            iframes = driver.find_elements(By.TAG_NAME, 'iframe')
            for idx, fr in enumerate(iframes):
                try:
                    driver.switch_to.frame(fr)
                    try:
                        if xpath:
                            el = driver.find_element(By.XPATH, xpath)
                        elif css:
                            el = driver.find_element(By.CSS_SELECTOR, css)
                        elif element_id:
                            el = driver.find_element(By.ID, element_id)
                        else:
                            el = None

                        if el:
                            element = el
                            break
                    except Exception:
                        pass
                    finally:
                        driver.switch_to.default_content()
                except Exception:
                    # ignore frames we cannot switch into
                    try:
                        driver.switch_to.default_content()
                    except Exception:
                        pass

        if not element:
            print("⚠️ Input element not found within timeout or iframes")
            return False

        # Scroll to element and attempt to set value
        try:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        except Exception:
            pass
        time.sleep(0.2)

        # Try direct clear+send_keys first
        try:
            if clear_first:
                try:
                    element.clear()
                except Exception:
                    # ignore clear failure
                    pass
            element.click()
            element.send_keys(str(value))
            print("✅ Successfully input text into field (send_keys)")
            return True
        except Exception:
            # Fallback to JS value set
            try:
                if _set_value_js(element, value):
                    print("✅ Successfully input text into field (js fallback)")
                    return True
            except Exception as e:
                print(f"❌ JS fallback failed: {e}")

        print("❌ Error in safe_input: could not input value")
        return False

    except Exception as e:
        print(f"❌ Unexpected error in safe_input: {e}")
        try:
            driver.switch_to.default_content()
        except Exception:
            pass
        return False


def human_send_keys(element, text, min_delay=0.04, max_delay=0.14):
    """Type into element with small, random delays to appear human-like."""
    try:
        for ch in str(text):
            element.send_keys(ch)
            time.sleep(random.uniform(min_delay, max_delay))
        return True
    except Exception:
        return False


def login_to_bestbuy(driver, config):
    """
    Handle Best Buy login process
    
    Args:
        driver: WebDriver instance
        config: Configuration dictionary
    
    Returns:
        bool: True if login successful, False otherwise
    """
    try:
        print("🔐 Starting Best Buy login process...")
        # Step 1: Click account menu button
        print("📋 Step 1: Clicking account menu...")
        if not safe_click(driver, xpath="//button[@id='account-menu-account-button']/span"):
            print("❌ Failed to click account menu button")
            return False

        time.sleep(1)
        
        # Step 2: Click Account link
        print("📋 Step 2: Clicking Account link...")
        if not safe_click(driver, xpath="//a[contains(text(), 'Account') or @href='/customer/myaccount']"):
            # Try alternative selector
            if not safe_click(driver, css="a[href*='customer/myaccount'], a[href*='account']"):
                print("❌ Failed to click Account link")
                return False
        
        time.sleep(2)
        
        # Step 3: Click Sign In link  
        print("📋 Step 3: Clicking Sign In link...")
        sign_in_selectors = [
            "//a[contains(text(), 'Sign In') or contains(text(), 'Sign in')]",
            "//button[contains(text(), 'Sign In') or contains(text(), 'Sign in')]",
            "a[href*='signin'], button[data-track*='signin']"
        ]
        
        sign_in_clicked = False
        for selector in sign_in_selectors:
            if 'xpath' in locals() or selector.startswith('//'):
                if safe_click(driver, xpath=selector):
                    sign_in_clicked = True
                    break
            else:
                if safe_click(driver, css=selector):
                    sign_in_clicked = True
                    break
        
        if not sign_in_clicked:
            print("❌ Failed to click Sign In link")
            return False
        
        time.sleep(2)
        
        # Step 4: Enter email
        print("📋 Step 4: Entering email...")
        email_selectors = [
            "fld-e",  # ID
            "//input[@id='fld-e']",
            "//input[@type='email']",
            "input[type='email'], input[id*='email'], input[name*='email']"
        ]
        
        email_entered = False
        for selector in email_selectors:
            if selector == "fld-e":
                if safe_input(driver, config['account']['email'], element_id=selector):
                    email_entered = True
                    break
            elif selector.startswith('//'):
                if safe_input(driver, config['account']['email'], xpath=selector):
                    email_entered = True
                    break
            else:
                if safe_input(driver, config['account']['email'], css=selector):
                    email_entered = True
                    break
        
        if not email_entered:
            print("❌ Failed to enter email")
            return False
        
        time.sleep(1)
        
        # Step 5: Submit email form
        print("📋 Step 5: Submitting email form...")
        submit_selectors = [
            ".cia-form input[type='submit'], .cia-form button[type='submit']",
            "//form[@class='cia-form']//input[@type='submit']",
            "//form[@class='cia-form']//button[@type='submit']",
            "//button[@type='submit']",
            "//input[@type='submit']"
        ]
        
        form_submitted = False
        for selector in submit_selectors:
            if selector.startswith('//'):
                if safe_click(driver, xpath=selector):
                    form_submitted = True
                    break
            else:
                if safe_click(driver, css=selector):
                    form_submitted = True
                    break
        
        if not form_submitted:
            print("❌ Failed to submit email form")
            return False
        
        time.sleep(3)
        
        # Step 6: Select password option (if needed)
        print("📋 Step 6: Selecting password option...")
        try:
            password_radio_selectors = [
                "password-radio",
                "//input[@id='password-radio']",
                "//input[@type='radio' and contains(@id, 'password')]"
            ]
            
            for selector in password_radio_selectors:
                if selector == "password-radio":
                    if safe_click(driver, element_id=selector):
                        break
                elif selector.startswith('//'):
                    if safe_click(driver, xpath=selector):
                        break
        except:
            print("ℹ️ Password radio button not found (may not be needed)")
        
        time.sleep(1)
        
        # Step 7: Enter password
        print("📋 Step 7: Entering password...")
        password_selectors = [
            "fld-p1",  # ID
            "//input[@id='fld-p1']",
            "//input[@type='password']",
            "input[type='password'], input[id*='password'], input[name*='password']"
        ]
        
        password_entered = False
        for selector in password_selectors:
            if selector == "fld-p1":
                if safe_input(driver, config['account']['password'], element_id=selector):
                    password_entered = True
                    break
            elif selector.startswith('//'):
                if safe_input(driver, config['account']['password'], xpath=selector):
                    password_entered = True
                    break
            else:
                if safe_input(driver, config['account']['password'], css=selector):
                    password_entered = True
                    break
        
        if not password_entered:
            print("❌ Failed to enter password")
            return False
        
        time.sleep(1)
        
        # Step 8: Submit login form
        print("📋 Step 8: Submitting login form...")
        login_submit_selectors = [
            "//button[@type='submit']",
            "//input[@type='submit']",
            "button[type='submit'], input[type='submit']"
        ]
        
        login_submitted = False
        for selector in login_submit_selectors:
            if selector.startswith('//'):
                if safe_click(driver, xpath=selector):
                    login_submitted = True
                    break
            else:
                if safe_click(driver, css=selector):
                    login_submitted = True
                    break
        
        if not login_submitted:
            print("❌ Failed to submit login form")
            return False
        
        # Wait and verify login success
        print("⏰ Waiting for login to complete...")
        time.sleep(5)
        
        # Check for successful login indicators
        success_indicators = [
            "//span[contains(text(), 'Hi,') or contains(text(), 'Hello,')]",
            "//button[contains(@id, 'account-menu')]",
            "//*[contains(text(), 'My Account') or contains(text(), 'Account') and not(contains(text(), 'Sign'))]"
        ]
        
        for indicator in success_indicators:
            try:
                WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.XPATH, indicator))
                )
                print("✅ Login successful!")
                return True
            except TimeoutException:
                continue
        
        print("⚠️ Login status unclear - proceeding anyway")
        return True
        
    except Exception as e:
        print(f"❌ Error during login process: {e}")
        return False


def complete_checkout_flow(driver, config_path="checkout_config.json", proceed_to_payment=False):
    """
    Complete checkout flow after items are in cart
    
    Args:
        driver: WebDriver instance
        config_path: Path to configuration file
        proceed_to_payment: Whether to actually complete the purchase
    
    Returns:
        str: 'success', 'failed', 'stopped_at_payment'
    """
    try:
        print("🛒 Starting complete checkout flow...")
        
        # Load configuration
        config = load_config(config_path)
        if not config:
            print("❌ Could not load configuration")
            return 'failed'
        
        wait_timeout = config.get('preferences', {}).get('wait_timeout', 10)
        
        # Step 1: Login (if needed)
        print("🔐 Checking if login is needed...")
        
        # Check if already logged in
        try:
            driver.find_element(By.XPATH, "//span[contains(text(), 'Hi,') or contains(text(), 'Hello,')]")
            print("✅ Already logged in")
        except NoSuchElementException:
            print("🔐 Need to login...")
            if not login_to_bestbuy(driver, config):
                print("❌ Login failed")
                return 'failed'
        
        # Step 2: Navigate to cart if not already there
        print("🛒 Navigating to cart...")
        if 'cart' not in driver.current_url.lower():
            cart_selectors = [
                "//a[contains(@href, 'cart')]",
                "//button[contains(@class, 'cart')]",
                "a[href*='cart'], button[data-track*='cart']"
            ]
            
            cart_opened = False
            for selector in cart_selectors:
                if selector.startswith('//'):
                    if safe_click(driver, xpath=selector, wait_timeout=wait_timeout):
                        cart_opened = True
                        break
                else:
                    if safe_click(driver, css=selector, wait_timeout=wait_timeout):
                        cart_opened = True
                        break
            
            if not cart_opened:
                print("❌ Could not navigate to cart")
                return 'failed'
        
        time.sleep(2)
        
        # Step 3: Proceed to checkout
        print("🏁 Proceeding to checkout...")
        checkout_selectors = [
            "//button[contains(text(), 'Checkout') or contains(text(), 'checkout')]",
            "//a[contains(text(), 'Checkout') or contains(text(), 'checkout')]",
            "button[data-track*='checkout'], a[href*='checkout']",
            "//button[contains(@class, 'checkout')]"
        ]
        
        checkout_clicked = False
        original_url = driver.current_url
        for selector in checkout_selectors:
            if selector.startswith('//'):
                if safe_click(driver, xpath=selector, wait_timeout=wait_timeout):
                    checkout_clicked = True
                    break
            else:
                if safe_click(driver, css=selector, wait_timeout=wait_timeout):
                    checkout_clicked = True
                    break

        if not checkout_clicked:
            print("❌ Could not proceed to checkout")
            return 'failed'

        # Wait for checkout page to load - either URL change or presence of checkout form elements
        try:
            print("⏳ Waiting for checkout page to load...")
            WebDriverWait(driver, wait_timeout).until(
                lambda d: d.current_url != original_url and ('/checkout' in d.current_url or '/cart' in d.current_url or '/payment' in d.current_url)
            )
            print("✅ Checkout page navigated")
        except Exception:
            # Fallback: wait for a payment/shipping form element
            try:
                WebDriverWait(driver, wait_timeout).until(
                    EC.presence_of_element_located((By.XPATH, "//form | //input | //div[contains(@class,'checkout') or contains(@id,'checkout')]"))
                )
                print("✅ Checkout form detected")
            except Exception:
                print("⚠️ Could not verify checkout page load, proceeding anyway")
        
        # Step 4: Minimal shipping handling — populate single mobile phone field and continue
        print("📦 Handling shipping information (mobile only)...")

        # Use the mobile input xpath provided by the user
        # Prefer Phone_Number from project-level config.py (imported at module top), fall back to checkout config
        phone_value = None
        try:
            if Phone_Number:
                phone_value = str(Phone_Number).strip()
        except Exception:
            phone_value = None
        if not phone_value:
            phone_value = config.get('shipping', {}).get('phone') or config.get('preferences', {}).get('phone')
        if phone_value:
            phone_value = str(phone_value).strip()
        phone_xpath = "//*[@id=\"user.phone\"]"
        phone_full_xpath = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[1]/section/div[3]/section/section/div[2]/label/div/input"

        filled_phone = False
        if phone_value:
            try:
                # Try to focus & clear field first (short xpath preferred)
                try:
                    safe_click(driver, xpath=phone_xpath, wait_timeout=3)
                except Exception:
                    try:
                        safe_click(driver, xpath=phone_full_xpath, wait_timeout=2)
                    except Exception:
                        pass

                # Now input the phone (safe_input will clear first by default)
                if safe_input(driver, phone_value, xpath=phone_xpath, wait_timeout=5, clear_first=True):
                    print(f"✅ Filled phone using short xpath")
                    filled_phone = True
                elif safe_input(driver, phone_value, xpath=phone_full_xpath, wait_timeout=3, clear_first=True):
                    print(f"✅ Filled phone using full xpath")
                    filled_phone = True
            except Exception as e:
                print(f"⚠️ Could not fill phone field: {e}")

        if not filled_phone:
            print("⚠️ Phone not filled (field not found). Continuing anyway.")

        # Click the provided continue/checkout button on this step
        continue_button_xpath = "//*[@id=\"checkoutApp\"]/div[2]/div[1]/div[1]/main/div[3]/div[1]/section/div[3]/section/div/div/button"
        try:
            if safe_click(driver, xpath=continue_button_xpath, wait_timeout=8):
                print("✅ Clicked continue button on shipping step")
            else:
                print("⚠️ Could not click continue button on shipping step")
        except Exception as e:
            print(f"⚠️ Error clicking continue button: {e}")

        # Wait for navigation to payment/next step
        print("⏳ Waiting for next checkout/payment page to load...")
        # Give the page more time to load complex checkout flows
        page_wait = max(20, wait_timeout * 2)

         # Also card fields defined earlier (ensure they exist)
        card_number_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[1]/div/div[3]/input"
        expiry_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[2]/div[1]/div[2]/input"
        cvv_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[2]/div[2]/div[2]/input"


        # Important shipping/payment xpaths (user-provided full xpaths)
        first_name_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[4]/div[2]/div[1]/div[1]/div[2]/input"
        last_name_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[4]/div[2]/div[1]/div[2]/div[2]/input"
        address_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[4]/div[2]/div[2]/div[1]/div[2]/div/input"
        city_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[4]/div[2]/div[3]/div[2]/input"
        state_select_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[4]/div[2]/div[4]/div[1]/div[2]/select"
        state_option45 = state_select_full + "/option[45]"
        zip_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[4]/div[2]/div[5]/div[2]/input"
        place_order_button_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[2]/div/div[2]/div/button"

       
        # Wait until at least one of the key shipping/payment inputs appears
        key_xpaths = [card_number_full, first_name_full, address_full, phone_full_xpath]
        found_any = False
        for xp in key_xpaths:
            try:
                WebDriverWait(driver, page_wait).until(EC.presence_of_element_located((By.XPATH, xp)))
                found_any = True
                print(f"✅ Detected checkout element: {xp}")
                break
            except Exception:
                continue

        if not found_any:
            print("⚠️ Next page did not load within extended timeout, continuing to attempt to fill fields when possible")

        time.sleep(1)

        # QUICK: populate payment fields early so card data is available before shipping name
        print("💳 (Early) Filling payment details (card number, expiry, CVV) before shipping fields")
        payment = config.get('payment', {})
        card_number = payment.get('card_number', '')
        expiry_month = payment.get('expiry_month', '')
        expiry_year = payment.get('expiry_year', '')
        cvv = payment.get('cvv', '')
        cardholder = payment.get('cardholder_name', '')

        # derive combined expiry as MM/YY and prefer project-level overrides if present
        def _normalize_expiry(month, year, raw):
            try:
                # If both month and year provided, prefer them (pad month, take last two of year)
                if month and year:
                    mm = str(month).zfill(2)
                    yy = str(year)[-2:]
                    return f"{mm}/{yy}"

                s = str(raw or '').strip()
                s = s.replace(' ', '').replace('-', '/').replace('\\\u00A0','')
                if '/' in s:
                    parts = s.split('/')
                    mm = parts[0].zfill(2) if parts[0] else ''
                    yy = parts[1][-2:] if len(parts) > 1 else ''
                    if mm and yy:
                        return f"{mm}/{yy}"

                # If input is continuous digits like MMYY or MMYYYY
                digits = ''.join(ch for ch in s if ch.isdigit())
                if len(digits) >= 4:
                    return f"{digits[:2]}/{digits[2:4]}"
            except Exception:
                pass
            return str(raw or '')

        expiry_value = _normalize_expiry(expiry_month, expiry_year, expiry_month or expiry_year)

        card_val = globals().get('CARD_NUMBER', card_number)
        expiry_val = globals().get('EXPIRY', expiry_value)
        cvv_val = globals().get('CVV', cvv)

    # (Removed duplicate early payment/shipping block)

        # Pause briefly before continuing to payment
        time.sleep(1)

        # Consolidated payment sequence: click -> human-type card, expiry (MM/YY), cvv
        print("💳 Filling payment fields (human-typing sequence)")
        payment = config.get('payment', {})
        card_number = payment.get('card_number', '')
        expiry_month = payment.get('expiry_month', '')
        expiry_year = payment.get('expiry_year', '')
        cvv = payment.get('cvv', '')
        cardholder = payment.get('cardholder_name', '')

        # compute expiry in MM/YY
        if expiry_month and expiry_year:
            expiry_value = f"{str(expiry_month).zfill(2)}/{str(expiry_year)[-2:]}"
        else:
            expiry_value = str(expiry_month or expiry_year or '').strip()

        # selectors
        card_number_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[1]/div/div[3]/input"
        expiry_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[2]/div[1]/div[2]/input"
        cvv_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[1]/div[2]/div[1]/div/div/div[3]/div[2]/div[2]/div[2]/input"

        def _human_type_into(xpath, value):
            try:
                # focus/click
                safe_click(driver, xpath=xpath, wait_timeout=3)
            except Exception:
                pass
            try:
                el = WebDriverWait(driver, 4).until(EC.presence_of_element_located((By.XPATH, xpath)))
                try:
                    el.click()
                except Exception:
                    pass
                if human_send_keys(el, value):
                    print(f"✅ Human-typed into {xpath}")
                    return True
            except Exception:
                pass
            # fallback to safe_input
            if safe_input(driver, value, xpath=xpath, wait_timeout=3, clear_first=True):
                print(f"✅ Fallback input into {xpath}")
                return True
            return False

        # Card
        if card_number:
            _human_type_into(card_number_full, card_number)

        # Expiry (single MM/YY box)
        if expiry_value:
            _human_type_into(expiry_full, expiry_value)

        # CVV
        if cvv:
            _human_type_into(cvv_full, cvv)

        # Then populate shipping fields (first name, last name, address, city, state, zip)
        print("📦 Filling shipping fields using provided full xpaths when available...")
        shipping = config.get('shipping', {})
        first_name_val = globals().get('FIRST_NAME', shipping.get('first_name', ''))
        last_name_val = globals().get('LAST_NAME', shipping.get('last_name', ''))
        address_val = globals().get('ADDRESS_LINE1', shipping.get('address_line1', ''))
        city_val = globals().get('CITY', shipping.get('city', ''))
        state_val = globals().get('STATE', shipping.get('state', ''))
        zip_val = globals().get('ZIP_CODE', shipping.get('zip_code', ''))

        try:
            if first_name_val:
                WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, first_name_full)))
                safe_input(driver, first_name_val, xpath=first_name_full, wait_timeout=4, clear_first=True)
                print("✅ Filled first name")
        except Exception:
            print("⚠️ Could not fill first name via full xpath")

        try:
            if last_name_val:
                WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, last_name_full)))
                safe_input(driver, last_name_val, xpath=last_name_full, wait_timeout=4, clear_first=True)
                print("✅ Filled last name")
        except Exception:
            print("⚠️ Could not fill last name via full xpath")

        try:
            if address_val:
                WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, address_full)))
                safe_input(driver, address_val, xpath=address_full, wait_timeout=4, clear_first=True)
                print("✅ Filled address")
        except Exception:
            print("⚠️ Could not fill address via full xpath")

        try:
            if city_val:
                WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, city_full)))
                safe_input(driver, city_val, xpath=city_full, wait_timeout=4, clear_first=True)
                print("✅ Filled city")
        except Exception:
            print("⚠️ Could not fill city via full xpath")

        try:
            sel_el = WebDriverWait(driver, 6).until(EC.presence_of_element_located((By.XPATH, state_select_full)))
            try:
                if state_val:
                    Select(sel_el).select_by_visible_text(state_val)
                    print("✅ Selected state by visible text")
            except Exception:
                print("⚠️ Could not select state via visible text or option[45]")
        except Exception:
            print("⚠️ State select not found")

        try:
            if zip_val:
                WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, zip_full)))
                safe_input(driver, zip_val, xpath=zip_full, wait_timeout=4, clear_first=True)
                print("✅ Filled zip code")
        except Exception:
            print("⚠️ Could not fill zip via full xpath")

        # Click the final place order / continue button (full xpath) and then wait for user command
        place_order_button_full = "/html/body/div[1]/div[2]/div/div[2]/div[1]/div[1]/main/div[3]/div[2]/div/section/div[2]/div/div[2]/div/button"
        try:
            if safe_click(driver, xpath=place_order_button_full, wait_timeout=6):
                print(f"✅ Clicked place-order button (full xpath): {place_order_button_full}")
            else:
                print("⚠️ Could not click place-order via full xpath")
        except Exception as e:
            print(f"⚠️ Error clicking place-order button: {e}")

        # Pause and wait for user command before proceeding/submitting
        cmd = input("⏳ Waiting for user command. Press Enter to continue or type 'cancel' to abort: ")
        if str(cmd).strip().lower() == 'cancel':
            print("❌ User aborted after review")
            return 'user_aborted'
        print("✅ User confirmed — continuing from manual pause")
        # For safety we stop here; implement submission if you want automatic payment
        return 'stopped_at_payment'
        
    except Exception as e:
        print(f"❌ Error in checkout flow: {e}")
        return 'failed'


# Example usage function
def run_checkout_example(driver):
    """
    Example of how to use the checkout flow
    """
    print("🚀 Running checkout flow example...")
    
    # This assumes you already have items in cart and are ready to checkout
    result = complete_checkout_flow(
        driver=driver,
        config_path="checkout_config.json",
        proceed_to_payment=False  # Set to True only when ready to actually purchase
    )
    
    if result == 'success':
        print("✅ Checkout completed successfully!")
    elif result == 'stopped_at_payment':
        print("⏸️ Stopped at payment page - review and complete manually if desired")
    else:
        print("❌ Checkout failed")
    
    return result


def wait_for_command(driver):
    """Keep browser open until user decides to close it."""
    print("Browser is running. Type enter to exit.")
    input()
    driver.quit()
    print("Browser closed.")
