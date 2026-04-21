import re

def get_section(soup):
    section = soup.find('#DHQtext > div')
    if section == None : section = ''
    else : section = section.get_text(strip=True)
    return section

def extract_ptr_target(text):
  match = re.search(r'<ptr[^>]*target="([^"]*)"[^>]*>', text)
  if match: return match.group(1)
  else: return None

def remove_tags_except_ptr(text):
  cleaned_text = re.sub(r'<(?!/?ptr\b)[^>]*>', '', text)
  return cleaned_text

def postprocess_sentences(sentences):
    processed_sentences = []
    i = 0
    while i < len(sentences):
        sentence = sentences[i]
        if i + 1 < len(sentences) and sentences[i+1].startswith("<ptr"):
            processed_sentences.append(sentence + " " + sentences[i+1])
            i += 2
        else:
            processed_sentences.append(sentence)
            i += 1
    return processed_sentences
