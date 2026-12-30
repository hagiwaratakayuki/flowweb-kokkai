
from collections import defaultdict
from operator import is_, le
from pydoc import doc
import re
from sqlite3 import connect
import token
from turtle import mode
from typing import Dict, Iterator, List, Optional, Set, Tuple, Union, Any

from ginza import children
from regex import T
from sklearn import base
from spacy.matcher import Matcher
from spacy.tokens import Doc, Span, Token


from doc2vec.language.japanese.ginza.components.keyword_extractor.rule_component.kokkai.lawname.dtos import LawDTOList, LawDTO
from doc2vec.language.japanese.ginza.components.keyword_extractor.rule_component.kokkai.lawname.types import IsCountChapterFlag, カタカナ章表現を示すフラグ
from doc2vec.spacy.components.nlp.loader import load_matcher, loadnlp
スーパー301条対策のパターン = re.compile('ス.パ.')

chapter_grouping_word = set('編章節款目')

chapter_level_word = "条項号"
最大深さ = len(chapter_level_word)  # 条項号+イロハ
章の区分と数値の変換表 = {chapter_level_word[i]               : i for i in range(len(chapter_level_word))}
カタカナ一文字 = {'イ', 'ロ', 'ハ', 'ニ', 'ホ', 'ヘ', 'ト', 'チ', 'リ', 'ヌ', 'ル', 'ヲ', 'ワ', 'カ', 'ヨ', 'タ', 'レ', 'ソ', 'ツ', 'ネ', 'ナ', 'ラ', 'ム',
           'ウ', 'ヰ', 'ノ', 'オ', 'ク', 'ヤ', 'マ', 'ケ', 'フ', 'コ', 'エ', 'テ', 'ア', 'サ', 'キ', 'ユ', 'メ', 'ミ', 'シ', 'ヱ', 'ヒ', 'モ', 'セ', 'ス', 'ン'}
chapter_level_set = set(chapter_level_word)


class TokenPathNodes:
    nodes: List[Token]

    def __init__(self) -> None:
        self.nodes = []

    def get_chapter_exprssion


class TokenPath(TokenPathNodes):
    linked_path: Optional[TokenPathNodes]
    is_swap_tail: bool

    def __init__(self, linked_path: Optional[TokenPathNodes] = None) -> None:
        self.linked_path = linked_path
        self.is_swap_tail = False
        super().__init__()


class DocCursor:
    def __init__(self, doc: Doc) -> None:
        self.doc = doc
        self.limit = len(doc) - 1
        self.index = 0

    def has_next(self, step=0):
        return self.index + step <= self.limit

    def is_exist_next_next(self, token: Token):
        return token.i <= self.limit

    def step(self):
        token = self.doc[self.index]
        self.index += 1
        return token

    # ループのなかで、常にstepの後、has_nextとセットで呼ばれるのが前提
    def get_next(self):
        return self.doc[self.index]


def extract_chapter_expressions(doc: Doc, law_dto_list: LawDTOList, model_name):
    pass


def get_chapter_numbers(doc: Doc):
    token_path_list = []

    checked = set()

    is_parallel = False
    parallel_expression_targets = set()

    root_to_path_map: Dict[Token, List[Token]] = {}
    token_path_list = []

    targeting_path: Optional[TokenPath] = None
    root: Optional[Token] = None
    just_right_root: Optional[Token] = None
    doc_cursor = DocCursor(doc)
    while doc_cursor.has_next():
        token = doc_cursor.step()
        if token.dep_ == 'ROOT':
            is_parallel = False
            just_right_root = root

            parallel_expression_targets = set()

            targeting_path = None
            root = None

            continue
        if root == None and token.head != just_right_root:
            root = _get_token_belongs_root(token)

        if token in checked:
            continue
        chapter_token = None
        if _check_is_chapter_number(token):
            chapter_token = token
        else:
            chapter_token

        # 　ここに分岐チェック

        if targeting_path == None:
            targeting_path = TokenPath()

        else:

            targeting_path = TokenPath(linked_path=targeting_path)
            targeting_path.is_swap_tail = token in parallel_expression_targets
        token_path_list.append(targeting_path)

        right_before_root: Optional[Token] = None
        root: Optional[Token] = None
        is_include_root = False

        for ancestor in token.ancestors:
            checked.add(ancestor)
            if ancestor.pos_ == 'PRON':
                if not doc_cursor.has_next():
                    break
                if doc[ancestor.i + 1].text == 'と':
                    targeting_path
                    break

            if ancestor.dep_ != 'ROOT':
                right_before_root = ancestor
            else:
                root = ancestor
                if right_before_root != None:
                    between_children = [
                        child for child in right_before_root.children if child.idx > right_before_root]

                    if len(between_children) == root.idx - right_before_root.idx - 1:
                        for between_child in between_children:
                            if between_child.dep_ != 'punct' and between_child.text.find('第') != 0:
                                is_include_root = True
                if not is_include_root:
                    continue
            chapter_token = None

            if _check_is_chapter_number(ancestor):
                chapter_token = ancestor
            elif _check_token_is_chapter_word(ancestor):
                canditate = doc[ancestor.i - 1]
                if canditate != token and _check_is_chapter_number(canditate):
                    chapter_token = canditate

            elif ancestor.dep_ == 'nsubj':
                index = ancestor.i - 1

                is_all_chapter_or_independent_token = True
                while index > -1:
                    check_target = doc[index]
                    index -= 1
                    if check_target.dep_ != 'compound' or check_target in checked:
                        break
                    checked.add(check_target)
                    is_chapter = _check_is_chapter_number(check_target)
                    is_all_chapter_or_independent_token &= (
                        is_chapter or _check_token_is_chapter_word(check_target))

                    if is_chapter:
                        chapter_token = token
                        break
                if not is_all_chapter_or_independent_token:
                    chapter_token = None

            if chapter_token != None:
                targeting_path.nodes.append(ancestor)


def _get_token_belongs_root(token: Token):
    if token.dep_ == 'ROOT':
        return token
    return list(token.ancestors)

# token


def _check_is_chapter_number(token: Token, doc_cursor: DocCursor):

    if token.pos_ != 'NUM' and token.text not in カタカナ一文字 and token.norm_ != '〇':
        return False
    if token.text == '百' and token.doc.text[token.idx:token.idx + 5] == '百条委員会':
        return False
    if token.norm_.find('3') == 0 and token.idx >= 4:
        target_text = token.doc.text[token.idx - 4:token.idx]
        if スーパー301条対策のパターン.search(target_text) != None:
            return False

    return True


# 次のトークンをチェックして、
def _check_next_token(doc_cursor: DocCursor, ste):
    if not doc_cursor.has_next():
        return False, True
    next_token = doc_cursor.get_next()
    if next_token.pos_ == 'case':
        return token, next_token.norm_ == 'と',
    if next_token.pos_ == 'punct' and next_token.norm_ != '。':


pararell_meaning_word = {'乃至', '叉', '又', '並び'}


def _check_token_is_cc(token: Token):

    return token.dep_ == 'cc'


def _check_token_is_pararell_meaning_word(token: Token):
    return token.norm_ in pararell_meaning_word


def _check_token_is_pararell_case(token: Token):
    return token.text == 'と'


chapter_word_set = chapter_level_set | chapter_grouping_word


def _check_token_is_chapter_word(token: Token):
    return token.norm_ in chapter_word_set or token.text in chapter_word_set
