import os
import math
import json

class index:
    def __init__(self):
        pass
    
    def parse(self, word):
        word = word.lower()
        n_word = ''
        for l in word:
            if l.isalpha() == True:
                n_word+=l
        word = n_word
        return word
    
    def get_words(self):
        words = set()
        path = os.path.join(os.sep, os.getcwd(),"Articles")
        for file in os.listdir(path):
            with open(f"{path}{os.sep}{file}", 'r', encoding = 'utf-8') as f:
                text = f.read()
                text = text.split()
                for word in text:
                    word = self.parse(word)
                    if word=='':
                        pass
                    elif word not in words:
                        words.add(word)
        return words

    def get_file_tc(self, file, words):
        word_freq = {}
        with open(file, "r", encoding = "utf-8") as f:
            text = f.read()
            text = text.split()
            for word in text:
                count = 0
                word = self.parse(word)
                if word in words:
                    if word in word_freq.keys():
                        word_freq[word]+=1
                    else:
                        word_freq[word]=1
        total = 0

        return word_freq

    def get_all_files_tc(self, words):
        word_freqs = {}
        path = os.path.join(os.sep, os.getcwd(),"Articles")
        for file in os.listdir(path):
            freq = self.get_file_tc(f"{path}{os.sep}{file}", words)
            word_freqs[file] = freq
        return word_freqs

    def get_total_word_count(self, word_freqs, words):
        word_count = {}
        for word in words:
            word_count[word] = 0
            for article in word_freqs.keys():
                if word in word_freqs[article]:
                    word_count[word]+=word_freqs[article][word]
        return word_count

    def get_file_tf(self, words, word_freq):
        total = 0
        for word in word_freq.keys():
            total+=word_freq[word]
        for word in words:
            if word in word_freq.keys():
                word_freq[word] = word_freq[word]/total
            else:
                word_freq[word] = 0
        
        return word_freq

    def get_all_files_tf(self, words):
        word_freqs = self.get_all_files_tc(words)
        word_counts = self.get_total_word_count(word_freqs, words)
        for file in word_freqs:
            word_freqs[file] = self.get_file_tf(words, word_freqs[file])
        return word_freqs

    def idf(self, words, word_freqs):
        idf = {}
        for word in words:
            for article in word_freqs.keys():
                total = 0
                if word in word_freqs[article] != 0:
                    total += 1
            idf[word] = len(word_freqs)/total
            
        for word in words:
            idf[word] = math.log(idf[word])
        return idf

    def tf_idf(self, words):
        tf_idf = {}
        word_freqs = self.get_all_files_tf(words)
        idf = self.idf(words,word_freqs)
        for article in word_freqs.keys():
            tf_idf[article] = {}
            for word in words:
                tf_idf[article][word] = word_freqs[article][word]*idf[word]
                #print(word_freqs[article][word],idf[word],tf_idf[article][word])
        return tf_idf

    def order(self, tf_idf):
        #Now we order the articles according to their score and return
        ordered_idf = {}
        for article in tf_idf.keys():
            items = tf_idf[article].items()
            #print(items)
            ranked = sorted(items, key=lambda item : item[0], reverse=True)
            ranked = dict(ranked)
            ordered_idf.update({article : ranked})
        return ordered_idf

index = index()
words = index.get_words()
tf_idf = index.order(index.tf_idf(words))
with open("words.json", mode="w", encoding="utf-8") as f:
    json.dump(list(words), f, ensure_ascii=False, indent=2)
with open("tf_idf.json", mode="w", encoding="utf-8") as f:
    json.dump(tf_idf, f, ensure_ascii=False, indent=2)
