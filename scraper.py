from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
from geo_analyzer import generate_analysis_prompt_from_scraper
from openai import OpenAI
        
import os
import time
import random
import io
import sys

# Load environment variables from .env file
load_dotenv()

# Get credentials from environment variables
URL = os.getenv("URL")
EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")
SEARCH_QUERY = os.getenv("SEARCH_QUERY")
MAX_GENERATION_TIMEOUT = int(os.getenv("MAX_GENERATION_TIMEOUT", "60"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def human_delay(min_seconds=0.5, max_seconds=2.0):
    """Sleep for a random amount of time to mimic human behavior."""
    time.sleep(random.uniform(min_seconds, max_seconds))


def human_type(element, text, min_delay=0.05, max_delay=0.15):
    """Type text character by character with random delays like a human."""
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(min_delay, max_delay))


def generate_geo_analysis(response_text, products_data, sources_data, query, metrics, raw_scraper_output):
    """Generate GEO analysis prompt from scraped data with new simplified structure."""
    print("\n" + "=" * 80)
    print("GENERATING GEO ANALYSIS PROMPT")
    print("=" * 80)
    
    geo_prompt = generate_analysis_prompt_from_scraper(
        response_text=response_text,
        product_links=products_data,
        sources=sources_data,
        query=query,
        metrics=metrics,
        raw_scraper_output=raw_scraper_output
    )
    
    print("\n✓ GEO Analysis Prompt generated")
    print(f"\n📊 Summary:")
    print(f"  - Full Response: {len(response_text)} characters")
    print(f"  - Product Links: {len(products_data)} products")
    print(f"  - Sources: {len(sources_data)} citations")
    print(f"  - Raw Output: {len(raw_scraper_output)} characters")
    
    return geo_prompt


def send_to_gpt4_for_analysis(geo_prompt):
    """Send the GEO analysis prompt to GPT-4 and save the results."""
    print("\n" + "=" * 80)
    print("SENDING TO GPT-4 FOR ANALYSIS")
    print("=" * 80)
    
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        print("\n⏳ Waiting for GPT-4 analysis...")
        
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",  # GPT-4 Turbo (latest)
            messages=[
                {"role": "user", "content": geo_prompt}
            ],
            temperature=0.7,
            max_tokens=4096,
            response_format={"type": "json_object"}  # Request JSON output
        )
        
        analysis_json = response.choices[0].message.content
        
        # Save JSON analysis to file
        with open('geo_analysis_report.json', 'w', encoding='utf-8') as f:
            f.write(analysis_json)
        
        print("\n✅ Analysis complete!")
        print(f"📊 Report saved to: geo_analysis_report.json")
        
        # Also save a prettified version for readability
        import json
        try:
            parsed = json.loads(analysis_json)
            with open('geo_analysis_report_pretty.json', 'w', encoding='utf-8') as f:
                json.dump(parsed, f, indent=2, ensure_ascii=False)
            print(f"📄 Pretty version saved to: geo_analysis_report_pretty.json")
        except json.JSONDecodeError:
            print("⚠️  Warning: Could not parse JSON for pretty printing")
        
        print(f"\n💰 API Usage:")
        print(f"  - Prompt tokens: {response.usage.prompt_tokens}")
        print(f"  - Completion tokens: {response.usage.completion_tokens}")
        print(f"  - Total tokens: {response.usage.total_tokens}")
        
    except Exception as e:
        print(f"\n❌ Error calling OpenAI API: {e}")
        print("💾 Saving prompt to file instead...")
        
        with open('geo_analysis_prompt.txt', 'w', encoding='utf-8') as f:
            f.write(geo_prompt)
        
        print("✓ Prompt saved to 'geo_analysis_prompt.txt'")
    
    print("\n" + "=" * 80)


