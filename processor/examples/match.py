from spacy.matcher import Matcher
import spacy
nlp = spacy.load("ja_ginza")

matcher = Matcher(nlp.vocab)
pattern = [{"NORM": {"REGEX": '^\\d+$'}}]
matcher.add("Test", [pattern])
# print([(token.lemma_, token.orth_, token.norm_,) for token in nlp("スーパー三百一条")])
fin = "ハイパーウェポンが五千二〇〇百噸"
print(fin)
print([(t.norm_, t.pos_) for t in nlp(fin)])
doc = nlp(fin)
matches = matcher(doc)

for match_id, start, end in matches:
    string_id = nlp.vocab.strings[match_id]  # Get string representation
    span = doc[start:end]  # The matched span
    print(match_id, string_id, start, end, span.text)
