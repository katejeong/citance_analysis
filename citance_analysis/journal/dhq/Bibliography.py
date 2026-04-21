import re

from utils import parser as ps

def get_title(soup):
    title = soup.find('title')
    if title == None : title = soup.find('title').get_text(strip=True)
    else : title = title.get_text(strip=True)
    title = ps.strip(title)
    return title

def get_authors(soup):
    author_list = []

    authors = soup.find_all('dhq:authorInfo')
    for author in authors:
        name = author.find('dhq:author_name')
        first = ''.join(name.find_all(text=True, recursive=False)).strip()
        first = re.sub(',',' ',first)
        family = author.find('dhq:family')
        if family == None: family = ''
        else: family = family.get_text(strip=True)
        full_name = first + ', ' + family

        affn = ps.get_items(author,'dhq:affiliation')
        affn = re.sub(';',' ',affn)

        email = ps.get_items(author,'email')
        email = re.sub(';',' ',email)

        orcid = author.find('idno')
        if orcid == None : orcid = ''
        else :
            orcid = orcid.get_text(strip=True)  
            orcid = orcid.split('/')[-1]  

        full_info = full_name + ';' + affn + ';' + email + ';' + orcid
        author_list.append(full_info)

    return author_list

def get_aid(soup):
    aid = soup.select_one('publicationStmt > idno[type="DHQarticle-id"]')
    if aid == None: aid = ''
    else: aid = aid.get_text(strip=True)
    return aid

def get_volume(soup):
    vol = soup.select_one('publicationStmt > idno[type="volume"]')
    if vol == None : vol = ''
    else : vol = vol.get_text(strip=True)
    return vol

def get_issue(soup):
    issue = ps.get_item(soup,'publicationStmt > idno[type="issue"]')
    return issue

def get_date(soup):
    date = soup.find('date')
    if date and date.has_attr('when'):
        date = date['when']
        return date
    else:
        return ""

def get_atype(soup):
    atype = ps.get_items(soup,'dhq:articleType')
    return atype

def get_dhq_keywords(soup):
    keys = soup.select_one('profileDesc > textClass > keywords[scheme="#dhq_keywords"]')

    if keys:
        terms = keys.find_all('term')
        if terms: return ';'.join([term.get('corresp') for term in terms])
        else:
            items = keys.find_all('item')
            if items:return ';'.join([item.text for item in items])
    else:
        return None

def get_auth_keywords(soup):
    keys = soup.select_one('profileDesc > textClass > keywords[scheme="#authorial_keywords"]')
    if keys:
        terms = keys.find_all('term')
        if terms: 
            if terms[0].has_attr('corresp'):
                return ';'.join([term.get('corresp') for term in terms])
            else:
                return ';'.join([term.text for term in terms])
        else:
            items = keys.find_all('item')
            if items: return ';'.join([item.text for item in items])
    else:
        return None

def get_abs(soup):
    abs = ps.get_items(soup,'dhq:abstract')
    abs = ps.strip(abs)
    return abs