def login_to_chatgpt(driver, wait):
    """Handle the login flow."""
    try:
        login_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="login-button"]'))
        )
        print(f"Found desktop login button: {login_button.text}")
    except:
        print("Desktop login button not found, trying mobile version...")
        login_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="mobile-login-button"]'))
        )
        print(f"Found mobile login button: {login_button.text}")
    
    login_button.click()
    
    human_delay(1, 2)  # Wait for page transition
    
    # Wait for email input field to appear
    email_input = wait.until(
        EC.presence_of_element_located((By.ID, "email"))
    )
    
    human_delay(0.5, 1.5)  # Pause before typing like a human
    
    # Type email address with human-like typing speed
    human_type(email_input, EMAIL)
    
    print("Email entered successfully")

    human_delay(0.5, 1.0)  # Brief pause before clicking

    # Click the continue button
    continue_button = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
    )
    continue_button.click()
    
    print("Clicked continue button")
    
    # Wait for password input field to appear
    password_input = wait.until(
        EC.presence_of_element_located((By.ID, "«r1»-current-password"))
    )
    
    human_delay(0.5, 1.5)  # Pause before typing password
    
    # Type password with human-like typing speed
    human_type(password_input, PASSWORD)
    
    print("Password entered successfully")
    
    human_delay(0.5, 1.0)  # Brief pause before submitting

    continue_button2 = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
    )
    continue_button2.click()
    
    print("Clicked continue button")


def send_query(driver, wait, query):
    """Send a query to ChatGPT."""
    # Wait for the ChatGPT prompt textarea to appear
    prompt_textarea = wait.until(
        EC.presence_of_element_located((By.ID, "prompt-textarea"))
    )
    
    human_delay(1, 2)  # Pause as if reading the interface
    
    # Type your message with human-like typing speed
    human_type(prompt_textarea, query, 0.03, 0.12)
    
    print("Message typed in prompt")
    
    human_delay(0.5, 1.0)  # Pause before sending
    
    # Submit the message by pressing Enter
    prompt_textarea.send_keys(Keys.RETURN)
    
    print("Message sent!")


def wait_for_response(driver, wait):
    """Wait for ChatGPT to finish generating."""
    # Wait for ChatGPT to finish generating
    print("Waiting for ChatGPT to finish generating...")
    try:
        # Wait for the stop button to appear 
        stop_button = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'button[data-testid="stop-button"]'))
        )
        print("ChatGPT is generating...")
        
        # Wait for the stop button to disappear (timeout from env variable)
        WebDriverWait(driver, MAX_GENERATION_TIMEOUT).until(
            EC.invisibility_of_element(stop_button)
        )
        print("ChatGPT finished generating!")
    except:
        print("Stop button not found, waiting 5 seconds...")
        human_delay(4, 6)  # Random delay instead of fixed 5 seconds


def extract_json_response(driver):
    """Extract JSON response from code block."""
    # Try to extract JSON response from code block
    try:
        # Look for JSON code block (ChatGPT formats JSON responses in code blocks)
        json_code_block = driver.find_element(By.CSS_SELECTOR, 'code.language-json')
        json_text = json_code_block.text
        
        print("\n" + "=" * 80)
        print("FOUND JSON RESPONSE!")
        print("=" * 80)
        print(f"\n{json_text}\n")
        print("=" * 80)
        
        # Parse the JSON
        import json
        try:
            data = json.loads(json_text)
            print("\nParsed JSON successfully:")
            print(json.dumps(data, indent=2))
            
            # Extract products if available
            if 'products' in data:
                print(f"\n\nFound {len(data['products'])} products:")
                for i, product in enumerate(data['products'], 1):
                    print(f"\nProduct {i}:")
                    print(f"  Brand: {product.get('brand', 'N/A')}")
                    print(f"  Name: {product.get('product_name', 'N/A')}")
                    print(f"  URL: {product.get('url', 'N/A')}")
        except json.JSONDecodeError as je:
            print(f"Failed to parse JSON: {je}")
            
    except Exception as json_error:
        print(f"\nJSON code block not found: {json_error}")


