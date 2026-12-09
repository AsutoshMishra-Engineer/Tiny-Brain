# Tests for the rapidfuzz typo rescue in src/knowledge.py.
# Tests that need rapidfuzz are skipped when it is not installed; the rest check that the knowledge
# base behaves the same either way and never false-matches unrelated questions.
from pathlib import Path

import pytest

import src.knowledge as knowledge
from src.knowledge import KnowledgeBase

kb = KnowledgeBase.from_directory(Path("data/corpus"))

needs_rapidfuzz = pytest.mark.skipif(not knowledge.HAVE_RAPIDFUZZ, reason="rapidfuzz is not installed")


@pytest.fixture
def without_rapidfuzz(monkeypatch):
    monkeypatch.setattr(knowledge, "HAVE_RAPIDFUZZ", False)


# ---------------------------------------------------------------- typos that must reach the right answer

TYPOS = [
    ("binary serch", "What is binary search?"),
    ("what is eigenvaleu", "What is an eigenvalue?"),
    ("pythn list", "What is a list in Python?"),
    ("what is recurssion", "What is recursion?"),
    ("what is a binery search tree", "What is a binary search tree?"),
    ("what is inheritence", "What is inheritance?"),
    ("explain dockr", "What is Docker?"),
]

# These are only rescued by the rapidfuzz step (plain TF-IDF and single-edit correction miss them).
FUZZY_ONLY = [
    ("waht is binary search", "What is binary search?"),
    ("what is machine lerning", "What is machine learning?"),
    ("what is a primary kye", "What is a primary key?"),
    ("what is a hash tabel", "What is a hash table?"),
    ("what is polymorfism", "What is polymorphism?"),
]


@pytest.mark.parametrize("query,expected", TYPOS)
def test_common_typos_match(query, expected):
    m = kb.find(query)
    assert m is not None and m.question == expected


@needs_rapidfuzz
@pytest.mark.parametrize("query,expected", FUZZY_ONLY)
def test_rapidfuzz_rescues_harder_typos(query, expected):
    m = kb.find(query)
    assert m is not None and m.question == expected


@needs_rapidfuzz
@pytest.mark.parametrize("query,_", FUZZY_ONLY)
def test_rescue_really_comes_from_rapidfuzz(query, _, without_rapidfuzz):
    assert kb.find(query) is None


def test_kirchoff_typo_reaches_the_theory_answer():
    # Kirchhoff's laws live in the theory explainer, which already accepts "kirchoff".
    from src.theory import detect_theory_topic
    assert detect_theory_topic("kirchoff law") == "kirchhoff_laws"


# ---------------------------------------------------------------- no false matches

UNRELATED = ["how do I bake a cake", "who won the football world cup", "blorp zingle frab",
             "what is quantum gravity", "what is the weather today", "tell me a joke about cats",
             "how tall is mount everest", "best pizza near me", "what is love", "how do i become rich",
             "explain how to knit a wool sweater", "sing me a song", "what is grammar", "what is a cat"]


@pytest.mark.parametrize("query", UNRELATED)
def test_unrelated_questions_do_not_match(query):
    assert kb.find(query) is None


@pytest.mark.parametrize("query", ["write a pythn function for fibonaci", "implement a hash tabel in rust",
                                   "generate code for a binry tree"])
def test_code_requests_are_not_fuzzy_matched(query):
    # Code-writing requests go to the code synthesizer, never to a fuzzy curated match.
    assert kb._fuzzy_find(query, query) is None


@pytest.mark.parametrize("query", ["yes", "thnks", "byee", "hmm", "ok ok", "lol"])
def test_short_conversational_words_are_not_fuzzy_matched(query):
    assert kb._fuzzy_find(query, query) is None


def test_language_compatibility_still_applies():
    # A fuzzy hit must not answer a question about one language with another language's answer.
    m = kb.find("binary serch in java")
    assert m is None or "Python" not in m.question


# ---------------------------------------------------------------- safe without rapidfuzz

def test_knowledge_base_works_without_rapidfuzz(without_rapidfuzz):
    assert kb._fuzzy_find("waht is binary search", "waht is binary search") is None
    assert kb.find("What is binary search?").question == "What is binary search?"
    assert kb.find("binary serch").question == "What is binary search?"  # single-edit correction still works


def test_exact_and_clean_questions_are_unchanged():
    for q in ["What is Docker?", "What is recursion?", "hello", "What is the capital of Brazil?"]:
        assert kb.find(q).question.lower().rstrip("?") == q.lower().rstrip("?")


# ---------------------------------------------------------------- every curated question finds itself

def test_every_corpus_question_matches_its_own_answer():
    # Guards against compound-word collisions: code such as "c.lock" once turned "clock" into
    # "c lock" and broke "What is a Lamport clock?".
    from src.knowledge import normalize_query
    misses = [(p.source, p.question) for p in kb.pairs
              if (m := kb.find(p.question)) is None or normalize_query(m.question) != normalize_query(p.question)]
    assert misses == []


@pytest.mark.parametrize("query,expected", [
    ("what is a lamport clock", "What is a Lamport clock?"),
    ("clock speed", "What does CPU clock speed mean?"),
    ("max product subarray", "How do you find the maximum product subarray?"),
    ("what is semisupervised learning", "What is semi-supervised learning?"),  # joined compounds still expand
    ("what is tcpip", "What is the TCP/IP model?"),
])
def test_plain_words_are_not_split_as_compounds(query, expected):
    assert kb.find(query).question == expected
