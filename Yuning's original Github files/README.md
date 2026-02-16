# Projet\_TAL



Project description : Search engin. Specifically, search engine for academic articles. 

Why academic articles ? : Predictable structure. Also, clear need for new ways to search for articles. So many are written every year that many are lost in the heap, which means that many experiments are repeated for no good reason. Most search engines use number of citations as a way to gauge article quality. This makes intuitive sense: a better-quality article is likely to have more citations and vice-versa. However, this also means that sensationalist or polemic articles are more likely to gain traction than safer, more robust but less exciting ones. Ideally, we want to create a search engine that enables researchers to more easily find less well-known works. However, for now we will be focusing on creating a functional search engine that just searches for keywords and ranks the articles according to how frequently they appear and where (a word that appears in the abstract or title is likely to be more pertinent than one that only appears in the main text).



------11/02--------



Creation of TAL folder. Asked ChatGPT to generate and zip 100 short scientific articles with the following structure (.txt format): Title, Abstract, Main body. Worked ok, but a many of the articles were more or less identical and contained many repeating phrases. Also, they were more structured, using the following format : Title, Abstract, Introduction, Methods, Results, Discussion, Conclusion. Got to work on the code. Here is the basic idea :

For every file in the folder : Open file -> Store Title, Abstract and Main body separately in memory -> Count how many times the keywords appear in Title, Abstract and Body -> Compute score

Once every file is associated with a score, they are ranked and returned accordingly.

We used only Python. The resulting code is functional. There are obvious limitations. The most glaring is that this code only works with .txt. It must be adapted to work with pdf as well. Sections are assumed to be named explicitly "Title:", "Abstract:", "Introduction:" which may not always be the case. There might be a fundamental flaw with the way we separate out the sections : we assume that these words are never used before that section. Using the ":" afterwards limits the risk this poses considerably, but again there may still be cases where the search engine gets confused (Ex : an article with a title like "The Concrete and the Abstract: the evolution of two opposing concepts in philosophy from Aristotle to today")



------------



-----14/02----

Created alternative version using tf-idf and an index function that preprocesses the files. Then asked chatgpt to modify the file to make it more efficient. indexer.py sort of works but there are a few bugs. Chatgpt version doesn't work with search function for some reason

