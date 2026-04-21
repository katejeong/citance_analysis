from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time
import os

def generate_urls():
    base_url = "https://academic.oup.com/dsh/issue"
    urls = []
    for volume in range(1, 41):  # Volume 1 to 40
        for issue in range(1, 5):  # Assuming maximum 4 issues per volume
            url = f"{base_url}/{volume}/{issue}"
            urls.append(url)
    return urls

def download_html(url, filename, download_dir):

    options = webdriver.ChromeOptions()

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
              time.sleep(5) 

          except Exception as e:
              print(f"보안 확인 버튼을 찾을 수 없습니다. {e}")

          with open(filename, "w", encoding="utf-8") as f:
              f.write(driver.page_source)

      except Exception as e:
          print(f" {e}")

    except Exception as e:
      print(f"{e}")

    finally:
      if 'driver' in locals():
          driver.quit()

### Example usage

issues = generate_urls()
selector = '#resourceTypeList-OUP_Issue > div > section > div > div > div > h5 > a'

for issue in issues:
    article_urls = get_article_urls(issue, selector)
    for article_url in article_urls:
        download_html(article_url, f"{article_url.split('/')[-1]}.html", download_dir="C:\\Users\\user\\DSH")
        print(article_url)
    
print("HTML 파일 다운로드 완료")
