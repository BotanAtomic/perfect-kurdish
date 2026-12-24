#!/usr/bin/env python3
"""Fetch one optional corpus for local use. Read corpora/EXTRA.md first."""
import argparse
import hashlib
import re
import shutil
import struct
import tarfile
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

LOCAL = Path(__file__).resolve().parents[1] / 'corpora-local'
ASO = 'AsoSoft Text Corpus- Version 1.0 (2018-12-10)'
SOURCES = {
    'pewan': (
        'klpp/pewan/b46482c19322c183d8ef0747d909d7229db0a7af',
        ['Pewan.zip'], 102515495,
        '9e070d43f607086f94e7eb38850f428f8a88b574de1aa142c32946ae332e0d3a'),
    'asosoft': (
        'AsoSoft/AsoSoft-Text-Corpus/1b8f94ee57740208e3b1deb9cfa8bcca11500102',
        [f'AsoSoft Text Corpus Large Version/{ASO}.{ext}'
         for ext in [f'z{i:02}' for i in range(1, 9)] + ['zip']], 169171930,
        '38b538726666ad51a561acd43d3b1ff9042fe6acdd93db23c1ca914ce7b632eb'),
    'awta': (
        'mihemmed/Kurdish-Machine-Translation-Project-KMTP-/fbebc70092ede95b2801415617c858e4c9f7db8a',
        ['Awata-English-Kurdish-Corpus-100000sentences.tar.xz'], 3398596,
        'd24f9194fa85af66e2d9444af36be482edd400c257425042039e78854924db51'),
}


def download(source, path):
    repo, files, size, expected = SOURCES[source]
    digest = hashlib.sha256()
    with path.open('xb') as out:
        for name in files:
            print(f'Downloading {name}', flush=True)
            url = f'https://raw.githubusercontent.com/{repo}/{quote(name)}'
            with urlopen(url, timeout=90) as response:
                while chunk := response.read(1024 * 1024):
                    if out.tell() + len(chunk) > size:
                        raise SystemExit('Download exceeds expected size')
                    digest.update(chunk)
                    out.write(chunk)
        if out.tell() != size or digest.hexdigest() != expected:
            raise SystemExit('Download failed size or SHA-256 verification')


def copy(stream, path):
    with stream, path.open('xb') as out:
        shutil.copyfileobj(stream, out)


def unpack(source, path, dest):
    if source == 'awta':
        with tarfile.open(path, 'r:xz') as archive:
            for name in ('100000_samples_en.txt', '100000_samples_ku.txt'):
                copy(archive.extractfile(name), dest / name)
    elif source == 'asosoft':
        # This verified ZIP has one file starting on disk 0 and a 22-byte end record.
        # After concatenation, point its directory at the full archive on one disk.
        with path.open('r+b') as f:
            end = f.seek(-22, 2)
            f.seek(end + 4)
            f.write(bytes(4))  # current disk and directory disk
            f.seek(end + 12)
            directory_size, = struct.unpack('<I', f.read(4))
            f.write(struct.pack('<I', end - directory_size))
        (dest / 'text').mkdir()
        with zipfile.ZipFile(path) as archive:
            copy(archive.open(ASO + '.txt'), dest / 'text/asosoft.txt')
    else:
        inner = path.with_name('Sorani.zip')
        with zipfile.ZipFile(path) as archive:
            copy(archive.open('Pewan/Corpora/Sorani.zip'), inner)
        docs = dest / 'Pewan/Corpora/docs'
        docs.mkdir(parents=True)
        with zipfile.ZipFile(inner) as archive:
            for name in archive.namelist():
                if re.fullmatch(r'docs/[0-9]+\.txt', name):
                    copy(archive.open(name), docs / Path(name).name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('source', choices=SOURCES)
    parser.add_argument('--permission', action='store_true', required=True,
                        help='Confirm you have permission to use this source')
    source = parser.parse_args().source
    date = '2026-12-12' if source == 'awta' else '2026-12-11'
    dest = LOCAL / f'downloads-{date}' / source
    if dest.exists() or dest.is_symlink():
        raise SystemExit(f'Refusing to overwrite {dest}')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        path = Path(tmp) / 'archive'
        download(source, path)
        print(f'Verified {source}. Extracting files…', flush=True)
        staged = Path(tmp) / source
        staged.mkdir(mode=0o700)
        unpack(source, path, staged)
        staged.rename(dest)
    print(f'Extracted to {dest}. Indexes are unchanged.')


if __name__ == '__main__':
    main()
