"""
Script for parsing basic information
"""
from load_django import *
from parser_app.models import Tool
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import re
import time
from pprint import pprint

# Utility function to normalize text:
# - replaces non-breaking spaces
# - collapses multiple spaces into one
# - strips leading/trailing whitespace
def _norm_text(s: str) -> str:
    return re.sub(r'\s+', ' ', s.replace('\xa0', ' ')).strip()

def _norm_key(s: str) -> str:
    return _norm_text(s).casefold()


def get_spec_value(specs: dict, labels: list[str]) -> str | None:
    specs_norm = {_norm_key(k): v for k, v in specs.items()}
    for label in labels:
        value = specs_norm.get(_norm_key(label))
        if value:
            return value
    return None



# Function to extract product specifications from the HTML
# It looks for blocks with class 'br-pr-chr-item' and parses key/value pairs
def extract_specs(root):
    out = {}
    for item in root.select('div.br-pr-chr-item'):
        rows = item.find('h3')
        rows = rows.find_next_sibling() if rows else item

        for row in rows.select('div'):
            parts = row.find_all(['span', 'div'], recursive=False)
            if len(parts) < 2:
                continue

            # First element is the spec name (key), second is the value container
            key = parts[0].get_text(strip=True)
            container = parts[1]

            # Try to extract nested tags (a/span/div), otherwise take full text
            items = [t.get_text(strip=True) for t in container.find_all(['a', 'span', 'div']) if t.get_text(strip=True)]
            raw = ', '.join(items) if items else container.get_text(strip=True)
            value = _norm_text(raw)

            if key and value:
                out[key] = value

    return out


# Custom headers (not used directly here, but useful if requests library is applied)
headers = {
    'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Referer': 'https://www.google.com/',
    'Connection': 'keep-alive',
    'Cache-Control': 'no-cache',
    'Pragma': 'no-cache',
    'Upgrade-Insecure-Requests': '1',
    'DNT': '1',  # Do Not Track
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-User': '?1',
    'TE': 'Trailers',  # Transfer Encoding
}

# Initialize Selenium Chrome driver
driver = webdriver.Chrome()

# Navigate to product page
driver.get('https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_15_128GB_Black-p1044347.html')

# Wait until specification blocks are present, then give a short pause
wait = WebDriverWait(driver, 10)
wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "br-pr-chr-item")))
time.sleep(1)

# Get full HTML content from the page
html = driver.page_source
soup = BeautifulSoup(html, 'html.parser')

product = {}

# Product name
try:
    product['name'] = soup.find("h1", attrs={"class": "desktop-only-title"}).get_text(strip=True)
except AttributeError:
    product['name'] = None

# Sale price
try:
    product['sale_price'] = soup.find("span", attrs={"class": "red-price"}).get_text(strip=True)
except AttributeError:
    product['sale_price'] = None

# Regular price with fallback selector
try:
    product['price'] = soup.find("div", attrs={"class": "br-pr-op"}).get_text(strip=True)[:-1]
except AttributeError:
    try:
        product['price'] = soup.find("div", attrs={"class": "br-pr-np"}).get_text(strip=True)[:-1]
    except AttributeError:
        product['price'] = None

# Product images
img_urls = [img.get('src') for img in soup.find_all('img', attrs={"class": "br-main-img"})]
product['img_url'] = img_urls if img_urls else None

# Try to extract reviews count from reviews link
try:
    a = soup.find("a", attrs={"class": "scroll-to-element brackets-reviews"})
    match = re.search(r"\((\d+)\)", a.get_text(strip=True))
    product['reviews_count'] = int(match.group(1)) if match else None
except AttributeError:
    product['reviews_count'] = None

# Extract specifications dictionary
product['specs'] = extract_specs(soup)

# Map specific specs to product fields
product['manufacturer'] = get_spec_value(product['specs'], ['Виробник'])
product['color'] = get_spec_value(product['specs'], ['Колір'])
product['memory'] = get_spec_value(product['specs'], ["Вбудована пам'ять"])
product['sku'] = get_spec_value(product['specs'], ['Штрихкод'])
product['diagonal'] = get_spec_value(product['specs'], ['Діагональ екрану'])
product['resolution'] = get_spec_value(product['specs'], ['Роздільна здатність екрану'])


# Debug print: show all extracted product fields
pprint(product)

# Create or get record with full payload
Tool.objects.get_or_create(**product)

# Close the browser
driver.quit()
