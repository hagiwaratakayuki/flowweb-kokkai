import ginza

import spacy
nlp = spacy.load("ja_ginza")

from collections import defaultdict
frames = defaultdict(lambda: 0)  # 依存関係の出現頻度を格納
sentences = set()  # 重複文検出用のset
# print([(token.lemma_, token.orth_, token.norm_,) for token in nlp("スーパー三百一条")])
fin = "憲法の4条の、第9項改正は3の、イ、あるいはロ"
print(fin)
print([t.norm_ for t in nlp(fin)])
for token in nlp(fin):

    if token.pos_ == 'NUM' or token.norm_ == 'の' or token.text in {'あるいは', '復', '乃至', 'と', '叉', '亦', 'イ', 'ロ'}:
        print(token, ':', token.dep_, '->', token.head)
        print([(a.norm_, a.pos_, a.dep_) for a in token.ancestors])
        print([(c.norm_, c.pos_, c.dep_) for c in token.children])
