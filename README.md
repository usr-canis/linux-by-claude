# Linux by Claude

For anyone who uses Linux and wants to understand what it is doing underneath: 21 daily lessons, from the shell to cgroups, each about an hour of reading plus a hands-on lab.

Each lesson is a standalone HTML page. Lab progress is saved in your browser. Fonts load from Google Fonts, and system fonts are used when you are offline.

**Live site:** https://usr-canis.github.io/linux-by-claude/

## Lessons

- [Day 1: The Shell](linux-lessons/day01-shell.html)
- [Day 2: The Filesystem](linux-lessons/day02-filesystem.html)
- [Day 3: Permissions](linux-lessons/day03-permissions.html)
- [Day 4: Processes](linux-lessons/day04-processes.html)
- [Day 5: Signals](linux-lessons/day05-signals.html)
- [Day 6: System Calls](linux-lessons/day06-syscalls.html)
- [Day 7: CPU Scheduling](linux-lessons/day07-scheduling.html)
- [Day 8: Boot](linux-lessons/day08-boot.html)
- [Day 9: systemd](linux-lessons/day09-systemd.html)
- [Day 10: The Storage Stack](linux-lessons/day10-storage.html)
- [Day 11: Filesystems](linux-lessons/day11-filesystems.html)
- [Day 12: The I/O Path](linux-lessons/day12-io-path.html)
- [Day 13: Packages and Libraries](linux-lessons/day13-packages.html)
- [Day 14: Building Software](linux-lessons/day14-building.html)
- [Day 15: Networking 1](linux-lessons/day15-networking.html)
- [Day 16: Networking 2](linux-lessons/day16-networking2.html)
- [Day 17: SSH, TLS, tcpdump](linux-lessons/day17-ssh-tls.html)
- [Day 18: Modules and udev](linux-lessons/day18-modules-udev.html)
- [Day 19: IPC](linux-lessons/day19-ipc.html)
- [Day 20: Namespaces](linux-lessons/day20-namespaces.html)
- [Day 21: cgroups v2](linux-lessons/day21-cgroups.html)

## Contents

- `linux-lessons/`: the lesson pages, `curriculum.md`, and the `index.html` site index
- `linux-assistant/`: `build_index.py` and `ask.py`, a small tool that answers questions from your offline docs
- `.github/workflows/pages.yml`: deploys `linux-lessons/` to GitHub Pages on every push to `main`
- `tests/`: checks for the lesson pages and the assistant

## Offline assistant

`ask.py` searches documentation on your own machine and answers with a local model. You need Python 3, NumPy and [Ollama](https://ollama.com).

```bash
pip install numpy
ollama pull nomic-embed-text
ollama pull qwen3.5:4b
python3 linux-assistant/build_index.py man
python3 linux-assistant/ask.py "how do I mount a USB drive"
```

`build_index.py` accepts any of these sources, or uses all of them if you name none:

| Source | Reads |
| --- | --- |
| `man` | man pages in `/usr/share/man` |
| `tldr` | a copy of [tldr-pages](https://github.com/tldr-pages/tldr) in `~/linux-assistant/docs/tldr` |
| `archwiki` | HTML pages in `~/linux-assistant/docs/arch-wiki/html/en` |
| `notes` | your `.md` and `.txt` files in `~/linux-assistant/docs/notes` |

Set `ASK_MODEL` to use a different chat model. Answers can be wrong, so check commands before you run them.

## Test

```bash
python3 -m unittest discover tests
```

The assistant test needs NumPy and is skipped without it. It uses a stand-in for Ollama, so no model is needed.
