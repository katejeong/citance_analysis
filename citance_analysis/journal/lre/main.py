from bs4 import BeautifulSoup as bs
from utils import parser as ps
from utils import file_utils as fu

import Sentence as sent
import pandas as pd
import Metadata as mt
import stanza as st

def generate_bib_data(dir_path):
    
    #abs_paths = fu.list_files(dir_path, '.html')
    df = pd.DataFrame(columns=['aid','title','authors','volume','issue','date','atype','keywords','auth_key','abs'])

    for i, path in enumerate(abs_paths):
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'lxml')
        
        print(path)
        
        df.loc[i,'aid'] = mt.get_aid_doi(soup)
        df.loc[i,'title'] = mt.get_title(soup)
        df.loc[i,'authors'] = mt.get_authors(soup)
        df.loc[i,'volume'] = mt.get_volume(soup)
        df.loc[i,'issue'] = mt.get_issue(soup)
        df.loc[i,'date'] = mt.get_date(soup)
        df.loc[i,'atype'] = mt.get_atype(soup)
        df.loc[i,'keywords'] = ''
        df.loc[i,'auth_key'] = mt.get_auth_keywords(soup)
        df.loc[i,'abs'] = mt.get_abs(soup)

    return df

def generate_reference_data(dir_path):
    df = pd.DataFrame(columns=['aid','rid','author','title','source','year','target'])

    #abs_paths = fu.list_files(dir_path, '.html')
    for path in abs_paths:
        print('path:', path)
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'lxml')
        df = pd.concat([df, mt.get_refs_div_info(soup, mt.get_refs(soup))], ignore_index=True)

    return df


abs_paths = [r'C:\Users\user\s10579-007-9016-x.html']

df = generate_reference_data(abs_paths)
df.to_csv(r'C:\Users\user\data_lre_ref.csv', index=False)

# # Process HTML files and create DataFrame
# extracted_data = process_html_files(html_files_dir)
# df = pd.DataFrame(extracted_data, columns=['type','journal_id', 'title', 'abstract', 'subjects', 'authors', 'date', 'volume', 'issue', 'doi'])