def extract_products_widget(driver, wait):
    """Extract products from the products widget."""
    products_data = []
    
    # Look for the products widget specifically
    try:
        products_widget = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="products-widget"]'))
        )
        print("\n" + "=" * 80)
        print("FOUND PRODUCTS WIDGET!")
        print("=" * 80)
        
        # Find all product cards (each product is in a div with class containing "shrink-0")
        product_cards = products_widget.find_elements(By.CSS_SELECTOR, '.shrink-0.snap-start')
        
        print(f"\nFound {len(product_cards)} product cards")
        
        if product_cards:
            print("Processing product cards...\n")
        else:
            print("No product cards found with selector '.shrink-0.snap-start'")
            print("Available elements in widget:")
            all_divs = products_widget.find_elements(By.TAG_NAME, 'div')
            print(f"Total divs in widget: {len(all_divs)}")
            for i, div in enumerate(all_divs[:10]):  # Show first 10
                classes = div.get_attribute('class')
                if classes:
                    print(f"  Div {i+1}: {classes}")
            print()
        
        for i, card in enumerate(product_cards, 1):
            print(f"\n--- Processing card {i} ---")
            try:
                # Get product name (line-clamp-2 font-medium class)
                name_elem = card.find_element(By.CSS_SELECTOR, '.line-clamp-2.font-medium')
                product_name = name_elem.text
                print(f"Found product name: '{product_name}'")

                # Scroll into view and click the card
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", card)
                human_delay(0.3, 0.5)
                driver.execute_script("arguments[0].click();", card)
                human_delay(1.5, 2.5)  # Wait longer for popup to fully load
                
                print("Opened card popup, waiting for content to load...")
                
                store_elements = []
                
                # If that didn't work, try without escaping the dot
                try:
                    wait = WebDriverWait(driver, 5)
                    store_elements = driver.find_elements(By.CSS_SELECTOR, '.relative.inline-block.shrink-0')
                    print(f"Found {len(store_elements)} store elements")
                    
                    if store_elements:
                        print(f"Found {len(store_elements)} store containers.")
    
                        for idx, store_element in enumerate(store_elements, 1):
                            try:
                                # OPTION 1: Target the next element by its class name (Most Robust)
                                # This looks for the next sibling DIV that has the class 'truncate'
                                BRAND_XPATH_RELATIVE = "./following-sibling::div[@class='truncate'][1]"
                                
                                # OR, if the content changes, you can try the original logic again:
                                # brand_elem = store_element.find_element(By.XPATH, './following-sibling::div[1]')
                                
                                # Get the brand name
                                brand_elem = wait.until(
                                    lambda driver: store_element.find_element(By.XPATH, BRAND_XPATH_RELATIVE)
                                )
                                brand_name = brand_elem.text.strip()
                                print(f"--- Element {idx} ---")
                                print(f"Brand Name: {brand_name}")
                                
                            except Exception as e:
                                print(f"--- Element {idx} ---")
                                print(f"Could not find the brand name element. Error: {e}")

                    else:
                        print("No store elements found.")
                    
                except Exception as e:
                    print(f"I FOUND NOTHING: {e}")
                
                sellers = []
                
                print(f"Found {len(store_elements)} potential store elements")
                
                for elem in store_elements:
                    store_name = elem.text.strip()
                    if store_name and len(store_name) > 0 and store_name not in sellers:
                        sellers.append(store_name)
                        print(f"  Extracted store: '{store_name}'")
                
                # Alternative approach: If store names are in child elements, try this:
                # for elem in store_elements:
                #     children = elem.find_elements(By.XPATH, './*')
                #     if children:
                #         # Try first child, or adjust index based on debug output
                #         store_name = children[0].text.strip()
                #         if store_name and store_name not in sellers:
                #             sellers.append(store_name)
                
                print(f"  Total unique sellers: {len(sellers)} - {sellers}")
                
                # Get price and seller info (they're in the same container) - fallback
                
                print(f"Product {i}:")
                print(f"  Name: {product_name}")
                print(f"  Sellers: {sellers}")
                print()
                
                products_data.append({
                    'name': product_name,
                    'stores': sellers
                })
                
            except Exception as e:
                print(f"  Error parsing product {i}: {e}\n")
            
    except Exception as e:
        print(f"\nProducts widget not found: {e}")
        
        # Print all h3 headers as fallback
        try:
            print("\n" + "=" * 80)
            print("SEARCHING FOR H3 HEADERS INSTEAD")
            print("=" * 80)
            
            h3_headers = driver.find_elements(By.TAG_NAME, 'h3')
            print(f"\nFound {len(h3_headers)} h3 headers:\n")
            
            for i, h3 in enumerate(h3_headers, 1):
                text = h3.text.strip()
                if text:  # Only print non-empty headers
                    print(f"H3 {i}: {text}")
            
            print("\n" + "=" * 80)
        except Exception as h3_error:
            print(f"\nError searching for h3 headers: {h3_error}")
    
    return products_data


