"""
Automatic Notes Summarizer
===========================
An NLP-based text summarization tool using frequency-based extractive summarization.
Implements tokenization, stopword removal, sentence ranking, and key sentence highlighting.

Author: Mini Project - Python NLP
Libraries: nltk, re, tkinter (built-in)
"""

import re
import math
from collections import Counter


# ─── Step 1: Stopwords (built-in list, no download needed) ───────────────────

STOPWORDS = set([
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she",
    "her", "hers", "herself", "it", "its", "itself", "they", "them", "their",
    "theirs", "themselves", "what", "which", "who", "whom", "this", "that",
    "these", "those", "am", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
    "the", "and", "but", "if", "or", "because", "as", "until", "while", "of",
    "at", "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "when", "where", "why", "how", "all", "both",
    "each", "few", "more", "most", "other", "some", "such", "no", "nor", "not",
    "only", "own", "same", "so", "than", "too", "very", "s", "t", "can",
    "will", "just", "don", "should", "now", "d", "ll", "m", "o", "re", "ve",
    "y", "ain", "aren", "couldn", "didn", "doesn", "hadn", "hasn", "haven",
    "isn", "ma", "mightn", "mustn", "needn", "shan", "shouldn", "wasn",
    "weren", "won", "wouldn", "also", "however", "therefore", "thus",
    "furthermore", "moreover", "although", "though", "even"
])


# ─── Step 2: Text Preprocessing ──────────────────────────────────────────────

def tokenize_sentences(text):
    """Split text into sentences using regex."""
    # Split on '.', '!', '?' followed by space or end of string
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    # Filter out empty or very short sentences
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    return sentences


def tokenize_words(text):
    """Split text into individual words (lowercase, alphabetic only)."""
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    return words


def remove_stopwords(words):
    """Remove stopwords from a list of words."""
    return [word for word in words if word not in STOPWORDS]


def preprocess_text(text):
    """Full preprocessing pipeline: tokenize → lowercase → remove stopwords."""
    words = tokenize_words(text)
    filtered = remove_stopwords(words)
    return filtered


# ─── Step 3: Frequency-Based Sentence Scoring ─────────────────────────────────

def compute_word_frequencies(text):
    """
    Count how often each meaningful word appears in the text.
    Higher frequency = more important word.
    """
    words = preprocess_text(text)
    freq = Counter(words)

    # Normalize frequencies (divide by max frequency)
    max_freq = max(freq.values()) if freq else 1
    normalized = {word: count / max_freq for word, count in freq.items()}
    return normalized


def score_sentences(sentences, word_frequencies):
    """
    Score each sentence based on the sum of its word frequencies.
    Sentences with more important/frequent words get higher scores.
    Longer sentences are penalized slightly using log normalization.
    """
    scores = {}
    for i, sentence in enumerate(sentences):
        words = tokenize_words(sentence)
        filtered = remove_stopwords(words)

        if not filtered:
            scores[i] = 0
            continue

        # Sum of word frequency scores for words in this sentence
        raw_score = sum(word_frequencies.get(word, 0) for word in filtered)

        # Normalize by sentence length to avoid bias toward long sentences
        # log(len) avoids punishing slightly longer sentences too harshly
        length_penalty = math.log(len(filtered) + 1)
        scores[i] = raw_score / length_penalty

    return scores


# ─── Step 4: Summary Generation ───────────────────────────────────────────────

SUMMARY_RATIOS = {
    "short":  0.20,   # ~20% of sentences
    "medium": 0.40,   # ~40% of sentences
    "long":   0.60,   # ~60% of sentences
}


