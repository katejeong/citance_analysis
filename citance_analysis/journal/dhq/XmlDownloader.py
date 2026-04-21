import os

from bs4 import BeautifulSoup as bs
from utils import downloader as dl

import re
import requests

def download_file(link, folder):
    addr = link.split("/")
    addr = folder + addr[len(addr)-1]
    
    if not os.path.exists(addr): 
        dl.download(link, addr)
        print(f"Done in: {addr}")
    else:
        print(f"File already exists: {addr}")

def download_unlinked_file(link, folder):
    addr = link.split("/")
    addr = folder + addr[len(addr)-1]
    
    if not os.path.exists(addr): 
        dl.download(link, addr)
        print(f"Done in: {addr}")
    else:
        print(f"File already exists: {addr}")   

folder = "D:/Dropbox/Researches/[DH-2] Methodological Integration, Evolution in DH Using Citance/data/"

# URL of the page to scrape
url = "http://www.digitalhumanities.org/dhq/index/title.html#x"
page = requests.get(url)
soup = bs(page.text, "html.parser")

elements = soup.select('#titleIndex > div > a')

folder = "D:/Dropbox/Researches/[DH-2] Methodological Integration, Evolution in DHQ Using Citance/data/"

for index, element in enumerate(elements, 1):

    if 'href' in element.attrs:
        link = element['href']
        link = re.sub(r"\s",'',link)
        link = "http://www.digitalhumanities.org" + re.sub("\.html",".xml",link)
        download_file(link, folder)

    else:
        text = element.get_text(strip=True)  # extract text and remove spaces
        print(f"None link: {text}")


# URL of the page to scrape unlinked files
links = ['https://www.digitalhumanities.org/dhq/vol/18/2/000576/000576.html',
         'https://www.digitalhumanities.org/dhq/vol/18/2/000580/000580.html']

for link in links:
    download_unlinked_file(link, folder)