def extract_all_links(driver, wait):
    """Extract and print product names from entity links in order."""
    print("\n" + "=" * 80)
    print("EXTRACTING PRODUCT LINKS")
    print("=" * 80)
    
    products_data = []
    response_text = ""
    
    try:
        # Find the latest assistant message (the ChatGPT response)
        # ChatGPT messages are in divs with data-message-author-role="assistant"
        messages = driver.find_elements(By.CSS_SELECTOR, 'div[data-message-author-role="assistant"]')
        
        if messages:
            # Get the last message (most recent response)
            latest_message = messages[-1]
            
            # Store the response text
            response_text = latest_message.text
            
            # Print the entire message text
            print("\n" + "-" * 80)
            print("FULL MESSAGE TEXT:")
            print("-" * 80)
            print(response_text)
            print("-" * 80 + "\n")
            
            # Find all entity links (product links with the specific class)
            # These are the links that appear in the markdown content, not the sources
            entity_links = latest_message.find_elements(
                By.CSS_SELECTOR, 
                'span.entity-underline.hover\\:entity-accent.inline.cursor-pointer.align-baseline'
            )
            
            if entity_links:
                print(f"\nFound {len(entity_links)} product names:\n")
                
                for i, link in enumerate(entity_links, 1):
                    try:
                        # Get the text content (product name)
                        text = link.text.strip()
                        
                        if text:
                            print(f"{i}. {text}")
                            
                            product_stores = []
                            
                            # Scroll element into view
                            driver.execute_script("arguments[0].scrollIntoView(true);", link)
                            human_delay(0.3, 0.5)
                            
                            # Click the link to open the popup with store links
                            try:
                                link.click()
                                human_delay(0.5, 1.0)  # Wait for popup to appear
                                
                                # Look for store links in the popup
                                try:
                                    # Find the popup with the specific class
                                    popup = wait.until(
                                        EC.presence_of_element_located((By.CSS_SELECTOR, 'div.border-token-border-light.-mx-3.flex.flex-col.px-6.pt-4'))
                                    )
                                    
                                    # Find all store option divs within the popup
                                    store_options = popup.find_elements(
                                        By.CSS_SELECTOR, 
                                        'div.flex.cursor-pointer.flex-col.rounded-xl.p-3.hover\\:bg-token-bg-tertiary'
                                    )
                                    
                                    if store_options:
                                        print(f"   Found {len(store_options)} store options:")
                                        
                                        for j, store_option in enumerate(store_options, 1):
                                            try:
                                                # Get store name before clicking
                                                store_name = store_option.text.strip().split('\n')[0]  # Get first line as store name
                                                
                                                # Scroll the element into view and click using JavaScript
                                                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", store_option)
                                                human_delay(0.3, 0.5)
                                                
                                                # Use JavaScript click to avoid interception
                                                driver.execute_script("arguments[0].click();", store_option)
                                                human_delay(1, 2)  # Wait for new page to load
                                                
                                                # Check if a new tab opened
                                                if len(driver.window_handles) > 1:
                                                    # Switch to the new tab
                                                    driver.switch_to.window(driver.window_handles[-1])
                                                    
                                                    # Get the URL
                                                    store_url = driver.current_url
                                                    print(f"   {store_name}: {store_url}")
                                                    
                                                    # Store the data
                                                    product_stores.append({
                                                        'store': store_name,
                                                        'url': store_url
                                                    })
                                                    
                                                    # Close the new tab
                                                    driver.close()
                                                    
                                                    # Switch back to the original tab
                                                    driver.switch_to.window(driver.window_handles[0])
                                                    human_delay(0.3, 0.5)
                                                else:
                                                    # URL might have changed in same tab
                                                    store_url = driver.current_url
                                                    print(f"   {store_name}: {store_url}")
                                                    
                                                    # Store the data
                                                    product_stores.append({
                                                        'store': store_name,
                                                        'url': store_url
                                                    })
                                                    
                                                    # Go back to the previous page
                                                    driver.back()
                                                    human_delay(0.5, 1.0)
                                                
                                                # Re-find the popup and remaining store options after navigation
                                                try:
                                                    popup = driver.find_element(By.CSS_SELECTOR, 'div.border-token-border-light.-mx-3.flex.flex-col.px-6.pt-4')
                                                    store_options = popup.find_elements(
                                                        By.CSS_SELECTOR, 
                                                        'div.flex.cursor-pointer.flex-col.rounded-xl.p-3.hover\\:bg-token-bg-tertiary'
                                                    )
                                                except:
                                                    # Popup might have closed, need to re-open
                                                    link.click()
                                                    human_delay(0.5, 1.0)
                                                    popup = wait.until(
                                                        EC.presence_of_element_located((By.CSS_SELECTOR, 'div.border-token-border-light.-mx-3.flex.flex-col.px-6.pt-4'))
                                                    )
                                                    store_options = popup.find_elements(
                                                        By.CSS_SELECTOR, 
                                                        'div.flex.cursor-pointer.flex-col.rounded-xl.p-3.hover\\:bg-token-bg-tertiary'
                                                    )
                                                    
                                            except Exception as store_error:
                                                print(f"   Error extracting store {j}: {store_error}")
                                        
                                        # Close the popup by pressing ESC
                                        try:
                                            ActionChains(driver).send_keys(Keys.ESCAPE).perform()
                                            human_delay(0.3, 0.5)
                                        except:
                                            pass
                                    else:
                                        print(f"   No store options found in popup")
                                        
                                except Exception as popup_error:
                                    print(f"   Error finding popup: {popup_error}")
                                    
                            except Exception as click_error:
                                print(f"   Click error: {click_error}")
                            
                            # Add product to data
                            products_data.append({
                                'name': text,
                                'stores': product_stores
                            })
                            
                            print()
                    except Exception as e:
                        print(f"   Error extracting product name {i}: {e}")
            else:
                print("\nNo product links found in the response.")
        else:
            print("\nNo assistant messages found.")
            
    except Exception as e:
        print(f"\nError extracting links: {e}")
    
    print("=" * 80)
    
    return response_text, products_data


