# -*- coding: utf-8 -*-
import os
import time
import requests

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

def generate_urls():
    base_url = "https://link.springer.com/journal/10579/volumes-and-issues"
    urls = []
    for volume in range(40, 60):  # Volume 1 to 40
        for issue in range(1, 5):  # Assuming maximum 4 issues per volume
            url = f"{base_url}/{volume}-{issue}"
            urls.append(url)
    return urls

def get_article_urls(url, selector):
    options = webdriver.ChromeOptions()
    prefs = {
        "download.prompt_for_download": False, 
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)

    driver = webdriver.Chrome(options=options)
    driver.get(url)

    try:
        WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        try:
            security_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '계속')]"))
            )
            security_button.click()
            time.sleep(5)
        except Exception as e:
            print(f"{e}")

        elements = driver.find_elements(By.CSS_SELECTOR, selector) 
        href_list = []
        for element in elements:
            href_list.append(element.get_attribute('href'))
        return href_list

    except Exception as e:
        print(f" {e}")
        return []
    
    finally: 
        if 'driver' in locals(): driver.quit()

def download_html(url, filename, download_dir):
    options = webdriver.ChromeOptions()

    download_dir = os.getcwd()  # current working directory

    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False, 
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)

    try:
        driver = webdriver.Chrome(options=options)
        driver.get(url)

        try:
            WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.TAG_NAME, "body")))

            try:
                security_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '계속')]")) 
                )
                security_button.click()
                time.sleep(5)  # 페이지 로드 대기
            except Exception as e:
                print(f" {e}")

            with open(filename, "w", encoding="utf-8") as f:
                f.write(driver.page_source)

        except Exception as e:
            print(f" {e}")

    except Exception as e:
        print(f"{e}")

    finally:
        if 'driver' in locals():
            driver.quit()


#issues = generate_urls()
issues = ['https://link.springer.com/journal/10579/volumes-and-issues/40-1', 'https://link.springer.com/journal/10579/volumes-and-issues/40-2', 'https://link.springer.com/journal/10579/volumes-and-issues/40-3',  'https://link.springer.com/journal/10579/volumes-and-issues/41-1', 'https://link.springer.com/journal/10579/volumes-and-issues/41-2', 'https://link.springer.com/journal/10579/volumes-and-issues/41-3',  'https://link.springer.com/journal/10579/volumes-and-issues/42-1', 'https://link.springer.com/journal/10579/volumes-and-issues/42-2', 'https://link.springer.com/journal/10579/volumes-and-issues/42-3', 'https://link.springer.com/journal/10579/volumes-and-issues/42-4', 'https://link.springer.com/journal/10579/volumes-and-issues/43-1', 'https://link.springer.com/journal/10579/volumes-and-issues/43-2', 'https://link.springer.com/journal/10579/volumes-and-issues/43-3', 'https://link.springer.com/journal/10579/volumes-and-issues/43-4', 'https://link.springer.com/journal/10579/volumes-and-issues/44-1',  'https://link.springer.com/journal/10579/volumes-and-issues/44-3', 'https://link.springer.com/journal/10579/volumes-and-issues/44-4', 'https://link.springer.com/journal/10579/volumes-and-issues/45-1', 'https://link.springer.com/journal/10579/volumes-and-issues/45-2', 'https://link.springer.com/journal/10579/volumes-and-issues/45-3', 'https://link.springer.com/journal/10579/volumes-and-issues/45-4', 'https://link.springer.com/journal/10579/volumes-and-issues/46-1', 'https://link.springer.com/journal/10579/volumes-and-issues/46-2', 'https://link.springer.com/journal/10579/volumes-and-issues/46-3', 'https://link.springer.com/journal/10579/volumes-and-issues/46-4', 'https://link.springer.com/journal/10579/volumes-and-issues/47-1', 'https://link.springer.com/journal/10579/volumes-and-issues/47-2', 'https://link.springer.com/journal/10579/volumes-and-issues/47-3', 'https://link.springer.com/journal/10579/volumes-and-issues/47-4', 'https://link.springer.com/journal/10579/volumes-and-issues/48-1', 'https://link.springer.com/journal/10579/volumes-and-issues/48-2', 'https://link.springer.com/journal/10579/volumes-and-issues/48-3', 'https://link.springer.com/journal/10579/volumes-and-issues/48-4', 'https://link.springer.com/journal/10579/volumes-and-issues/49-1', 'https://link.springer.com/journal/10579/volumes-and-issues/49-2', 'https://link.springer.com/journal/10579/volumes-and-issues/49-3', 'https://link.springer.com/journal/10579/volumes-and-issues/49-4', 'https://link.springer.com/journal/10579/volumes-and-issues/50-1', 'https://link.springer.com/journal/10579/volumes-and-issues/50-2', 'https://link.springer.com/journal/10579/volumes-and-issues/50-3', 'https://link.springer.com/journal/10579/volumes-and-issues/50-4', 'https://link.springer.com/journal/10579/volumes-and-issues/51-1', 'https://link.springer.com/journal/10579/volumes-and-issues/51-2', 'https://link.springer.com/journal/10579/volumes-and-issues/51-3', 'https://link.springer.com/journal/10579/volumes-and-issues/51-4', 'https://link.springer.com/journal/10579/volumes-and-issues/52-1', 'https://link.springer.com/journal/10579/volumes-and-issues/52-2', 'https://link.springer.com/journal/10579/volumes-and-issues/52-3', 'https://link.springer.com/journal/10579/volumes-and-issues/52-4', 'https://link.springer.com/journal/10579/volumes-and-issues/53-1', 'https://link.springer.com/journal/10579/volumes-and-issues/53-2', 'https://link.springer.com/journal/10579/volumes-and-issues/53-3', 'https://link.springer.com/journal/10579/volumes-and-issues/53-4', 'https://link.springer.com/journal/10579/volumes-and-issues/54-1', 'https://link.springer.com/journal/10579/volumes-and-issues/54-2', 'https://link.springer.com/journal/10579/volumes-and-issues/54-3', 'https://link.springer.com/journal/10579/volumes-and-issues/54-4', 'https://link.springer.com/journal/10579/volumes-and-issues/55-1', 'https://link.springer.com/journal/10579/volumes-and-issues/55-2', 'https://link.springer.com/journal/10579/volumes-and-issues/55-3', 'https://link.springer.com/journal/10579/volumes-and-issues/55-4', 'https://link.springer.com/journal/10579/volumes-and-issues/56-1', 'https://link.springer.com/journal/10579/volumes-and-issues/56-2', 'https://link.springer.com/journal/10579/volumes-and-issues/56-3', 'https://link.springer.com/journal/10579/volumes-and-issues/56-4', 'https://link.springer.com/journal/10579/volumes-and-issues/57-1', 'https://link.springer.com/journal/10579/volumes-and-issues/57-2', 'https://link.springer.com/journal/10579/volumes-and-issues/57-3', 'https://link.springer.com/journal/10579/volumes-and-issues/57-4', 'https://link.springer.com/journal/10579/volumes-and-issues/58-1', 'https://link.springer.com/journal/10579/volumes-and-issues/58-2', 'https://link.springer.com/journal/10579/volumes-and-issues/58-3', 'https://link.springer.com/journal/10579/volumes-and-issues/58-4', 'https://link.springer.com/journal/10579/volumes-and-issues/59-1']

