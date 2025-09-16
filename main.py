import time, json
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException

# --- Chrome options ---
options = uc.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

location = input("Enter a location to search for homes: ").strip()
num_pages = int(input("How many pages do you want to scrape: ").strip())

# Ask user for filter options
min_beds = input("Enter minimum bedrooms (/1/2/3/4/5), or leave blank: ").strip()
min_baths = input("Enter minimum bathrooms (/1/2/3/4/5), or leave blank: ").strip()
min_price = input("Enter minimum price (or leave blank for Any): ").strip()
max_price = input("Enter maximum price (or leave blank for Any): ").strip()

min_sqft = input("Enter minimum square foot (or leave blank for Any): ").strip()
max_sqft = input("Enter maximum square foot (or leave blank for Any): ").strip()

min_lot_size = input("Enter minimum lot size in sqft (or leave blank for Any): ").strip()
max_lot_size = input("Enter maximum lot size in sqft (or leave blank for Any): ").strip()
# Phase 1 – Scrape and save all listing links
driver = uc.Chrome(options=options)
wait = WebDriverWait(driver, 20)

# --- Search ---
driver.get("https://www.century21.com/")
search_box = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@id='homePage-fts-input']")))
search_box.clear()
search_box.send_keys(location)
time.sleep(1)
search_box.send_keys(Keys.RETURN)
print(f"Searching for: {location}")

# #price filter
try:
    price_button = wait.until(EC.element_to_be_clickable(
        (By.XPATH, '//button[contains(@class,"propertySearchPriceFilter") and normalize-space(text())="Price"]')))
    driver.execute_script("arguments[0].click();", price_button)
    time.sleep(1)

    if min_price:
        min_price_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@id="minprice"]')))
        min_price_input.clear()
        min_price_input.send_keys(min_price)

    if max_price:
        max_price_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@id="maxprice"]')))
        max_price_input.clear()
        max_price_input.send_keys(max_price)

        time.sleep(3)
   
    cross_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, '//button[@type="button" and contains(@class,"btn-close") and @data-bs-dismiss="offcanvas"]')))
    driver.execute_script("arguments[0].click();", cross_btn)
    print ("sucessful input")

except TimeoutException:
    print("Price filter not found or timed out. Continuing without price filters.")

time.sleep(2)

#lot size for the property

try:
    lot_size_button = wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, 'button.propertySearchSizeFilter')))
    driver.execute_script("arguments[0].click();", lot_size_button)
    time.sleep(1)
    #min. sq foot
    if min_sqft.lower() != "any":
        min_sqft_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@id="minsqft"]')))
        min_sqft_input.clear()
        min_sqft_input.send_keys(min_sqft)
        time.sleep(1)

    if max_sqft.lower() != "any":
        max_sqft_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@id="maxsqft"]')))
        max_sqft_input.clear()
        max_sqft_input.send_keys(max_sqft)
        time.sleep(2)
    
    if min_lot_size.lower() != "any":
        min_lot_size_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@id="minacres"]')))
        min_lot_size_input.clear()
        min_lot_size_input.send_keys(min_lot_size)
        time.sleep(1)

    if max_lot_size.lower() != "any":
        max_lot_size_input = wait.until(EC.presence_of_element_located((By.XPATH, '//input[@id="maxacres"]')))
        max_lot_size_input.clear()
        max_lot_size_input.send_keys(max_lot_size)
        time.sleep(1)
    time.sleep(3)


    cross_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, '//button[@type="button" and contains(@class,"btn-close") and @data-bs-dismiss="offcanvas"]')))
    driver.execute_script("arguments[0].click();", cross_btn)
    print ("sucessful input")
    time.sleep(1)
    print("Lot size filter applied.")
except TimeoutException:
    print("Lot size filter not found or timed out. Continuing without lot size filters.")





# --- Apply Beds & Baths filter ---

try:
    beds_baths_filter = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[contains(@class, 'propertySearchBedsBathsFilter')]")))
    beds_baths_filter.click()
    time.sleep(1)

    # Beds (only select if provided and not "any")
    if min_beds.strip() and min_beds.lower() != "any":
        bed_label_xpath = f"//div[@id='beds']//label[@for='beds_{min_beds}']"
        bed_label = wait.until(EC.element_to_be_clickable((By.XPATH, bed_label_xpath)))
        driver.execute_script("arguments[0].click();", bed_label)

    # Baths (only select if provided and not "any")
    if min_baths.strip() and min_baths.lower() != "any":
        bath_label_xpath = f"//div[@id='baths']//label[@for='baths_{min_baths}']"
        bath_label = wait.until(EC.element_to_be_clickable((By.XPATH, bath_label_xpath)))
        driver.execute_script("arguments[0].click();", bath_label)

    # Always click View Results
    view_results_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//*[@id='propertySearchBedsBathsFilter']//button[contains(.,'View Results')]")))
    driver.execute_script("arguments[0].click();", view_results_btn)
    time.sleep(3)

