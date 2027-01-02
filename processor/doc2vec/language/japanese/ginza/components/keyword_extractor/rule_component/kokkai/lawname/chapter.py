
from collections import defaultdict
from operator import is_, le
from pydoc import doc
import re
from sqlite3 import connect
import token
from turtle import mode, position
from typing import DefaultDict, Dict, Iterator, List, Optional, Set, Tuple, Union, Any
from xml.etree.ElementInclude import include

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
章の区分と数値の変換表 = {chapter_level_word[i]: i for i in range(len(chapter_level_word))}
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
    include_root: Optional[Token]

    def __init__(self, linked_path: Optional[TokenPathNodes] = None) -> None:
        self.linked_path = linked_path
        self.is_swap_tail = False
        self.include_root = None
        super().__init__()


def extract_chapter_expressions(doc: Doc, law_dto_list: LawDTOList, model_name):
    pass


def get_chapter_numbers(doc: Doc):
    token_path_list = []

    checked = set()

    is_parallel_forward = False

    root_to_path_map: DefaultDict[Token, Set[Token]] = defaultdict(set)
    token_path_list = []

    targeting_path: Optional[TokenPath] = None
    root: Optional[Token] = None
    just_right_root: Optional[Token] = None
    skip_count = 0
    just_right_root_include_path = None
    paralell_expressions_set: Set[Token] = set
    for token in doc:

        if token.dep_ == 'ROOT':
            is_parallel = False
            just_right_root = root

            just_right_root_include_path = None

            targeting_path = None
            root = None

            continue
        if root == None and token.head != just_right_root:
            root = _get_token_belongs_root(token)
        if skip_count > 0:
            skip_count -= 1
            continue
        if token in checked:
            continue
        chapter_number_token = None

        skip_count, is_chapter, is_parallel_forward, is_reversible = _check_is_chapter_number(
            token)
        if not is_chapter:
            skip_count, is_parallel_before = _check_paralell_in_loop(
                token)
            if is_parallel_before:
                paralell_expressions_set.add(token)

            continue

        chapter_number_token = token

        if targeting_path == None:
            targeting_path = TokenPath()

        else:

            targeting_path = TokenPath(linked_path=targeting_path)
        is_exist_children = False
        for child in token.children:
            is_exist_children = True
            if child in paralell_expressions_set:
                targeting_path.is_swap_tail = True
        if not is_exist_children and not chapter_number_token.is_sent_end:
            for child in token.doc[token.i + 1].children:

                if child in paralell_expressions_set:
                    targeting_path.is_swap_tail = True

        token_path_list.append(targeting_path)

        if is_parallel_forward:
            paralell_expressions_set.add(chapter_number_token)
            check_count = 0
            while check_count < skip_count:
                check_count += 1
                paralell_expressions_set.add(token.doc[token.i + check_count])

            continue

        """
        こんな感じの処理をrootを含むかどうか決定したあとに書く
        if just_right_root_include_path != None and   just_right_root_include_path.include_node != None just_right_root_include_path.root == targeting_path.include_root
            just_right_root_include_path.nodes.pop()
            just_right_root_include_path_is_reversible = False
            just_right_root_include_path = targeting_path
            

            
        """

        right_before_root: Optional[Token] = None
        root: Optional[Token] = None
        is_include_root = False

        for ancestor in token.ancestors:
            checked.add(ancestor)
            if ancestor.pos_ == 'PRON':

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
            chapter_number_token = None

            if _check_is_chapter_number(ancestor):
                chapter_number_token = ancestor
            elif _check_token_is_chapter_word(ancestor):
                canditate = doc[ancestor.i - 1]
                if canditate != token and _check_is_chapter_number(canditate):
                    chapter_number_token = canditate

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
                        chapter_number_token = token
                        break
                if not is_all_chapter_or_independent_token:
                    chapter_number_token = None

            if chapter_number_token != None:
                targeting_path.nodes.append(ancestor)


