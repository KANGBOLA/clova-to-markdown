# 🎙️ clova-to-markdown

**Convert ClovaNote transcripts to clean, readable Markdown — instantly**

[![GitHub Sponsors](https://img.shields.io/github/sponsors/KANGBOLA?style=flat-square&logo=github&color=EA4AAA)](https://github.com/sponsors/KANGBOLA)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

> 클로바노트 녹취록을 깔끔한 마크다운으로 변환하세요.
> Turn your messy voice transcripts into structured, readable notes.

---

## ✨ Features

- 📝 **TXT & JSON support** — Handles all ClovaNote export formats
- 🧹 **Smart cleanup** — Removes filler words (어, 음, 아...), cleans up speech patterns
- 👥 **Speaker labels** — Preserves speaker identification with timestamps
- 📋 **YAML frontmatter** — Ready for Obsidian, Jekyll, or any Markdown tool
- 📁 **Batch convert** — Process entire folders at once
- 🌏 **Korean-optimized** — Built specifically for Korean speech patterns

---

## 🚀 Quick Start

```bash
pip install clova-to-markdown

# Convert single file
clova2md my-recording.txt

# Convert to specific output
clova2md my-recording.json -o notes/meeting.md

# Batch convert entire folder
clova2md --dir ./clova-exports --output-dir ./markdown
```

---

## 📥 How to Export from ClovaNote

1. Open ClovaNote app
2. Select your recording
3. Tap **Share** → **Export as Text** (텍스트로 내보내기)
4. Save the `.txt` or `.json` file
5. Run `clova2md` on it

---

## 📄 Example

**Input** (ClovaNote export):
```
[00:00] 화자1: 어... 오늘 우리가 음 이야기할 내용은 창업에 대한 거예요
[00:08] 화자1: 그래서 제로투원처럼 진짜 새로운 걸 만드는 게 중요하죠
[00:15] 화자2: 맞아요 어 기존 시장을 그냥 복사하는 건 의미가 없고
```

**Output** (clean Markdown):
```markdown
---
title: "오늘 우리가 이야기할 내용"
date: 2026-02-20
source: ClovaNote
speakers: ["화자1", "화자2"]
tags: ["transcript", "recording"]
---

# 창업 이야기

**화자1** `00:00`
오늘 우리가 이야기할 내용은 창업에 대한 거예요.
제로투원처럼 진짜 새로운 걸 만드는 게 중요하죠.

**화자2** `00:15`
맞아요. 기존 시장을 그냥 복사하는 건 의미가 없고.
```

---

## ⚙️ Options

```
clova2md [input] [options]

Options:
  -o, --output        Output file path
  --dir               Input directory for batch conversion
  --output-dir        Output directory for batch conversion
  --no-clean          Skip filler word removal
  --no-frontmatter    Skip YAML frontmatter
  --language          Language: ko (default) or en
```

---

## 🗺️ Roadmap

- [ ] AI-powered cleanup with Claude (clova2md --ai-clean)
- [ ] Chapter detection and auto-headings
- [ ] Export to DOCX format
- [ ] Web interface
- [ ] Obsidian plugin integration

---

## 💖 Support

This tool is free and open source. If it saves you time:

[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-%E2%9D%A4-EA4AAA?style=for-the-badge&logo=github)](https://github.com/sponsors/KANGBOLA)

---

## 📄 License

MIT — free to use, share, and build upon.