def generate_summary(text, length="medium"):
    """
    Main summarization function.
    Returns a dict with: summary, key_sentences, scores, stats.
    """
    # ── Validation ──
    if not text or not text.strip():
        return {"error": "Input text is empty. Please enter some text."}

    text = text.strip()
    if len(text) < 50:
        return {"error": "Text is too short to summarize. Please enter at least 2-3 sentences."}

    # ── Sentence Tokenization ──
    sentences = tokenize_sentences(text)
    if len(sentences) < 2:
        return {"error": "Could not detect multiple sentences. Make sure your text has proper punctuation (. ! ?)"}

    # ── Word Frequency ──
    word_frequencies = compute_word_frequencies(text)

    # ── Sentence Scoring ──
    sentence_scores = score_sentences(sentences, word_frequencies)

    # ── Select Top Sentences ──
    ratio = SUMMARY_RATIOS.get(length, 0.40)
    num_sentences = max(1, round(len(sentences) * ratio))

    # Sort by score, pick top N, then reorder by original position
    top_indices = sorted(
        sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:num_sentences]
    )

    summary_sentences = [sentences[i] for i in top_indices]
    summary = " ".join(summary_sentences)

    # ── Key Sentences (top 3 by score) ──
    key_indices = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:3]
    key_sentences = [sentences[i] for i in key_indices]

    # ── Statistics ──
    original_word_count = len(tokenize_words(text))
    summary_word_count = len(tokenize_words(summary))
    reduction_pct = round((1 - summary_word_count / original_word_count) * 100, 1)

    return {
        "summary": summary,
        "key_sentences": key_sentences,
        "all_sentences": sentences,
        "sentence_scores": sentence_scores,
        "selected_indices": top_indices,
        "stats": {
            "original_sentences": len(sentences),
            "summary_sentences": len(summary_sentences),
            "original_words": original_word_count,
            "summary_words": summary_word_count,
            "reduction_pct": reduction_pct,
            "top_keywords": [w for w, _ in Counter(preprocess_text(text)).most_common(8)],
        }
    }


# ─── Step 5: Console UI ───────────────────────────────────────────────────────

def print_separator(char="═", width=65):
    print(char * width)


def print_section(title):
    print(f"\n  {'─'*60}")
    print(f"  {title}")
    print(f"  {'─'*60}")


def run_console():
    """Run the summarizer as a console application."""
    print_separator()
    print("     AUTOMATIC NOTES SUMMARIZER")
    print("     NLP-Based Extractive Summarization")
    print_separator()

    while True:
        print("\n  Options:")
        print("  [1] Summarize text")
        print("  [2] Try example text")
        print("  [3] Exit")
        choice = input("\n  Enter choice (1/2/3): ").strip()

        if choice == "3":
            print("\n  Goodbye!\n")
            break

        elif choice == "2":
            text = EXAMPLE_TEXT
            print("\n  [Example text loaded]\n")
        elif choice == "1":
            print("\n  Paste your text below (press Enter twice when done):")
            lines = []
            while True:
                line = input()
                if line == "":
                    if lines:
                        break
                else:
                    lines.append(line)
            text = " ".join(lines)
        else:
            print("  Invalid choice.")
            continue

        print("\n  Summary length? [1] Short  [2] Medium  [3] Long")
        len_choice = input("  Enter (1/2/3): ").strip()
        length_map = {"1": "short", "2": "medium", "3": "long"}
        length = length_map.get(len_choice, "medium")

        result = generate_summary(text, length)

        if "error" in result:
            print(f"\n  ERROR: {result['error']}")
            continue

        print_separator()
        print_section("ORIGINAL TEXT")
        print(f"\n  {text[:500]}{'...' if len(text) > 500 else ''}\n")

        print_section(f"SUMMARY ({length.upper()})")
        print(f"\n  {result['summary']}\n")

        print_section("KEY SENTENCES")
        for i, ks in enumerate(result['key_sentences'], 1):
            print(f"\n  [{i}] {ks}")

        print_section("STATISTICS")
        s = result['stats']
        print(f"\n  Original : {s['original_words']} words, {s['original_sentences']} sentences")
        print(f"  Summary  : {s['summary_words']} words, {s['summary_sentences']} sentences")
        print(f"  Reduced  : {s['reduction_pct']}% shorter")
        print(f"  Keywords : {', '.join(s['top_keywords'])}")
        print_separator()


EXAMPLE_TEXT = """
Machine learning is a branch of artificial intelligence that enables systems to learn 
and improve from experience without being explicitly programmed. It focuses on developing 
computer programs that can access data and use it to learn for themselves. The process 
begins with observations or data, such as examples, direct experience, or instruction. 
Machine learning algorithms build a mathematical model based on sample data, known as 
training data, in order to make predictions or decisions without being explicitly programmed 
to perform the task. Machine learning algorithms are used in a wide variety of applications, 
such as email filtering and computer vision, where it is difficult or unfeasible to develop 
conventional algorithms to perform the needed tasks. Deep learning is part of a broader 
family of machine learning methods based on artificial neural networks with representation 
learning. Learning can be supervised, semi-supervised or unsupervised. Deep learning 
architectures such as deep neural networks, recurrent neural networks, and convolutional 
neural networks have been applied to fields including computer vision, speech recognition, 
natural language processing, and bioinformatics.
""".strip()


if __name__ == "__main__":
    run_console()