
from collections import defaultdict
from operator import is_, le
from pydoc import doc
import re
from turtle import mode
from typing import Iterator, List, Optional, Set, Tuple, Union, Any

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


def extract_chapter_expressions(doc: Doc, law_dto_list: LawDTOList, model_name):
    pass


def get_chapter_numbers(doc: Doc):
    token_paths = []

    checked = set()
    link_map = defaultdict(set)
    token_path_id = -1
    # tokenからancestorを辿ってパス生成
    # 番号またはイロハを表すトークンを取得してパスを表現
    # 辿っている最中に並列語や指示代名詞(の以外のこそあど)あったら並列化(そのまま分岐)
    # ループ中に並列語や指示代名詞(の以外のこそあど)があったら並列化(伸びている先を付け替える)
    # ルートに開始地点が一番近いパスを選び

    for token in doc:

        if token in checked:
            continue

        # ここにこそあど分岐チェック

        if not _check_is_chapter(token):
            continue

        token_path = TokenPath()
        token_paths.append(TokenPath)
        token_path_id += 1

        for ancestor in token.ancestors:
            checked.add(ancestor)
            chapter_count = None

            if _check_is_chapter(ancestor):
                chapter_count = ancestor
            elif _check_token_is_chapter_word(ancestor):
                canditate = doc[ancestor.i - 1]
                if canditate != token and _check_is_chapter(canditate):
                    chapter_count = canditate
            elif ancestor.dep_ == 'nsubj':
                index = ancestor.i - 1
                while index > -1:
                    check_target = doc[index]
                    index -= 1
                    if check_target.dep_ != 'compound':
                        break
                    if _check_is_chapter(check_target):
                        chapter_count = token
                # ここで並行チェック

            if chapter_count != None:
                token_path.path.append(ancestor)
                link_map[ancestor].add(token_path_id)

    # token_pathsのジャンプチェック実装


def _check_is_chapter(token: Token):
    if token.pos_ != 'NUM' and token.text not in カタカナ一文字:
        return False
    if token.text == '百' and token.doc.text[token.idx:token.idx + 5] == '百条委員会':
        return False
    if token.norm_.find('3') == 0 and token.idx >= 4:
        target_text = token.doc.text[token.idx - 4:token.idx]
        if スーパー301条対策のパターン.search(target_text) != None:
            return False

    return True


"""
これ	ここ	こちら（こっち）		この	こう	こんな
それ	其れ	其処	そちら　そっち	其の	そう	そんな
ア系列	あれ	あそこ	あちら　あっち	あなた	あやつ（あいつ）	あの	ああ	あんな
ド系列	どれ	どこ	どちら　どっち）	どなた	どやつ（どいつ）	どの	どう	どんな
カ系列	かれ	かしこ		かなた	かやつ（きゃつ）	かの
"""

pararell_meaning_word = {'複', '乃至', 'と', '叉', '又'}


def _check_token_is_cc(token: Token):
    return token.dep_ == 'cc' or token.norm_ in pararell_meaning_word


chapter_word_set = chapter_level_set | chapter_grouping_word


def _check_token_is_chapter_word(token: Token):
    return token.norm_ in chapter_word_set or token.text in chapter_word_set


class TokenPath:
    path: List[Token]

    def __init__(self) -> None:
        self.path = []
