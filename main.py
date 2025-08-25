# main.py
from functions import *
import json

CONFIG_PATH = "checkout_config.json"


def main():
    # Ask user for delivery method before launching browser
    # _prompt_delivery_method()

    driver = start_browser()

    try:
        # If already logged in, skip the login flow
        if is_logged_in(driver):
            print("✅ Already logged in — skipping login flow.")
            try:
                save_cookies(driver, cookie_path)
            except Exception:
                pass
            logged = True
        else:
            logged = login_flow(driver, cookie_path)

        # If logged in now, start processing products
        if logged:
            try:
                process_products_from_csv(driver, 'products.csv')
                # After adding products to cart, ensure cart page is open (non-blocking)
                try:
                    navigate_to_cart(driver, auto_proceed=True)
                except Exception:
                    pass
                # Then attempt to run the checkout flow
                try:
                    result = complete_checkout_flow(driver, config_path="checkout_config.json", proceed_to_payment=False)
                    print(f"ℹ️ complete_checkout_flow result: {result}")
                except Exception as e:
                    print(f"⚠️ Error running checkout flow: {e}")
            except Exception as e:
                print(f"⚠️ Error processing products: {e}")

        wait_for_command(driver)      # Your next automation step after login
    except Exception as e:
        print(f"❌ Automation failed: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
