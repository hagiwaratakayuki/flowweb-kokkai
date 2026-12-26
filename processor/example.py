import ginza

import spacy
nlp = spacy.load("ja_ginza")

from collections import defaultdict
frames = defaultdict(lambda: 0)  # 依存関係の出現頻度を格納
sentences = set()  # 重複文検出用のset
# print([(token.lemma_, token.orth_, token.norm_,) for token in nlp("スーパー三百一条")])
fin = "憲法の5ですね、あるいは4の、第3、これと民法の3ですが"
print(fin)
print([t.norm_ for t in nlp(fin)])
for token in nlp(fin):

    print(token, '(', token.pos_, token.dep_, ')', '->', token.head)
    print('ancestors:', [(a.norm_, a.pos_, a.dep_) for a in token.ancestors])
    print('children:', [(c.norm_, c.pos_, c.dep_) for c in token.children])