def calculate_hardcoded_metrics(products_data, sources_data):
    """Calculate hardcoded metrics from scraped data."""
    metrics = {
        'total_products': len(products_data),
        'total_sources': len(sources_data),
        'total_stores': 0,
        'brand_mentions': {},
        'store_mentions': {},
        'share_of_voice': {},
        'products_by_brand': {}
    }
    
    # Count stores and collect brand/store data
    for product in products_data:
        stores = product.get('stores', [])
        metrics['total_stores'] += len(stores)
        
        for store in stores:
            store_name = store.get('store', '')
            if store_name:
                # Use store names as brands
                metrics['brand_mentions'][store_name] = metrics['brand_mentions'].get(store_name, 0) + 1
                metrics['store_mentions'][store_name] = metrics['store_mentions'].get(store_name, 0) + 1
                
                # Group products by brand (store)
                if store_name not in metrics['products_by_brand']:
                    metrics['products_by_brand'][store_name] = []
                if product.get('name', '') not in metrics['products_by_brand'][store_name]:
                    metrics['products_by_brand'][store_name].append(product.get('name', ''))
    
    # Calculate share of voice (percentage of total mentions)
    total_brand_mentions = sum(metrics['brand_mentions'].values())
    if total_brand_mentions > 0:
        for brand, count in metrics['brand_mentions'].items():
            metrics['share_of_voice'][brand] = round((count / total_brand_mentions) * 100, 1)
    
    return metrics

def extract_sources(driver, wait):
    print("\n" + "=" * 80)
    print("EXTRACTING SOURCES")
    print("=" * 80)
    
    sources_data = []
    
    try:
        # Scroll to bottom of page to ensure all messages are loaded
        print("\nScrolling to bottom of page...")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        human_delay(1, 2)
        
        # Wait a bit for page to fully load
        human_delay(1, 2)
        
        # Try to find the Sources button
        print("\nLooking for Sources button...")
        sources_button = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[aria-label="Sources"]'))
        )
        
        print("Found Sources button!")
        
        # Scroll into view and click
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", sources_button)
        human_delay(0.3, 0.5)
        driver.execute_script("arguments[0].click();", sources_button)
        human_delay(1.5, 2.5)  # Wait longer for popup to fully load
        
        print("\nOpened sources popup, waiting for content to load...")
        
        # Scroll within the popup to trigger lazy loading
        try:
            popup_container = driver.find_element(By.CSS_SELECTOR, 'div[role="dialog"]')
            driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", popup_container)
            human_delay(1, 2)
            driver.execute_script("arguments[0].scrollTop = 0", popup_container)
            human_delay(1, 2)
            print("Scrolled popup to load all content")
        except:
            print("Could not scroll popup, continuing anyway...")
            human_delay(2, 3)  # Extra wait if we can't scroll
        
        print("\nExtracting links...")
        
        # Now find all the links in the opened popup
        # Look for the "Links" section that appears
        try:
            # Find all link containers with the specific class
            # Look for containers with links that have target="_blank" and rel="noopener"
            link_containers = driver.find_elements(
                By.CSS_SELECTOR, 
                'a[target="_blank"][rel="noopener"]'
            )
            
            if link_containers:
                print(f"\nFound {len(link_containers)} sources:\n")
                
                for idx, link in enumerate(link_containers, 1):
                    try:
                        # Get the URL from the <a> tag
                        href = link.get_attribute('href')
                        
                        if href and href.startswith('http'):
                            # Get all direct children of the <a> tag
                            direct_children = link.find_elements(By.XPATH, './*')
                            
                            # Extract data from children by index (always 3 children)
                            site_name = ''
                            title = ''
                            
                            if len(direct_children) >= 2:
                                # Child 0: Site name (always present)
                                site_name = direct_children[0].text.strip()
                                
                                # Child 1: Title (may be empty)
                                title = direct_children[1].text.strip()
                            
                            # Extract domain from URL
                            try:
                                from urllib.parse import urlparse
                                domain = urlparse(href).netloc
                            except:
                                domain = ''
                            
                            print(f"--- End Link {idx} ---\n")
                            
                            # Print formatted output
                            if title:
                                print(f"{idx}. {title}")
                            else:
                                print(f"{idx}. (No title)")
                            
                            print(f"   Site: {site_name if site_name else domain}")
                            print(f"   {href}")
                            print()
                            
                            # Store the data
                            sources_data.append({
                                'title': title if title else None,
                                'url': href,
                                'domain': domain,
                                'site_name': site_name if site_name else domain
                            })
                    except Exception as link_error:
                        print(f"   Error extracting link {idx}: {link_error}")
            else:
                print("\nNo source links found in popup")
            
            # Close the sources popup
            try:
                ActionChains(driver).send_keys(Keys.ESCAPE).perform()
                human_delay(0.3, 0.5)
            except:
                pass
                
        except Exception as links_error:
            print(f"\nError extracting links from popup: {links_error}")
            
    except Exception as e:
        print(f"\nSources button not found or error: {e}")
    
    print("=" * 80)
    
    return sources_data


