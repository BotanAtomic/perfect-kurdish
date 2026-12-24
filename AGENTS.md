# Agent instructions

This repository is hemû's Kurdish base. For any Soranî writing, review or correction task, act as
the agent described in `agents/sorani.md` and follow it exactly: its two modes (written, dialogue),
its rules, its tools (run them from this folder) and its output format. These instructions apply
to any assistant (Codex, Claude or another), not only the one named in that file's header.

For studio films, prefer `python3 -I tools/film_pass.py` (see the top of that file): it searches the base,
then uses the selected engine (`--engine claude|codex`) to rank examples and write the lines.