except TimeoutException:
    print("Beds/Baths filter not found or timed out. Continuing without filters.")


 # --- Refresh page to stabilize results ---
    driver.refresh()
    print("Page refreshed after applying filters. Waiting for listings...")
    wait.until(EC.presence_of_all_elements_located(
        (By.XPATH, "//a[contains(@href, '/property/') and not(contains(@href,'agent'))]")))
    time.sleep(2)

except TimeoutException:
    print("Beds/Baths filter not found or timed out. Continuing without filters.")

# --- Scrape listings ---
all_links = []
for page in range(1, num_pages + 1):
    try:
        listings = wait.until(
            EC.presence_of_all_elements_located(
                (By.XPATH, "//a[contains(@href, '/property/') and not(contains(@href, 'agent'))]")
            )
        )
        page_links = [a.get_attribute("href") for a in listings if a.get_attribute("href")]
        print(f"Page {page}: Found {len(page_links)} listings")
        all_links.extend(page_links)

        if page == num_pages:
            break

        current_url = driver.current_url
        first_link = page_links[0] if page_links else None

        next_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@aria-label='next']")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_button)
        driver.execute_script("arguments[0].click();", next_button)
        print("Moving to next page")

        try:
            wait.until(EC.url_changes(current_url))
        except TimeoutException:
            wait.until(lambda d: d.find_elements(
                By.XPATH, "//a[contains(@href, '/property/') and not(contains(@href, 'agent'))]")[0]
                .get_attribute("href") != first_link)

        time.sleep(2)

    except TimeoutException:
        print(f"Timed out loading listings on page {page}.")
        break

print(f"\nTotal links scraped: {len(all_links)}")
driver.quit()

with open("century21_links.json", "w") as f:
    json.dump(all_links, f, indent=2)

print(f"Saved {len(all_links)} links to century21_links.json")

# Phase 2 – Multi-tab fast scraping of saved links
def scrape_property(driver):
    wait = WebDriverWait(driver, 20)
    price = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "h2.property-price strong"))
    ).text.strip()
    specs = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "p.property-specs"))
    ).text.strip()

    try:
        est_payment = driver.find_element(By.CSS_SELECTOR, "div.est-payment h3 strong").text.strip()
    except:
        est_payment = "N/A"

    features = {}
    try:
        feature_items = driver.find_elements(By.CSS_SELECTOR, "#propertyFeaturesTable li")
        for item in feature_items:
            key = item.find_element(By.CSS_SELECTOR, ".cell_1").text.strip()
            value = item.find_element(By.CSS_SELECTOR, ".cell_2").text.strip()
            features[key] = value
    except:
        features = {}

    return {
        "url": driver.current_url,
        "price": price,
        "specs": specs,
        "estimated_payment": est_payment,
        "features": features
    }

# --- Load saved links ---
with open("century21_links.json") as f:
    links_list = json.load(f)

tab_count = 7
options = uc.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = uc.Chrome(options=options)
results = []

driver.get("about:blank")
for _ in range(tab_count - 1):
    driver.execute_script("window.open('about:blank','_blank');")
tabs = driver.window_handles

url_index = 0

for handle in tabs:
    if url_index >= len(links_list):
        break
    driver.switch_to.window(handle)
    driver.get(links_list[url_index])
    url_index += 1

while True:
    for handle in tabs:
        driver.switch_to.window(handle)
        current_url = driver.current_url
        if current_url == "about:blank":
            continue
        try:
            data = scrape_property(driver)
            results.append(data)
            print(f"[{len(results)}/{len(links_list)}] Scraped {current_url}")
        except TimeoutException:
            print(f"Timeout scraping {current_url}")

        if url_index < len(links_list):
            driver.get(links_list[url_index])
            url_index += 1
        else:
            driver.get("about:blank")
        time.sleep(1.5)

    all_blank = True
    for h in tabs:
        driver.switch_to.window(h)
        if driver.current_url != "about:blank":
            all_blank = False
            break
    if all_blank:
        break

with open("century21_data.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"Scraped {len(results)} properties. Data saved to century21_data.json")
driver.quit()