def main():
    """Main function to run the scraper."""
    # Set up Chrome options to persist session
    chrome_options = webdriver.ChromeOptions()
    
    # Use a persistent user data directory to save cookies/session
    chrome_options.add_argument("--user-data-dir=/Users/jackokeefe/Documents/gpt-scraper/chrome_profile")
    
    # Optional: disable automation flags to avoid detection
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=chrome_options)

    try:
        driver.get(URL)
        print(f"Page title: {driver.title}")
        wait = WebDriverWait(driver, 10)
        
        # Step 1: Try to check if already logged in, if not then login
        try:
            # Check if login button exists - if it does, we need to log in
            login_button = driver.find_element(By.CSS_SELECTOR, '[data-testid="login-button"]')
            print("Not logged in, proceeding with login...")
            login_to_chatgpt(driver, wait)
        except:
            # No login button found, check for mobile login button
            try:
                mobile_login_button = driver.find_element(By.CSS_SELECTOR, '[data-testid="mobile-login-button"]')
                print("Not logged in, proceeding with login...")
                login_to_chatgpt(driver, wait)
            except:
                # Neither login button found - we're already logged in
                print("Already logged in! Skipping login step.")
        
        # Step 2: Send query
        send_query(driver, wait, SEARCH_QUERY)
        
        # Step 3: Wait for response
        wait_for_response(driver, wait)
        
        # Step 4: Extract JSON response
        # extract_json_response(driver)
        
        # Step 5: Extract products widget (fallback)
        widget_products = extract_products_widget(driver, wait)
        
        # Step 6: Extract all links and get data
        response_text, link_products = extract_all_links(driver, wait)
        
        # Combine products from both sources
        products_data = widget_products + link_products
        
        # print(f"\n📊 Combined Products Summary:")
        # print(f"  - Widget products: {len(widget_products)}")
        # print(f"  - Link products: {len(link_products)}")
        # print(f"  - Total products: {len(products_data)}")
        
        # Step 7: Extract sources and get data
        sources_data = extract_sources(driver, wait)
        
        # Step 8: Calculate hardcoded metrics
        # metrics = calculate_hardcoded_metrics(products_data, sources_data)
        
        driver.quit()
        
        # Step 9: Generate GEO Analysis Prompt with raw output
        # geo_prompt = generate_geo_analysis(response_text, products_data, sources_data, SEARCH_QUERY, metrics, raw_scraper_output)
        
        # Step 10: Send to OpenAI GPT-4 for analysis
        # send_to_gpt4_for_analysis(geo_prompt)
        
        human_delay(2, 4)  
    except Exception as main_error:
        print(f"\n❌ An error occurred: {main_error}")
if __name__ == "__main__":
    main()