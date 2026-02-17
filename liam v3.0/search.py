import json
import numpy as np
from indexer import parse

from numpy import dot
from numpy.linalg import norm


def cosim(a,b):
    cos_sim = dot(a, b)/(norm(a)*norm(b))
    return cos_sim

def search():
    request = input("Search : ")
    with open("vocab.json", mode="r", encoding="latin-1") as f:
        words = json.load(f)

    request_words = set(request.split())
    parsed_request = [parse(word) for word in request_words]
    request_words = parsed_request
    request_vector = []
    for word in words:
        word = parse(word)
        if word in request_words:
            request_vector.append(1/len(request_words))
        else:
            request_vector.append(0)

    for word in request_words:
        if word not in words:
            request_vector.append(1/len(request_words))
    
    with open("tf_idf.json", mode="r", encoding="latin-1") as f:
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
    for article in scores[:5]:
        print(article)

while True:
    search()    




