import json
import numpy as np
from indexer import index

from numpy import dot
from numpy.linalg import norm


def cosim(a,b):
    cos_sim = dot(a, b)/(norm(a)*norm(b))
    return cos_sim

def search():
    request = input("Search : ")
    with open("words.json", mode="r", encoding="utf-8") as f:
        words = json.load(f)

    request_words = set(request.split())
    request_vector = []
    for word in words:
        word = index.parse(word)
        if word in request_words:
            print(word)
            request_vector.append(1/len(request_words))
        else:
            request_vector.append(0)
    print(request_vector)

    for word in request_words:
        if word not in words:
            request_vector.append(1/len(request_words))
    
    with open("tf_idf2.json", mode="r", encoding="utf-8") as f:
        tf_idf = json.load(f)

    scores = {}
    for article in tf_idf:
        vector = list(tf_idf[article].values())
        for word in request_words:
            if word not in words:
                vector.append(0)
        scores[article] = cosim(vector, request_vector)

    scores = scores.items()
    scores = sorted(scores, key = lambda score : score[1], reverse = True)
    for article_score in scores:
        print(article_score[0], article_score[1])

while True:
    search()    




