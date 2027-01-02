import ginza

import spacy
nlp = spacy.load("ja_ginza")

from collections import defaultdict
frames = defaultdict(lambda: 0)  # 依存関係の出現頻度を格納
sentences = set()  # 重複文検出用のset
# print([(token.lemma_, token.orth_, token.norm_,) for token in nlp("スーパー三百一条")])
fin = "十条、或るいは第2項ですね、憲法の"
print(fin)
print([t.norm_ for t in nlp(fin)])
doc = nlp(fin)


for token in doc:

    print(token, '(', token.pos_, token.dep_, ')',
          '->', token.head, token.pos_, token.norm_)
    print('ancestors:', [(a.norm_, a.pos_, a.dep_) for a in token.ancestors])
    print('children:', [(c.norm_, c.pos_, c.dep_) for c in token.children])
