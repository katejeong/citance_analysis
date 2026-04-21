import re
import Bibliography as bib

from utils import parser as ps
from pandas import DataFrame

def get_ref_authors(soup):
    authors = soup.select('author')

    if len(authors)==0: 
        author_string = soup.find_all(text=True, recursive=True)
        if len(author_string)==0: author_string=''
        else: author_string=author_string[0]
    else:
        author_string = []
        for author in authors: author_string.append(author.get_text())
        author_string = ';'.join(author_string)
    author_string = ps.strip(author_string)
    return author_string

def get_ref_title(soup):
    text = soup.select_one('title[rend="quotes"]')
    if text == None: text = ''
    elif len(text)==0: text = ps.get_item(soup,'title')
    else: text = text.get_text(strip=True)
    text = ps.strip(text)
    return text

def get_ref_resource(soup):
    text = soup.select_one('title[rend="italic"]')
    if text == None: text =''
    elif len(text)==0: 
        text = soup.select_one('title',class_ = None)
        if text == None : text = ''
        else : text = text.get_text(strip=True)
        text = ps.strip(text)
    else: text = text.get_text(strip=True)
    text = ps.strip(text)
    return text

def get_ref_year(soup):
    aid = soup['xml:id']
    year = re.findall(r'\d+', aid)
    if len(year)==0: year=''
    else: year = year[0]
    return year

def get_ref_link(soup):
    text = soup.select('ref[target]')
    if len(text)==0: text = ''
    else: text = text[0].get_text(strip=True)
    text = ps.strip(text)
    return text

def get_bibs(soup):
    aid = bib.get_aid(soup)
    bibs = soup.select('listBibl > bibl')
    df = DataFrame(columns=['aid','rid','author','title','source','year','target'])

    for i in range(len(bibs)):
        if not bibs[i].has_attr('xml:id'): continue
        df.loc[i,'aid'] = aid
        df.loc[i,'rid'] = bibs[i]['xml:id']
        df.loc[i,'author'] = get_ref_authors(bibs[i])
        df.loc[i,'title'] = get_ref_title(bibs[i])
        df.loc[i,'source'] = get_ref_resource(bibs[i])
        df.loc[i,'year'] = get_ref_year(bibs[i])
        df.loc[i,'target'] = get_ref_link(bibs[i])
    return df

def test_get_bibs(soup):
    bibs = soup.select('listBibl > bibl')
    for i in range(len(bibs)):
        if not bibs[i].has_attr('xml:id'): break
