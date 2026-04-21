import sys, os
sys.path.append(os.path.dirname(os.path.dirname("D:/Dropbox/Workspace/Workspace_Python/workspace/utils/")))

from bs4 import BeautifulSoup as bs
from journal.dhq import bibliography as bp

import pandas as pd

pd.read_excel()

html = open('C:\\Users\\user\\000524.xml', 'r', encoding='UTF8')

soup = bs(html.read(), 'xml')

bibs = bp.test_get_bibs(soup)
print(bibs)

