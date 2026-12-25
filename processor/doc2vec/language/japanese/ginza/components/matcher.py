from doc2vec.spacy.components.nlp.loader import load_matcher
from doc2vec.language.japanese.ginza.components.const import MODEL_NAME


def load_japanese_matcher():
    return load_matcher(model_name=MODEL_NAME)
