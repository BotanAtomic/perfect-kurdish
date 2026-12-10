"""Spelling normalisation used for searching only (never for writing).

Maps Arabic-keyboard letters to their Soranî counterparts and removes
characters that vary between typists, so that one query finds all spellings.
"""
import re

_MAP = str.maketrans({
    'ك': 'ک', 'ي': 'ی', 'ى': 'ی', 'ھ': 'ه', 'ة': 'ە',
    '‌': '', '‍': '', 'ـ': '',  # ZWNJ, ZWJ, tatweel
})
_HEH_ZWNJ = re.compile('ه‌')
_MARKS = re.compile('[ً-ٰٟ]')


def norm(s):
    s = _HEH_ZWNJ.sub('ە', s or '')
    s = s.translate(_MAP)
    s = _MARKS.sub('', s)
    return s
