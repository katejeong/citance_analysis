import re

def remove_tags_except_a(text):
    cleaned_text = re.sub(r'<(?!/?a\b)[^>]*>', '', text)
    return cleaned_text

def remove_tag_intitle(text):
    cleaned_text = re.sub(r'title=".*?"', 'title=""', text)
    return cleaned_text

def postprocess_sentences(sentences):
    processed_sentences = []
    i = 0
    while i < len(sentences):
        sentence = sentences[i]
        if i + 1 < len(sentences) and sentences[i+1].startswith("<a"):
            processed_sentences.append(sentence + " " + sentences[i+1])
            i += 2
        else:
            processed_sentences.append(sentence)
            i += 1
    return processed_sentences
