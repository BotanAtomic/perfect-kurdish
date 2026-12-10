"""Spelling normalisation used for searching only (never for writing).

Maps Arabic-keyboard letters to their Soranî counterparts and removes
characters that vary between typists, so that one query finds all spellings.
"""
import os
import re


def corpora_dir():
    """corpora-local/ next to this repository (git-ignored), else the main checkout's."""
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpora-local')
    return here if os.path.isdir(here) else os.path.expanduser('~/dev/perfect-kurdish/corpora-local')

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
