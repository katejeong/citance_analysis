import re

from bs4 import BeautifulSoup as bs

from utils import file_utils as fu
from utils import parser as ps

import stanza as st
import pandas as pd

import Sentence as sent
import Metadata as mt

nlp = st.Pipeline(lang='en', processors='tokenize')

def generate_bib_data(dir_path):
    
    abs_paths = fu.list_files(dir_path, '.html')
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

    abs_paths = fu.list_files(dir_path, '.html')
    for path in abs_paths:
        print('path:', path)
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'lxml')
        df = pd.concat([df, mt.get_refs_div_info(soup, mt.get_refs(soup))], ignore_index=True)

    return df

def generate_citance_data(dir_path):
    
    abs_paths = fu.list_files(dir_path, '.html')
    df = pd.DataFrame(columns=['aid','section_no','section','paragraph_no','sent_no','sentence','ref_id'])

    i = 0
    for path in abs_paths:
        html = open(path, 'r', encoding='UTF8')
        soup = bs(html.read(), 'lxml')
        print(path)
        
        sections = soup.find('div', class_='main-content').find_all('section')
        if len(sections) == 0: continue

        for sec, section in enumerate(sections):
            section_title = section['data-title']

            paragraphs = section.select('p')
            for p, paragraph in enumerate(paragraphs):
                
                paragraph = str(paragraph)
                paragraph_text = ps.strip(paragraph)
                paragraph_text = sent.remove_tags_except_a(paragraph_text)
                paragraph_text = sent.remove_tag_intitle(paragraph_text)
                
                doc = nlp(paragraph_text)
                sentences = [sentence.text for sentence in doc.sentences]
                sentences = sent.postprocess_sentences(sentences)

                for s, sentence in enumerate(sentences):
                    targets = []

                    ref_matches = re.findall(r'data-track-action="reference anchor".*?href="(.*?)"', sentence)
                    ref_matches = [matches.split('#', 1)[1] for matches in ref_matches if '#' in matches] 
                    if len(ref_matches) != 0 : 

                        for match in ref_matches:targets.append(match)
                        if len(targets) != 0: 
                            cleaned_text = re.sub(r'<[^>]+>', '', sentence)

                            i += 1
                            df.loc[i,'aid'] = mt.get_aid_doi(soup)
                            df.loc[i,'section_no'] = sec+1
                            df.loc[i,'section'] = ps.strip(section_title)
                            df.loc[i,'paragraph_no'] = p+1
                            df.loc[i,'sent_no'] = s+1
                            df.loc[i,'sentence'] = ps.strip(cleaned_text)
                            df.loc[i,'ref_id'] = targets

    return df

dir_path = r'C:\Users\user'

df = generate_reference_data(dir_path)
df.to_excel(r'C:\Users\user\data_lre_ref.xlsx', index=False)

#df = DataFrame(columns=['aid','rid','author','title','source','year','target'])
#df = DataFrame(columns=['aid','section_no','section','paragraph_no','sent_no','sentence','ref_id'])

