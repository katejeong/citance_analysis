import re
import json

from pandas import DataFrame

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

# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity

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
    aid = strip(get_meta_name_content(soup, 'citation_doi')[0])
    aid = aid.split('/')[-1]
    if aid == None: aid = ''
    return aid

def get_title(soup):
    title = strip(get_meta_prop_content(soup, 'og:title')[0])
    if title == None: title = ''
    return title

def get_authors(soup):
    author_names = get_meta_name_content(soup, 'citation_author')
    if author_names == None: return None
    else: author_names = [strip(elem) for elem in author_names]

    author_affiliations = get_meta_name_content(soup, 'citation_author_institution')
    if author_affiliations == None: author_affiliations = [''] * len(author_names)
    else: author_affiliations = [strip(elem) for elem in author_affiliations]

    if len(author_names) != len(author_affiliations):
        for i in range(len(author_names)):
            if i < len(author_affiliations): author_affiliations[i] = author_affiliations[i]
            else: author_affiliations.append('')

    authors = [f'{author_names[i]};{author_affiliations[i]}' for i in range(len(author_names))]
    return authors

def get_volume(soup):
    vol = strip(get_meta_name_content(soup, 'citation_volume')[0])
    if vol == None : vol = ''
    return vol

def get_issue(soup):
    issue = strip(get_meta_name_content(soup, 'citation_issue')[0])
    if issue == None : issue = ''
    return issue

def get_date(soup):
    date = strip(get_meta_name_content(soup, 'citation_publication_date')[0])
    if date == None : date = ''
    return date

def get_atype(soup):
    text = find_datalayer_script(soup)
    if not text: return None

    start = text.find('[')
    end = text.rfind(']')
    if start != -1 and end != -1 and start < end:
        json_string = text[start:end+1]
        data = json.loads(json_string)
        if data and isinstance(data[0], dict):
            return data[0].get('type')

def get_auth_keywords(soup):
    text = find_ld_json_script(soup)
    if not text: return None

    data = json.loads(text)
    keywords = data.get('keywords')

    if keywords== None: keywords = ''
    return keywords

def get_abs(soup):
    abs = soup.find('section', class_='abstract')
    if abs: abs = abs.get_text(strip=True)
    if abs == None: 
        text = find_ld_json_script(soup)
        if not text: return None
        data = json.loads(text)
        abs = data.get('description')
    if abs == None: abs = ''
    return abs

### references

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

    ref_divs = soup.findAll('div', class_='js-splitview-ref-item')
    if ref_divs == None: return None

    if df.shape[0] == len(ref_divs):
        for i,div in enumerate(ref_divs):
            if div.has_attr('content-id'):
                df.loc[i,'rid'] = div['content-id']
            if div.find('div', class_='article-title'):
                if df.loc[i,'title'] == '':
                    df.loc[i,'title'] = div.find('div', class_='article-title').get_text(strip=True)
                if div.find('div', class_='source'):
                    if df.loc[i,'source'] == '':
                        df.loc[i,'source'] = div.find('div', class_='source').get_text(strip=True)
            else:
                if div.find('div', class_='source'):
                    if df.loc[i,'source'] == '':
                        df.loc[i,'title'] = div.find('div', class_='source').get_text(strip=True)

            # if div.find('div', class_='source'):
            #     if df.loc[i,'title'] == '':
            #         div.find('div', class_='article-title').get_text(strip=True)
        
    return df

    # for div in ref_divs:
    #     if div.has_attr('content-id'):
    #         ref_id = div['content-id']
    #         ref_ids.append(ref_id)
    #         print('ref_id:', ref_id)

    #         if div.find('div', class_='article-title'):
    #             title = div.find('div', class_='article-title').get_text(strip=True)
    #         elif div.find('div', class_='source'):
    #             title = div.find('div', class_='source').get_text(strip=True)
    #         else :
    #             title = ''
    #             continue
    #         df = assign_id_based_on_similarity(df, title, ref_id, 0.5)

    return df

# def assign_id_based_on_similarity(df, in_text, ref_id, threshold=0.9):
#     if df is None: return

#     vectorizer = TfidfVectorizer().fit([in_text] + df['title'].tolist())
#     tfidf_matrix = vectorizer.transform([in_text] + df['title'].tolist())

#     if tfidf_matrix.shape[0] < 2:
#         return

#     cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

#     for i, similarity in enumerate(cosine_sim):
#         if similarity > threshold: df.loc[i, 'rid'] = ref_id

#     return df