download_dir = "C:\\Users\\user\\LRE"
selector = '#main > div > div > div > section > ol > li > article > div.app-card-open__main > h3 > a'

for issue in issues:
    article_urls = get_article_urls(issue, selector)
    for article_url in article_urls:
        download_html(article_url, f"{article_url.split('/')[-1]}.html", download_dir)
        print(article_url)
    
print("Done")


## Download HTML files from SpringerLink
if not os.path.exists("html_files"):
    os.makedirs("html_files")

url = "https://link.springer.com/journal/11192/volumes-and-issues"
response = requests.get(url)
response.raise_for_status()

soup = BeautifulSoup(response.content, "html.parser")
issue_links = []

for link in soup.select("#main > div > div > ul > li > ul > li > a"):
    href = link.get("href")
    if href:
      issue_links.append("https://link.springer.com" + href)

# Iterate through the extracted issue links
for issue_url in issue_links:
    try:
        issue_response = requests.get(issue_url)
        issue_response.raise_for_status()
        issue_soup = BeautifulSoup(issue_response.content, "html.parser")

        # Find all article links using the provided CSS selector
        for article_link in issue_soup.select("#main > div > div > div > section > ol > li > article > div.app-card-open__main > h3 > a"):
            article_href = article_link.get("href")
            if article_href:
                # Construct the full article URL if needed
                full_article_url = "https://link.springer.com" + article_href if not article_href.startswith("http") else article_href

                # Extract filename from the URL
                filename = os.path.basename(full_article_url)
                # Replace invalid characters in the filename (optional)
                filename = "".join(c for c in filename if c.isalnum() or c in ('_', '-', '.'))
                local_filename = os.path.join("html_files", filename + ".html")


                # Download the article HTML content
                try:
                  article_response = requests.get(full_article_url)
                  article_response.raise_for_status()

                  with open(local_filename, 'wb') as f:
                      f.write(article_response.content)
                      print(f"Downloaded: {full_article_url}")

                except requests.exceptions.RequestException as e:
                  print(f"Error downloading {full_article_url}: {e}")

    except requests.exceptions.RequestException as e:
        print(f"Error accessing issue URL {issue_url}: {e}")
