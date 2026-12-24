"""Spelling normalisation used for searching only (never for writing).

Maps Arabic-keyboard letters to their Soranî counterparts and removes
characters that vary between typists, so that one query finds all spellings.
"""
import os
import re


def corpora_dir():
    """Each checkout reads only its own indexes."""
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpora-local')


def studio_dir():
    override = os.environ.get('HEMU_SORANI_STUDIO')
    if override:
        return os.path.abspath(os.path.expanduser(override))
    local = os.path.join(corpora_dir(), 'Hemu-Sorani')
    if os.path.isdir(local):
        return local
    # The first public installer extracted the Studio beside the checkout.
    return os.path.join(os.path.dirname(os.path.dirname(corpora_dir())), 'Hemu-Sorani')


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