def _get_token_belongs_root(token: Token):
    if token.dep_ == 'ROOT':
        return token
    return list(token.ancestors)


type SKIP_COUNT = int
type IS_CHAPTER_NUMBER = bool
type IS_PARALELL_FORWARD = bool
type IS_REVERSIBLE = bool

漢数字一桁 = {'一', '二', '三', '四', '五', '六', '七', '八', '九'}
ゼロである可能性のある文字 = {'零', '〇', '○'}  # 　○(記号の丸)はOCR読み取りエラー対策


# docからのループ中に見つかったtokenに対して、条文の番号かどうかチェックする。
# チェックの際には回数や日時などの条文番号以外を排除するため、一定量先読みする必要がある。そのため、先読みの際の判定結果も一度に返す
# 返り値は先読みしたトークン数、条文の番号であるか、並行表現であるか、倒置表現かのフラグ


def _check_is_chapter_number(token: Token) -> Tuple[SKIP_COUNT, IS_CHAPTER_NUMBER, IS_PARALELL_FORWARD, IS_REVERSIBLE]:
    skip_count = 0
    if token.pos == 'PROPN':
        if token.norm_[-1] != '条' or token.norm_[:-1] not in 漢数字一桁:
            return skip_count, False, False, False

    if token.pos_ != 'NUM' and token.text not in カタカナ一文字:
        return skip_count, False, False, False
    if token.text == '百' and token.doc.text[token.idx:token.idx + 5] == '百条委員会':
        return skip_count, False, False,
    if token.norm_.find('3') == 0 and token.idx > 3:

        target_text = token.doc.text[token.idx - 4:token.idx]
        if スーパー301条対策のパターン.search(target_text) != None:

            return skip_count, False, False, False

    if token.is_sent_end == True:
        return skip_count, True, False, False

    skip_count = 1
    next_token = token.doc[token.i + skip_count]

    with (next_token.pos_ == 'NUM' or next_token.norm_ in ゼロである可能性のある文字) and next_token.is_sent_end == False:
        skip_count += 1
        next_token = token.doc[token.i + skip_count]
    is_chapter_level_word_continued = False
    if next_token.norm_ in chapter_level_set:
        skip_count += 1

        next_token = token.doc[token.i + skip_count]
        is_chapter_level_word_continued = True

    if _check_token_is_pararell_meaning_word(token=next_token):
        return skip_count, True, True, False

    if next_token.dep_ == 'case':
        return skip_count, True, _check_token_is_pararell_case(token), next_token.norm_ == 'の'
    if next_token.dep_ == 'punct' and next_token.norm_ != '。':
        return skip_count, True, True, False
    #
    if next_token.pos_ == 'PRON':
        skip_count -= 1
    return skip_count, is_chapter_level_word_continued, False, False


# ループ中での並列表現の発見


type IS_PARALELL_BEFORE = bool


def _check_paralell_in_loop(token: Token) -> Tuple[SKIP_COUNT, IS_PARALELL_BEFORE]:

    if token.pos_ != 'PRON':

        is_paralell_before = _check_token_is_pararell_meaning_word(
            token) or _check_token_is_cc

        return 0, is_paralell_before
    if token.is_sent_end:
        return 0, False
    next_token = token.doc[token.i + 1]
    if _check_token_is_cc(next_token) or _check_token_is_pararell_meaning_word(next):
        return 1, True
    return 1, False


pararell_meaning_word = {'乃至', '叉', '又', '並び', '或い', '復', '複'}  # 　複はOCRの誤検知対策


def _check_token_is_cc(token: Token):

    return token.dep_ == 'cc'


def _check_token_is_pararell_meaning_word(token: Token):
    return token.norm_ in pararell_meaning_word


def _check_token_is_pararell_case(token: Token):
    return token.text == 'と'


chapter_word_set = chapter_level_set | chapter_grouping_word


def _check_token_is_chapter_word(token: Token):
    return token.norm_ in chapter_word_set or token.text in chapter_word_set
