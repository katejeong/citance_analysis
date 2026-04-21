from bs4 import BeautifulSoup as bs
from pandas import DataFrame 

import pandas as pd
import os,glob,re

from journal.dhq import body_parser as parser
from journal.dhq import bib_parser as bp

dir_path = r'D:/Dropbox/Researches/DHQ/data'

ids = os.listdir(dir_path)
ids = [re.sub('.xml','',id) for id in ids]

paths = glob.glob(dir_path+'/*.*')

df = DataFrame(columns=['aid','author','title','source','year','target','id'])

for i in range(len(paths)):
    html = open(paths[i], 'r', encoding='UTF8')
    soup = bs(html.read(), 'xml')

    print(ids[i])
 
    bibs = bp.get_bibs(soup)
    bibs['id'] = [parser.get_aid(soup)] * bibs.shape[0]

    print(bibs)
    df = pd.concat([df,bibs])

df.to_excel(r'C:/Users/user/data_citation.xlsx', index=False)

