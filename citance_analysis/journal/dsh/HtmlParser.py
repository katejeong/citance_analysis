import os
import re

from bs4 import BeautifulSoup as bs

import stanza as st
import pandas as pd

import Sentence as sent
import Metadata as mt

nlp = st.Pipeline(lang='en', processors='tokenize')

def strip(text):
    if text == None : text = ''
    else : text = ' '.join(text.split())
    return text

def get_item(soup, tag):
    eles = soup.select_one(tag)
    if eles == None : eles = ''
    else : eles = eles.get_text(strip=True)
    eles = strip(eles)
    return eles

def get_items(soup, tag):
    eles = soup.find(tag)
    if eles == None : eles = ''
    else : eles = eles.get_text(strip=True)
    eles = strip(eles)
    return eles

def list_files(folder_path, extension):
  
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        return
  
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a directory.")
        return

    files = []
    
    for filename in os.listdir(folder_path):
        filepath = os.path.join(folder_path, filename)
        if os.path.isfile(filepath) and filename.endswith(extension):
            absolute_path = os.path.abspath(filepath)
            files.append(absolute_path)
        else:
            print(f"Skipping subdirectory: {filename}")

    return files

def generate_bib_data(dir_path):

    abs_paths = list_files(dir_path, '.html')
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

    abs_paths = list_files(dir_path, '.html')
    for path in abs_paths:
        print('path:', path)
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'lxml')
        df = pd.concat([df, mt.get_refs_div_info(soup, mt.get_refs(soup))], ignore_index=True)

    return df

def generate_citance_data(dir_path):
    
    abs_paths = list_files(dir_path, '.html')
    df = pd.DataFrame(columns=['aid','section_no','section','paragraph_no','sent_no','sentence','ref_id', 'url'])

    i = 0
    for path in abs_paths:
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'lxml')
        print(path)
        
        sections = soup.find_all('div', class_='paywall')
        if len(sections) == 0: continue
        print('sections:', len(sections))

        sec_no = 0
        para_no = 0
        section_title = ''
        for section in sections:
            
            if section.find('h2'): 
                section_title = section.find('h2').get_text(strip=True)
                sec_no += 1

            if section.find('p', class_='chapter-para'):
                paragraph = str(section.find('p', class_='chapter-para'))
                paragraph_text = strip(paragraph)
                paragraph_text = sent.remove_tags_except_a(paragraph_text)
                para_no += 1
                
                doc = nlp(paragraph_text)
                sentences = [sentence.text for sentence in doc.sentences]
                sentences = sent.postprocess_sentences(sentences)

                for s, sentence in enumerate(sentences):
                    targets = []
                    ptr_matches = re.find_all(r'reveal-id="([^"]+)"', sentence)
                    if len(ptr_matches) != 0: 

                        for match in ptr_matches:targets.append(match)
                        if len(targets) != 0: 
                            cleaned_text = re.sub(r'<[^>]+>', '', sentence)
                            
                            i += 1
                            df.loc[i,'aid'] = mt.get_aid_doi(soup)
                            df.loc[i,'section_no'] = sec_no
                            df.loc[i,'section'] = strip(section_title)
                            df.loc[i,'paragraph_no'] = para_no
                            df.loc[i,'sent_no'] = s+1
                            df.loc[i,'sentence'] = strip(cleaned_text)
                            df.loc[i,'ref_id'] = targets
                            df.loc[i,'url'] = path

    return df

dir_path = r'C:\Users\user'

df = generate_citance_data(dir_path)
df.to_excel(r'\data_dsh_sent.xlsx', index=False)
