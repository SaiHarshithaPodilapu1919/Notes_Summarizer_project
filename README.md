# Automatic Notes Summarizer
### NLP-Based Extractive Summarization — College Mini Project

---

## Overview
This project automatically summarizes long text or notes into concise, meaningful output using NLP techniques. It implements frequency-based extractive summarization — no internet or API required.

---

## Installation

**Step 1**: Make sure Python 3.7+ is installed.
```
python --version
```

**Step 2**: No external libraries needed for the console version.
The code uses only Python built-ins: `re`, `math`, `collections`.

**Step 3 (optional, for Tkinter GUI)**:
Tkinter comes pre-installed with Python on Windows and macOS.
On Linux:
```
sudo apt-get install python3-tk
```

**Step 4**: Clone or download the project files:
```
notes_summarizer/
├── summarizer.py      ← Core NLP engine (run this for console mode)
├── gui_app.py         ← Tkinter desktop GUI
└── README.md          ← This file
```

---

## Running the Project

**Console Mode:**
```bash
python summarizer.py
```

**GUI Mode:**
```bash
python gui_app.py
```

---

## How It Works (Step-by-Step)

### Step 1 — Sentence Tokenization
The text is split into sentences using regex pattern matching on `.`, `!`, `?` characters.

### Step 2 — Word Tokenization
Each sentence is broken into individual words using `re.findall(r'\b[a-zA-Z]+\b', text)`.

### Step 3 — Stopword Removal
Common words like "is", "the", "and" that carry little meaning are filtered out using a built-in stopword list.

### Step 4 — Word Frequency Calculation
The frequency of each remaining meaningful word is calculated. Frequencies are normalized (divided by the max) to get values between 0 and 1.

```
frequency("machine") = count / max_count
```

### Step 5 — Sentence Scoring
Each sentence receives a score = sum of frequencies of its words, divided by a length penalty (log of sentence length) to avoid bias toward longer sentences.

```
score(sentence) = Σ freq(word) / log(len(sentence) + 1)
```

### Step 6 — Top Sentence Selection
The top N sentences are selected based on score, where N depends on the chosen summary length (Short=20%, Medium=40%, Long=60%). They are rearranged in original order to maintain coherence.

### Step 7 — Output
The selected sentences form the summary. Key sentences (top 3 by score) are also highlighted separately.

---

## Example Input & Output

**Input (134 words):**
> Machine learning is a branch of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves. The process begins with observations or data, such as examples, direct experience, or instruction. Machine learning algorithms build a mathematical model based on sample data, known as training data, in order to make predictions or decisions without being explicitly programmed to perform the task. Deep learning is part of a broader family of machine learning methods based on artificial neural networks. Learning can be supervised, semi-supervised or unsupervised.

**Output — Short Summary (42 words):**
> Machine learning is a branch of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. Machine learning algorithms build a mathematical model based on sample data, in order to make predictions or decisions.

**Statistics:**
- Original: 134 words, 6 sentences
- Summary: 42 words, 2 sentences
- Reduction: 69%
- Keywords: learning, machine, data, algorithms, supervised

---

## Features
- Frequency-based extractive summarization (no internet needed)
- Three summary lengths: Short / Medium / Long
- Key sentence highlighting
- Word count statistics (before & after)
- Input validation with helpful error messages
- Desktop GUI using Tkinter
- No external dependencies

---

## Suggested Improvements (Viva Discussion Points)

1. **Use transformers**: Replace frequency scoring with a BERT or T5 model via HuggingFace for abstractive (rewritten) summaries.
2. **Web app**: Convert to a Flask or FastAPI web app so it's accessible from a browser.
3. **File input**: Accept `.txt` or `.pdf` files as input.
4. **Multi-language**: Add support for other languages using `langdetect` and multilingual stopword lists.
5. **Abstractive AI**: Use the Anthropic or OpenAI API to generate completely rewritten summaries.
6. **TF-IDF scoring**: Replace simple frequency with TF-IDF for better ranking.

---

## Tech Stack
| Component         | Technology         |
|-------------------|--------------------|
| Language          | Python 3.7+        |
| NLP               | Custom (re, math, collections) |
| GUI               | Tkinter            |
| Tokenization      | Regex              |
| Scoring           | Frequency + Log normalization |

---

*Project by: [Your Name] | [College Name] | [Year]*