# Best Buy Bot

This project automates the process of adding products to cart and checking out on Best Buy using Selenium WebDriver (Python).

## Features
- Reads products from `products.csv` and attempts to add them to cart.
- Tracks unavailable products in `unavailable_products.csv` and successful ones in `successful_products.csv`.
- Automatically fills checkout form with card and address details.
- Handles dynamic product page DOMs and popups.
- Updates CSVs: removes products from unavailable list when successfully added to cart.

## How It Works
1. **Product Processing**
   - Products are read from `products.csv` (columns: `product_url`, `quantity`).
   - For each product, the bot navigates to the product page and tries to add it to cart.
   - If successful, the product is added to `successful_products.csv` and removed from `unavailable_products.csv`.
   - If unavailable, it is added to `unavailable_products.csv`.

2. **Checkout Flow**
   - After adding products, the bot proceeds to checkout.
   - Card details (number, expiry, CVV) and address details are filled automatically.
   - The bot waits for user input after clicking the final place order button.

3. **CSV Files**
   - `products.csv`: List of products to process.
   - `unavailable_products.csv`: Products that could not be added to cart.
   - `successful_products.csv`: Products successfully added to cart.

## Configuration
- **Card and Address Details**: These are set in `checkout_config.json` or `config.py`.
  - Edit `checkout_config.json` to update your card and address info:
    ```json
    {
      "card_number": "YOUR_CARD_NUMBER",
      "expiry": "MM/YY",
      "cvv": "YOUR_CVV",
      "first_name": "YOUR_FIRST_NAME",
      "last_name": "YOUR_LAST_NAME",
      "address": "YOUR_ADDRESS",
      "city": "YOUR_CITY",
      "state": "YOUR_STATE",
      "zip": "YOUR_ZIP_CODE",
      "phone": "YOUR_PHONE_NUMBER",
      "email": "YOUR_EMAIL"
    }
    ```
  - You can also update values in `config.py` if used.

- **Changing Card/Address**:
  - Open `checkout_config.json` in a text editor.
  - Replace the placeholder values with your actual details.
  - Save the file before running the bot.

## How to Run
1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. Run the bot:
   ```powershell
   python main.py
   ```

## Undetected Browser
- The bot can use `undetected-chromedriver` to help bypass bot detection on Best Buy.
- To enable, ensure `undetected-chromedriver` is installed (see requirements below).
- In your code, replace standard Selenium Chrome driver initialization with:
  ```python
  import undetected_chromedriver as uc
  driver = uc.Chrome()
  ```
- This will launch Chrome in a way that is less likely to be detected as a bot.

## Notes
- Make sure `chromedriver.exe` matches your Chrome version if not using undetected-chromedriver.
- Update product URLs and quantities in `products.csv` as needed.
- The bot will handle unavailable products and update CSVs automatically.
- For best results, use undetected-chromedriver to avoid bot detection.

## Troubleshooting
- If you get errors about missing fields, check your config files and CSVs for correct formatting.
- For Selenium errors, ensure your Chrome and chromedriver versions are compatible.
- If Best Buy blocks automation, switch to undetected-chromedriver as described above.

## File Overview
- `main.py`: Entry point for the bot.
- `functions.py`: Core logic for product processing and checkout.
- `config.py`, `checkout_config.json`: Configuration files for card/address details.
- `products.csv`, `unavailable_products.csv`, `successful_products.csv`: Product tracking.
- `chromedriver-win64/`: ChromeDriver binary.

---

For any changes, always update the config files and CSVs as described above. If you need to change the checkout logic, edit `functions.py`.

## Security Warning
- Never share your card or address details with anyone.
- Always keep your config files private and secure.
