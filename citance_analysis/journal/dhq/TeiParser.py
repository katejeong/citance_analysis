import re

from bs4 import BeautifulSoup as bs

from utils import file_utils as fu
from utils import parser as ps

import Bibliography as bib
import Reference as ref
import Sentence as sent
import stanza as st
import pandas as pd

nlp = st.Pipeline(lang='en', processors='tokenize')

def generate_bib_data(dir_path):
    
    # List all XML files in the directory
    abs_paths = fu.list_files(dir_path, '.xml')
    
    # Initialize an empty DataFrame with specified columns
    df = pd.DataFrame(columns=['aid','title','authors','volume','issue','date','atype','keywords','auth_key','abs'])
    
    # Iterate through each file and extract bibliographic data
    for i, path in enumerate(abs_paths):
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'xml')
        
        print(path)
        
        df.loc[i,'aid'] = bib.get_aid(soup)
        df.loc[i,'title'] = bib.get_title(soup)
        df.loc[i,'authors'] = bib.get_authors(soup)
        df.loc[i,'volume'] = bib.get_volume(soup)
        df.loc[i,'issue'] = bib.get_issue(soup)
        df.loc[i,'date'] = bib.get_date(soup)
        df.loc[i,'atype'] = bib.get_atype(soup)
        df.loc[i,'keywords'] = bib.get_dhq_keywords(soup)
        df.loc[i,'auth_key'] = bib.get_auth_keywords(soup)
        df.loc[i,'abs'] = bib.get_abs(soup)

    return df

def generate_citance_data(dir_path):
    
    # List all XML files in the directory
    abs_paths = fu.list_files(dir_path, '.xml')

    # List all XML files in the directory   
    df = pd.DataFrame(columns=['aid','section_no','section','paragraph_no','sent_no','sentence','ref_id'])

    # Iterate through each file and extract bibliographic data
    i = 0
    for path in abs_paths:
        xml = open(path, 'r', encoding='UTF8')
        soup = bs(xml.read(), 'xml')
        print(path)
        
        sections = soup.select('body > div')
        if len(sections) == 0 | len(sections) == 1 : sections = soup.select('body > div > div')  
        if len(sections) == 0 : sections = soup.select('body')  

        for sec, section in enumerate(sections):
            if section.find('head'): section_title = section.find('head').get_text(strip=True)
            else: section_title = ''

            paragraphs = section.select('p')
            for p, paragraph in enumerate(paragraphs):
                
                paragraph = str(paragraph)
                paragraph_text = ps.strip(paragraph)
                paragraph_text = sent.remove_tags_except_ptr(paragraph_text)
                
                doc = nlp(paragraph_text)
                sentences = [sentence.text for sentence in doc.sentences]
                sentences = sent.postprocess_sentences(sentences)

                for s, sentence in enumerate(sentences):
                    targets = []

                    ptr_matches = re.findall(r'<ptr[^>]*target="([^"]*)"[^>]*>', sentence)
                    if len(ptr_matches) != 0: 

                        for match in ptr_matches:targets.append(match)
                        if len(targets) != 0: 
                            cleaned_text = re.sub(r'<[^>]+>', '', sentence)
                            
                            i += 1
                            df.loc[i,'aid'] = bib.get_aid(soup)
                            df.loc[i,'section_no'] = sec+1
                            df.loc[i,'section'] = ps.strip(section_title)
                            df.loc[i,'paragraph_no'] = p+1
                            df.loc[i,'sent_no'] = s+1
                            df.loc[i,'sentence'] = ps.strip(cleaned_text)
                            df.loc[i,'ref_id'] = targets

    return df

def generate_reference_data(dir_path):
    df = pd.DataFrame(columns=['aid','rid','author','title','source','year','target'])

    abs_paths = fu.list_files(dir_path, '.xml')
    for path in abs_paths:
        xml = open(path, 'r', encoding='UTF8')
        soup = bs(xml.read(), 'xml')
        df = pd.concat([df, ref.get_bibs(soup)], ignore_index=True)
        
    return df

dir_path = r'D:\Dropbox\Researches\[DH-2] Methodological Integration, Evolution in DH Using Citance\DHQ'

# df = generate_bib_data(dir_path)
# df.to_excel(r'D:\Dropbox\Researches\[DH-2] Methodological Integration, Evolution in DH Using Citance\data_dhq_bib.xlsx', index=False)

# dfr = generate_reference_data(dir_path)
# dfr.to_excel(r'D:\Dropbox\Researches\[DH-2] Methodological Integration, Evolution in DH Using Citance\data_dhq_reference.xlsx', index=False)

dfc = generate_citance_data(dir_path)
dfc.to_excel(r'D:\Dropbox\Researches\[DH-2] Methodological Integration, Evolution in DH Using Citance\data_dhq_sentence.xlsx', index=False)

