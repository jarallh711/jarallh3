# SolHelper / SolitaireBot 0.8.11 source candidate

See [README_AR.md](README_AR.md) for the full Arabic setup, scope, build requirements, GitHub upload instructions, and validation limitations.

This repository contains reviewed Smali patch fragments, integration scripts, offline tests, and user-provided reference screenshots. It does **not** include the original APK, signing keys, or a complete Android Studio Kotlin/Gradle project.

## Experimental screenshot vision prototype

Install `python -m pip install -r requirements-vision.txt`, then run:

```bash
python vision/board_detector.py docs/reference-screenshots/screen-01.jpg --output out-board.json
```

This baseline detects bright card-face regions, groups them heuristically, and exports pixel and normalized coordinates. It does **not** recognize ranks or suits and does not reliably count face-down cards. Do not drive automatic moves from its output until a manually labelled evaluation set establishes accuracy.

Run checks with `python -m unittest discover -s tests -v` after installing the requirements.

## Card recognition prototype / نموذج التعرف على البطاقات

Run:
```bash
python -m pip install -r requirements-vision.txt
python vision/card_recognizer.py docs/reference-screenshots/screen-01.jpg --output out/cards.json
python -m unittest discover -s tests -v
```

This stage reads candidate card regions and attempts rank OCR if Tesseract is installed.
Suit output is deliberately limited to red/black family; exact heart/diamond/spade/club
classification is not implemented. All candidates are marked `needs_review`. Do not
connect this prototype to automatic tapping until it passes a manually labelled test set.
On Ubuntu, install the OCR engine with `sudo apt-get install tesseract-ocr`.

## Klondike Game State Engine

The new `solver/game_state.py` module validates a structured Klondike state and
generates conservative legal moves (tableau sequences, foundation moves, waste moves,
stock draw and waste recycle). Tableau columns are ordered bottom-to-top. Hidden cards
must be represented explicitly with `face_up: false`. It does not infer unknown cards,
search for a winning solution, or control the Android screen.

Example:
```bash
python solver/game_state.py docs/sample-state.json
python -m unittest discover -s tests -v
```

Important: this is a rule/state layer, not yet an autonomous solver. The screenshot
recognizer must first produce a manually verified state JSON. Stock draw order should
be calibrated against the target game's exact draw/recycle behavior.


## Pipeline: screenshot -> state -> winning-sequence search

```bash
python -m pip install -r requirements-vision.txt
python solver/solve_screenshot.py docs/reference-screenshots/screen-05.jpg --allow-review
python solver/search.py docs/sample-state.json        # fully known state -> full solution
python -m unittest discover -s tests -v               # 31 tests
python scripts/build_glyph_templates.py               # rebuild vision/templates.npz from docs/labels
python scripts/make_icon.py                           # needs Pillow (requirements-dev.txt)
```

Layout: `vision/` (reader, glyph templates), `solver/` (game_state, bridge, search, executor_support,
android_api), `android/` (Gradle + Kotlin module, icon; unbuilt), `docs/labels/` (manual labels).
See README_AR.md for measured accuracy and known limits. The Android CI is intentionally not enabled
because that module has not been built yet.
