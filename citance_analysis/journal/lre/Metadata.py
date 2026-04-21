import re

from bs4 import BeautifulSoup
from pandas import DataFrame

from utils import parser as ps

def get_meta_prop_content(soup, property_name):
    meta_tags = soup.findAll('meta', property=property_name)
    if meta_tags: return [tag.get('content') for tag in meta_tags]
    return None

def get_meta_name_content(soup, name_value):
    meta_tags = soup.findAll('meta', {'name': name_value})
    if meta_tags: return [tag.get('content') for tag in meta_tags]
    return None

def find_datalayer_script(soup):
    for script_tag in soup.find_all('script'):
        if script_tag.string and script_tag.string.strip().startswith('var dataLayer ='):
            return script_tag.get_text(strip=True)
    return None

def find_ld_json_script(soup):
    script_tag = soup.find('script', type='application/ld+json')
    if script_tag:
        return script_tag.string
    return None

def get_aid_doi(soup):
    aid = ps.strip(get_meta_name_content(soup, 'citation_doi')[0])
    aid = aid.split('/')[-1]
    if aid == None: aid = ''
    return aid

def get_title(soup):
    title = ps.strip(get_meta_prop_content(soup, 'og:title')[0])
    if title == None: title = ''
    return title

def get_authors(soup):
    author_names = get_meta_name_content(soup, 'citation_author')
    if author_names == None: return None
    else: author_names = [ps.strip(elem) for elem in author_names]

    author_affiliations = get_meta_name_content(soup, 'citation_author_institution')
    if author_affiliations == None: author_affiliations = [''] * len(author_names)
    else: author_affiliations = [ps.strip(elem) for elem in author_affiliations]

    if len(author_names) != len(author_affiliations):
        for i in range(len(author_names)):
            if i < len(author_affiliations): author_affiliations[i] = author_affiliations[i]
            else: author_affiliations.append('')

    authors = [f'{author_names[i]};{author_affiliations[i]}' for i in range(len(author_names))]
    return authors

def get_volume(soup):
    vol = ps.strip(get_meta_name_content(soup, 'citation_volume')[0])
    if vol == None : vol = ''
    return vol

def get_issue(soup):
    issue = ps.strip(get_meta_name_content(soup, 'citation_issue')[0])
    if issue == None : issue = ''
    return issue

def get_date(soup):
    date = ps.strip(get_meta_name_content(soup, 'citation_publication_date')[0])
    if date == None : date = ''
    return date

def get_atype(soup):
    atype = ps.strip(get_meta_name_content(soup, 'dc.type')[0])
    if atype == None: atype = ''
    return atype

def get_auth_keywords(soup):
    keywords = [li.get_text(strip=True) for li in soup.select('ul.c-article-subject-list li')]
    if keywords== None: keywords = ''
    return keywords

def get_abs(soup):
    abs = ps.strip(get_meta_name_content(soup, 'dc.description')[0])
    if abs == None: abs = ''
    return abs

### references

def remove_tags_except_i(text):
    cleaned_text = re.sub(r'<(?!/?i\b)[^>]*>', '', text)
    return cleaned_text

def get_refs(soup):
    aid = get_aid_doi(soup)
    refs = get_meta_name_content(soup, 'citation_reference')
    if refs == None: return None
    df = DataFrame(columns=['aid','rid','author','title','source','year','target'])

    for i, ref in enumerate(refs):
        info = {}

        matches = re.findall(r'citation_(\w+)=([^;]+);', ref)
        authors = []
        for key, value in matches:
            key = key.strip()
            value = value.strip()
            if key == 'author': authors.append(value)
            elif key in ['title', 'journal_title', 'year']:
                info[f'citation_{key}'] = value
        if authors: info['citation_author'] = '; '.join(authors)

        # print('info:', info)
        #if 'citation_title' in info:
        df.loc[i,'aid'] = aid
        df.loc[i,'rid'] = ''

        if 'citation_author' in info: df.loc[i,'author'] = info['citation_author']
        else: df.loc[i,'author'] = ''

        if 'citation_title' in info: df.loc[i,'title'] = info['citation_title']
        else: df.loc[i,'title'] = ''

        if 'citation_journal_title' in info: df.loc[i,'source'] = info['citation_journal_title']
        else: df.loc[i,'source'] = ''

        if 'citation_year' in info: df.loc[i,'year'] = info['citation_year']
        else: df.loc[i,'year'] = ''

        df.loc[i,'target'] = ''

    return df

def get_refs_div_info(soup, df):
    if df is None: return None

    ref_lis = soup.findAll('li', class_='c-article-references__item js-c-reading-companion-references-item')
    if ref_lis == None: return None

    if df.shape[0] == len(ref_lis):
        for i, li in enumerate(ref_lis):
            p_tag = li.find('p',class_='c-article-references__text') 
            df.loc[i,'rid'] = p_tag.get('id') if p_tag else None

            p_string = str(p_tag)
            p_text = p_tag.get_text()

            year_match = re.search(r'\((\d{4})[^\)]*\)', p_text)
            year = year_match.group(1) if year_match else None
            df.loc[i,'year'] = year

            if year:
                parts = p_string.split(f'{year_match.group(0)}.', 1)
                if len(parts) > 1:
                    remaining_text = parts[1].strip()
                    remaining_text = remove_tags_except_i(remaining_text)

                    
                    if df.loc[i,'title'] == '': 
                        title_end = remaining_text.find('<i>')                        
                        if title_end != -1: title = remaining_text[:title_end].strip()
                        else: title = remaining_text.strip() # Fallback
                        df.loc[i,'title'] = title

                    source_tag = p_tag.find('i')
                    source = source_tag.get_text() if source_tag else ''
                    if df.loc[i,'source'] == '' : df.loc[i,'source'] = source

                    if df.loc[i,'title'] == '' and df.loc[i,'source'] != '' :
                        df.loc[i,'title'] = source
                        df.loc[i,'source'] = '' 

    return df

