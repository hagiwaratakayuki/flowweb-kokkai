
from ast import List
from collections import defaultdict
from typing import DefaultDict, Dict, Set
from spacy.tokens import Doc, Token, Span
from .dtos import LawDTO, LawDTOList


def link_law_and_token(doc: Doc, law_dto_list: LawDTOList):
    law_dto_list.rewind()

    while law_dto_list.step():
        law_dto = law_dto_list.now
        if law_dto.is_guess:
            continue
        span = doc.char_span(law_dto.start, law_dto.end)

        if span == None:
            continue
        law_dto.tokens = span

        for token in span:
            root = list(token.ancestors)[-1]
            law_dto.root.add(root)
