import Stemmer
import bm25s
'''
from lib.search import *

# --- Example Usage ---
docs = {
    1: "building an inverted index in python requires clean tokenization.",
    2: "Python search engines rely on inverted indexes for fast lookups.",
    3: "tokenize text and removing stopwords improves search reliability.",
}

inverted_index = build_inverted_index(docs)
print(inverted_index["search"])  # Output: [2, 3]
print(inverted_index["tokenize"])  # Output: [3]


# entity recognition
for text in ["Flights to Jakarta", "flights to jakarta", "jakarta"]:
  doc = nlp(text)
  print(f"{text!r} -> {[(e.text, e.label_) for e in doc.ents]}")


'''


docs = [
    "building an inverted index in python requires clean tokenization.",
    "Python search engines rely on inverted indexes for fast lookups.",
    "tokenize text and removing stopwords improves search reliability.",
]


print(bm25s.tokenize(docs).__repr__)

# output:
'''
"ids": [
    0: [0, 1, 2, 3, 4, 5, 6]
    1: [3, 7, 8, 9, 1, 10, 11, 12]
    2: [13, 14, 15, 16, 17, 7, 18]
  ],
  "vocab": [
    'building': 0
    'clean': 5
    'engines': 8
    'fast': 11
    'improves': 17
    'index': 2
    'indexes': 10
    'inverted': 1
    'lookups': 12
    'python': 3
    ... (total 19 tokens)
  ],
'''


# inv_index = build_inverted_index({doc_id: text for doc_id, text in enumerate(docs)})

# print(inv_index)

bm25_retriever = bm25s.BM25(method="lucene")

# tokenised_docs = [extract_keywords(doc) for doc in docs]
tokenised_docs = [doc.split() for doc in docs]
bm25_retriever.index(tokenised_docs)

query = "indexes for"
# bm25_doc_ids, bm25_scores = bm25_retriever.retrieve([extract_keywords("tokenize")], k=len(docs))
bm25_doc_ids, bm25_scores = bm25_retriever.retrieve([query.split()], k=len(docs))
print(float(bm25_scores[0][0]))
print(bm25_doc_ids)

print(bm25_scores)







# https://github.com/xhluca/bm25s#corpus-format
text_corpus = [
    "a cat is a feline and likes to purr",
    "a dog is the human's best friend and loves to play",
]

metadata_corpus = [
    {"id": "cat-doc", "title": "About Cat", "text": text_corpus[0]},
    {"id": "dog-doc", "title": "About Dog", "text": text_corpus[1]},
]

stemmer = Stemmer.Stemmer("english")
# Pick the text field(s) you want to index.
corpus_tokens = bm25s.tokenize([doc["text"] for doc in metadata_corpus], stemmer=stemmer)
print(corpus_tokens)

# Retrieved documents will be the original dictionary entries.
retriever = bm25s.BM25(corpus=metadata_corpus)
print(retriever.index(corpus_tokens))

# Query the corpus
query = "cats and dogs"
stemmer = Stemmer.Stemmer("english")
query_tokens = bm25s.tokenize(query, stemmer=stemmer)

# Get top-k results as a tuple of (doc ids, scores). Both are arrays of shape (n_queries, k).
# To return docs instead of IDs, set the `corpus=corpus` parameter.
results, scores = retriever.retrieve(query_tokens, k=2)

for i in range(results.shape[1]):
    doc, score = results[0, i], scores[0, i]
    print(f"Rank {i+1} (score: {score:.2f}): {doc}")


docs = [
    "hello! and",
    "world. okay",
    "to-day",
    "database ate dnkdwn hello"
]
stemmer = Stemmer.Stemmer("english")
print(bm25s.tokenize(docs, stemmer=Stemmer.Stemmer("english")))



print(list(bm25s.tokenize(docs)))









'''

docs = [
    "building an inverted index in python requires clean tokenization.",
    "Python search engines rely on inverted indexes for fast lookups.",
    "tokenize text and removing stopwords improves search reliability.",
]


'''

docs = [
    {
        "id": "1",
        "title": "full text search"
    },
    {
        "id": "2",
        "title": "vector embedding"
    }
]
'''
# https://github.com/xhluca/bm25s#quickstart
stemmer = Stemmer.Stemmer("english")

corpus_tokens = bm25s.tokenize(docs, stopwords="en", stemmer=stemmer)

tokenised_docs = [extract_keywords(doc["title"]) for doc in docs]

inv_index = build_inverted_index({doc["id"]: doc["title"] for doc in docs})

print(inv_index)

bm25_obj = bm25s.BM25(method='lucene')
bm25_obj.index(tokenised_docs)
bm25_doc_ids, bm25_scores = bm25_obj.retrieve([extract_keywords("vector embedding")], k=len(docs))
print(bm25_doc_ids)

print(bm25_scores)
'''
