import os
with open(f"AMARYLLIS-98-extrait-OFIL{os.sep}OFIL{os.sep}OD1", "r", encoding = "latin-1") as f:
    text = f.read()
    articles = text.split("<TEI.2>")

opening_string = "<div type='article' id="
#closing_string = "> <"
for article in articles:
    if len(article)>4:
        i = article.find(opening_string)
        article = article[i+len(opening_string):]
        i2 = article.find(">")
        ID = article[:i2]
        if ID != "":
            with open(f"data{os.sep}{ID}", "w+", encoding = "latin-1") as f:
                f.write(article)



    
    
