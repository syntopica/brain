"""A question reduced to the words a search would use."""

import re
import unicodedata

from stop_words import STOP_WORDS

WORD = re.compile(r"[^\W_](?:[\w.-]*[^\W_])?")


def query_terms(question: str) -> list[str]:
    """Lowercased word tokens, function words dropped, duplicates kept.

    Dots and hyphens survive inside a token because half the things this wiki
    is asked about are spelled that way - `example.pe`, `capture-archive`,
    `modelo 303`. Splitting on them would turn one distinctive term into two
    common ones, which is the failure a stemmer usually introduces and this
    baseline has no need to introduce. At the end of a word they are the
    sentence's punctuation, and `portal.` matched no page that says `portal`.

    Letters are Unicode letters: an ASCII class cut a word at each accent, so a
    short word vanished and the pieces of a longer one matched every page. The
    composed form is taken first because a combining mark is not a letter;
    `load_pages` composes the pages the same way.

    shortcut: a script whose vowels stay combining marks when composed
    (Devanagari, Thai) is still cut at them; upgrade when a wiki is written in one.
    """
    words = WORD.findall(unicodedata.normalize("NFC", question).lower())
    return [word for word in words if word not in STOP_WORDS and len(word) > 1]
