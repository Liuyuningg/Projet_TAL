import os
import math
import json
import spacy
from nltk.corpus import stopwords
from nltk.stem.snowball import SnowballStemmer
stemmer = SnowballStemmer(language='french')
stopWords = set(stopwords.words('french'))
nlp = spacy.load("fr_core_news_sm")

def get_text(file):
    with open(file, "r", encoding="latin-1") as f:
        text = f.read()
        text = nlp(text)
    return [x.text for x in text]

def parse(word):
        word = word.lower()
        if word in stopWords:
            return ''
        else:
            word = stemmer.stem(word)
        return word

def word_freq(text : list):
    word_count = {}
    total = 0
    for word in text:
        word = parse(word)
        if word in word_count.keys():
            word_count[word]+=1
        else:
            word_count[word]=1
        total+=1
    return {list(word_count.items())[i][0] : list(word_count.items())[i][1]/total for i in range(len(list(word_count.items())))}

def collect_vocab(file_word_freqs : dict):
    total_word_count = {}
    for file in file_word_freqs.keys():
        for word in file_word_freqs[file].keys():
            if word in total_word_count.keys():
                total_word_count[word] += 1
            else:
                total_word_count[word] = 1
    print("len(total_word_count) : ", len(total_word_count))
    return total_word_count, set(total_word_count.keys())

def fill_vector(file_word_freq : dict, vocab : set):
    for word in vocab:
        if word not in file_word_freq:
            file_word_freq[word] = 0
        else:
            pass
    return file_word_freq

def get_all_word_freqs():
    file_word_freqs = {}
    path = os.path.join(os.sep, os.getcwd(),"sample")
    for file in os.listdir(path):
        text = get_text(f"{path}{os.sep}{file}")
        file_word_freq = word_freq(text)
        file_word_freqs[file] = file_word_freq
    return file_word_freqs

def idf(vocab : set, total_word_count : dict, file_word_freqs : dict):
    idf = {}
    for word in vocab:
        idf[word] = math.log(len(file_word_freqs)/total_word_count[word])
    return idf

def tf_idf(idf, file_word_freqs, vocab):
    tf_idf = {}
    for file in file_word_freqs:
        tf_idf[file] = {}
        for word in vocab:
            tf_idf[file][word] = file_word_freqs[file][word]*idf[word]
    return tf_idf

def order(tf_idf):
        ordered_idf = {}
        for article in tf_idf:
            items = tf_idf[article].items()
            #print(items)
            ranked = sorted(items, key=lambda item : item[0])
            ranked = dict(ranked)
            ordered_idf.update({article : ranked})
        return ordered_idf


def run():
    file_word_freqs = get_all_word_freqs()
    total_word_count, vocab = collect_vocab(file_word_freqs)
    for article in file_word_freqs:
        file_word_freqs[article] = fill_vector(file_word_freqs[article], vocab)
    IDF = idf(vocab, total_word_count, file_word_freqs)
    TF_IDF = tf_idf(IDF, file_word_freqs, vocab)
    TF_IDF = order(TF_IDF)
    vocab = sorted(vocab)

    with open("vocab.json", mode="w", encoding="utf-8") as f:
        json.dump(vocab, f, ensure_ascii=False, indent=2)
    with open("tf_idf.json", mode="w", encoding="utf-8") as f:
        json.dump(TF_IDF, f, ensure_ascii=False, indent=2)














    
