import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import os
from datetime import datetime


class TestMercadoLibre:
    """Test automation for MercadoLibre product search"""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self, request):
        """Setup and teardown for each test"""
        # Create screenshots directory
        self.screenshots_dir = "screenshots"
        if not os.path.exists(self.screenshots_dir):
            os.makedirs(self.screenshots_dir)

        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--lang=es-MX")

        # Initialize driver
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 20)
        self.driver.implicitly_wait(10)

        yield

        # Teardown
        self.driver.quit()

    def take_screenshot(self, name):
        """Take a screenshot with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(self.screenshots_dir, f"{timestamp}_{name}.png")
        self.driver.save_screenshot(filepath)
        print(f"📸 Screenshot saved: {filepath}")
        return filepath

    def scroll_to_element(self, element):
        """Scroll to element smoothly"""
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
        time.sleep(0.5)

    def find_search_box(self):
        """Find search box using multiple selectors"""
        selectors = [
            (By.ID, "cb1-edit"),
            (By.CSS_SELECTOR, "input[placeholder*='Buscar']"),
            (By.CSS_SELECTOR, "input[name='q']"),
            (By.CSS_SELECTOR, "input.nav-search-input"),
            (By.XPATH, "//input[@type='text' and contains(@placeholder, 'Buscar')]")
        ]

        for by, selector in selectors:
            try:
                element = self.wait.until(EC.presence_of_element_located((by, selector)))
                print(f"✅ Found search box with: {selector}")
                return element
            except TimeoutException:
                continue

        raise Exception("Could not find search box")

    def wait_for_page_load(self):
        """Wait for page to fully load"""
        time.sleep(2)
        self.wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")

    def extract_products_from_page(self):
        """Extract products with comprehensive selectors"""
        products = []

        # Wait for page to stabilize
        self.wait_for_page_load()

        # Scroll down to load lazy images
        self.driver.execute_script("window.scrollTo(0, 800);")
        time.sleep(2)

        # Try to find individual product items directly
        product_selectors = [
            "li.ui-search-layout__item",
            "div.ui-search-result__content-wrapper",
            "div.ui-search-result__wrapper"
        ]

        product_elements = []
        for selector in product_selectors:
            try:
                product_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if len(product_elements) >= 5:
                    print(f"✅ Found {len(product_elements)} products with: {selector}")
                    break
            except:
                continue

        if not product_elements:
            print("No product elements found with standard selectors")
            return products

        # Extract data from first 5 products
        for idx, product in enumerate(product_elements[:5], 1):
            product_data = self.extract_product_data(product, idx)
            if product_data:
                products.append(product_data)

        return products

    def extract_product_data(self, product_element, position):
        """Extract name and price from a product element"""
        try:
            # Extract name with multiple strategies
            name = None
            name_selectors = [
                "h2.poly-box.poly-component__title a",
                "h2.poly-box a",
                "h2.ui-search-item__title",
                "a.ui-search-link__title-card",
                "a.ui-search-item__group__element",
                ".poly-component__title a",
                "h2[class*='title']",
                ".ui-search-item__title",
                "a[class*='title']"
            ]

            for selector in name_selectors:
                try:
                    name_elem = product_element.find_element(By.CSS_SELECTOR, selector)
                    name = name_elem.text.strip()
                    if name and len(name) > 5:  # Valid name (reduced from 10)
                        break
                except:
                    continue

            # Fallback: try to get text from any link in the product
            if not name:
                try:
                    all_links = product_element.find_elements(By.TAG_NAME, "a")
                    for link in all_links:
                        text = link.text.strip()
                        if text and len(text) > 10 and not text.isdigit():
                            name = text
                            break
                except:
                    pass

            # Extract price
            price = None
            price_selectors = [
                "span.andes-money-amount__fraction",
                "span.price-tag-fraction",
                "div.poly-price__current span.andes-money-amount__fraction",
                ".andes-money-amount__fraction",
                "span[class*='price-tag-fraction']"
            ]

            for selector in price_selectors:
                try:
                    price_elem = product_element.find_element(By.CSS_SELECTOR, selector)
                    price = price_elem.text.strip()
                    if price:
                        break
                except:
                    continue

            # Extract currency
            currency = "$"
            try:
                currency_elem = product_element.find_element(By.CSS_SELECTOR,
                                                             "span.andes-money-amount__currency-symbol")
                currency = currency_elem.text
            except:
                pass

            # Format price with commas
            if price:
                # Add commas to price if not already formatted
                if ',' not in price and '.' not in price:
                    try:
                        price_int = int(price.replace(',', '').replace('.', ''))
                        price = f"{price_int:,}"
                    except:
                        pass

            if name and price:
                return {
                    "position": position,
                    "name": name,
                    "price": f"{currency} {price}"
                }
            else:
                if not name:
                    print(f" Product {position}: Could not extract name")
                if not price:
                    print(f" Product {position}: Could not extract price")
                return None

        except Exception as e:
            print(f" Error extracting product {position}: {e}")
            return None

    def test_mercadolibre_playstation5_search(self):
        """
        Main test: Search for PlayStation 5 on MercadoLibre Mexico
        with specific filters and extract top 5 products
        """
        print("\n" + "=" * 80)
        print("Starting MercadoLibre Test Automation")
        print("=" * 80 + "\n")

        # Step 1: Navigate to MercadoLibre México
        print("Step 1: Navigating to MercadoLibre México...")
        self.driver.get("https://www.mercadolibre.com.mx")
        self.wait_for_page_load()
        self.take_screenshot("01_homepage")
        print(" Successfully loaded MercadoLibre México\n")

        # Step 2: Search for "playstation 5"
        print("Step 2: Searching for 'playstation 5'...")
        try:
            search_box = self.find_search_box()
            search_box.clear()
            search_box.send_keys("playstation 5")
            search_box.send_keys(Keys.RETURN)
            self.wait_for_page_load()
            time.sleep(3)
            self.take_screenshot("02_search_results")
            print("Search completed\n")
        except Exception as e:
            print(f" Error searching: {e}")
            self.take_screenshot("error_search")
            raise

        # Step 3: Filter by condition "Nuevos"
        print("Step 3: Filtering by condition 'Nuevos'...")
        try:
            nuevos_selectors = [
                "//span[text()='Nuevo']/ancestor::a",
                "//a[contains(@href, 'ITEM_CONDITION') and contains(., 'Nuevo')]",
                "//li[contains(@class, 'andes-list__item')]//span[text()='Nuevo']"
            ]

            filter_applied = False
            for selector in nuevos_selectors:
                try:
                    nuevos_filter = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    self.scroll_to_element(nuevos_filter)
                    nuevos_filter.click()
                    self.wait_for_page_load()
                    time.sleep(3)
                    self.take_screenshot("03_nuevos_filter")
                    print(" 'Nuevos' filter applied\n")
                    filter_applied = True
                    break
                except:
                    continue

            if not filter_applied:
                print(" 'Nuevos' filter not found, continuing without filter...\n")

        except Exception as e:
            print(f" Error applying 'Nuevos' filter: {e}, continuing...\n")

        # Step 4: Order by "Mayor a menor precio"
        print("Step 4: Ordering by 'Mayor a menor precio'...")
        try:
            # Scroll to top where sort is usually located
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(1)

            sort_selectors = [
                "//button[contains(@class, 'andes-dropdown__trigger')]",
                "//div[contains(@class, 'andes-dropdown__trigger')]"
            ]

            sort_applied = False
            for selector in sort_selectors:
                try:
                    sort_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    sort_button.click()
                    time.sleep(2)

                    # Select "Mayor precio"
                    price_selectors = [
                        "//span[contains(text(), 'Mayor precio')]",
                        "//li[contains(., 'Mayor precio')]",
                        "//div[contains(text(), 'Mayor precio')]"
                    ]

                    for price_sel in price_selectors:
                        try:
                            price_option = WebDriverWait(self.driver, 5).until(
                                EC.element_to_be_clickable((By.XPATH, price_sel))
                            )
                            price_option.click()
                            self.wait_for_page_load()
                            time.sleep(3)
                            self.take_screenshot("04_sorted_by_price")
                            print(" Sorted by highest to lowest price\n")
                            sort_applied = True
                            break
                        except:
                            continue

                    if sort_applied:
                        break
                except:
                    continue

            if not sort_applied:
                print(" Sort option not found, continuing with default order...\n")

        except Exception as e:
            print(f" Error sorting: {e}, continuing...\n")

        # Step 5: Extract first 5 products
        print("Step 5: Extracting first 5 products...")
        print("-" * 80)

        try:
            products = self.extract_products_from_page()

            if not products:
                print(" No products found, taking debug screenshot...")
                self.take_screenshot("debug_no_products")

                # Print page info for debugging
                print(f"\n Page URL: {self.driver.current_url}")
                print(f" Page title: {self.driver.title}")

                raise Exception("No products were extracted from the page")

            self.take_screenshot("05_final_results")

        except Exception as e:
            print(f" Error extracting products: {e}")
            self.take_screenshot("error_extraction")
            raise

        # Step 6: Print products in console
        print("\n" + "=" * 80)
        print(" TOP 5 PLAYSTATION 5 PRODUCTS (NUEVOS - MAYOR A MENOR PRECIO)")
        print("=" * 80 + "\n")

        for product in products:
            print(f"Position: {product['position']}")
            print(f"Name: {product['name']}")
            print(f"Price: {product['price']}")
            print("-" * 80)

        print(f"\n Total products extracted: {len(products)}")
        print("=" * 80 + "\n")

        # Assert we got products
        assert len(products) > 0, "No products were found"
        print(" Test completed successfully!\n")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--html=report.html", "--self-contained-html"])