import sys
import os

#sys.path.append(os.getcwd())

import pandas as pd

input = 'C:\\Users\\user\\data_article.xlsx'
output = 'C:\\Users\\user\\data_article_lemma.xlsx'

df = pd.read_excel(input)
print(df)

import nltk

nltk.download()

