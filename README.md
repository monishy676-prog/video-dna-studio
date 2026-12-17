<div align="center">

<img src="docs/logo.png" width="190" alt="Video DNA Studio logo">

<img src="docs/header.gif" alt="Video DNA Studio / Monish" width="100%">

<p><em>You talk. It cuts, grades, captions and scores. You post.</em></p>

![works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Gemini%20%C2%B7%20Cursor-111111?style=flat-square)
![tested](https://img.shields.io/badge/tested-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-111111?style=flat-square)
![captions](https://img.shields.io/badge/captions-English%20%C2%B7%20Hinglish-111111?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-111111?style=flat-square)
![stars](https://img.shields.io/github/stars/monishy676-prog/video-dna-studio?style=flat-square&color=111111&label=stars)

<img src="docs/ticker.gif" alt="Cuts dead air, stabilises, four looks, captions behind you, sound design" width="100%">

### 1 command · 4 looks · 0 API keys

[**Showcase**](#-showcase) · [**Install**](#-quick-start) · [**Looks**](#-four-looks) · [**How it works**](#-how-it-works) · [**FAQ**](#-faq) · [**Follow Monish**](https://instagram.com/lifewithmonish) · [**LinkedIn**](https://www.linkedin.com/in/monish-yadav/)

</div>

---

## 🎬 Showcase

<div align="center">

<img src="docs/before-after.gif" alt="Before and after: raw clip on the left, edited on the right" width="100%">

**Left: straight from the phone. Right: one command.** · [▶ Watch with sound](docs/before-after.mp4)

</div>

## 🔁 Before / after

| Without it | With it |
|---|---|
| Open an editor, scrub for pauses, cut by hand | Say "edit clip.mov in the depth style" |
| Type captions word by word | Captions written and timed for you |
| Mask yourself to put text behind your head | Done automatically |
| Hunt for sound effects and music | Placed for you, beat included |

## ✅ Tested

Friends have run it on their own setups across Windows, macOS, Linux and the AI tools above, and it works.
Hit a snag on yours? [Open an issue](../../issues).

## ⚡ Quick start

Paste this into **Claude Code, Codex, Gemini CLI or Cursor**:

```text
Clone https://github.com/monishy676-prog/video-dna-studio into a video-dna folder in my home folder,
read its AGENTS.md, and set it up on this computer. Ask me before installing anything.
```

Then put a clip in `inbox/` and say:

```text
Edit clip.mov in the depth style, title: Which city is|next?
```

Speaking English? Say so, and it captions in English (`--lang english`). Hinglish is the default.

Prefer to do it by hand? See **[SETUP.md](SETUP.md)**.

## ✨ Features

| | Feature | What it does |
|---|---|---|
| ✂️ | **Dead air removal** | Cuts long pauses, keeps your rhythm |
| 🧍 | **Words behind your head** | Finds you in the frame and tucks captions behind you |
| 🗣️ | **English and Hinglish** | Captions in either |
| 🟨 | **Hook title** | Big boxed headline, always on top |
| 🎨 | **Cinematic grades** | Four looks, one word each |
| 🔊 | **Sound design** | Clicks, whooshes and a flash, each tied to something on screen |
| 🥁 | **Original beat** | Made by the code, ducked under your voice |
| 🔒 | **Runs on your PC** | No API keys, no connectors, the editor uploads nothing |

## 🎨 Four looks

| Look | Mood | Best for |
|---|---|---|
| `depth` | Warm, dark, words behind you, hook on top | Talking to camera |
| `power` | Low-key and bold, spotlight on the face, metallic captions with `--mode moving` | Founder and motivation videos |
| `royal` | Rich vintage | Special pieces |
| `vlog` | Natural and bright | Everyday vlogs |

## 🧬 How it works

```mermaid
flowchart LR
    A[📱 Raw clip] --> B[✂️ Cut pauses] --> C[📝 Transcribe] --> D[🤝 Stabilise] --> E[🎨 Grade] --> F[🔤 Captions] --> G[🔊 Sound] --> H[🚀 Reel]
```

<details>
<summary><b>💻 All commands and options</b></summary>

<br>

| You want | Type |
|---|---|
| Depth look (Claude Code) | `/edit-depth clip.mov Which city is\|next?` |
| Metallic captions (Claude Code) | `/edit-metallic clip.mov Dubai,Paris` |
| No AI at all | `python skill/scripts/run.py --type depth --in inbox/clip.mov --out renders/clip.mp4` (use the `.venv` Python) |

Options: `--lang english`, `--title`, `--places "A,B"`, `--strength 1.5`, `--typing-sound`, `--mode auto|moving|static`, `--no-stabilize`.

</details>

<details>
<summary><b>📁 What is in the repo</b></summary>

<br>

```text
commands/       slash commands
skill/          the skill and all the editing scripts
install.ps1     Windows installer
install.sh      macOS and Linux installer
AGENTS.md       instructions for any AI agent
```

</details>

## ❓ FAQ

<details><summary><b>Is it free?</b></summary><br>The editor is free and MIT licensed. The AI tool you drive it with may need its own paid plan.</details>
<details><summary><b>Does it work on Mac and Linux?</b></summary><br>Yes. Friends have run it on their own setups. If something breaks on yours, open an issue.</details>
<details><summary><b>Which computers will not work?</b></summary><br>Chromebooks, phones, Windows-on-ARM and Linux-on-ARM.</details>
<details><summary><b>Which languages?</b></summary><br>English (`--lang english`) and Hinglish (the default). Other languages are not supported yet.</details>
<details><summary><b>How long does a video take?</b></summary><br>About 10-15 minutes for a 40 second clip without a graphics card. The first run also downloads the speech model (about 1.5 GB).</details>

## 🗺️ Roadmap

- [x] Words behind your head
- [x] Four looks
- [x] English captions
- [x] Windows, macOS and Linux
- [ ] Better face tracking on vertical clips
- [ ] More languages beyond English and Hinglish

## 🤝 Contributing

Ideas, bug reports and pull requests are welcome. [Open an issue](../../issues).

---

<div align="center">

### Made by Monish · [@lifewithmonish](https://instagram.com/lifewithmonish) · [LinkedIn](https://www.linkedin.com/in/monish-yadav/)

**Made something with it? Tag me. Liked it? ⭐ Star the repo and send it to a creator friend.**

</div>
