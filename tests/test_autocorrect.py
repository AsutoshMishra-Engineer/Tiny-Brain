# Tests for src/autocorrect.py: curated and fuzzy fixes, protected Indian names and countries,
# untouched spans (URLs, code, quotes, identifiers, maths) and the engine wiring.
from pathlib import Path

import pytest

from src.autocorrect import (
    COMMON_TYPOS,
    CORE_VOCAB,
    PROTECTED_WORDS,
    autocorrect_query,
    build_vocab,
)
from src.knowledge import KnowledgeBase

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def kb_vocab():
    kb = KnowledgeBase.from_directory(ROOT / "data" / "corpus")
    return build_vocab([p.question for p in kb.pairs] + [p.answer for p in kb.pairs])


# ---------------------------------------------------------------- curated typo list

@pytest.mark.parametrize("raw,expected", [
    ("what is adhar card", "what is aadhaar card"),
    ("capital of gujrat", "capital of gujarat"),
    ("maharastra cm", "maharashtra cm"),
    ("best colleges in bengluru", "best colleges in bengaluru"),
    ("best colleges in banglore", "best colleges in bengaluru"),
    ("how to caluclate interest", "how to calculate interest"),
    ("explian recursion", "explain recursion"),
    ("pythn list comprehension", "python list comprehension"),
    ("javascrpt closures", "javascript closures"),
    ("what is an algrithm", "what is an algorithm"),
    ("explain the constituton of india", "explain the constitution of india"),
    ("what is artifical intlligence", "what is artificial intelligence"),
    ("what is the goverment of odissa", "what is the government of odisha"),
])
def test_curated_typos(raw, expected):
    assert autocorrect_query(raw) == (expected, True)


def test_capitalisation_and_punctuation_are_preserved():
    assert autocorrect_query("Explian recursion in Pythn?") == ("Explain recursion in Python?", True)
    assert autocorrect_query("WHAT IS ADHAR!") == ("WHAT IS AADHAAR!", True)
    assert autocorrect_query("Gujrat, Kerela and Rajastan.") == ("Gujarat, Kerala and Rajasthan.", True)
    assert autocorrect_query("  what is  adhar  ") == ("  what is  aadhaar  ", True)


def test_curated_list_is_consistent():
    assert not set(COMMON_TYPOS) & PROTECTED_WORDS, "a typo key must never be a protected name"
    for wrong, right in COMMON_TYPOS.items():
        assert wrong == wrong.lower() and wrong.isalpha(), wrong
        assert right == right.lower() and right.isalpha() and right != wrong, wrong
        assert right in CORE_VOCAB


def test_curated_keys_are_not_real_corpus_words(kb_vocab):
    # A key that appears often in the curated corpus would be a real word, not a typo.
    assert [k for k in COMMON_TYPOS if kb_vocab.get(k, 0) >= 3] == []


# ---------------------------------------------------------------- protected names

@pytest.mark.parametrize("text", [
    "who is Naveen Patnaik", "who is mohan charan majhi", "tell me about Droupadi Murmu",
    "Mahatma Gandhi and Ambedkar", "subhas chandra bose and bhagat singh", "Rabindranath Tagore poems",
    "APJ Abdul Kalam", "CV Raman effect", "srinivasa ramanujan", "Aryabhata", "Narendra Modi", "virat kohli stats",
    "aadhaar digilocker cpgrams uidai", "ISRO DRDO RBI SEBI UPSC NCERT CBSE", "JEE NEET GATE", "BNS and BNSS",
    "UPI BHIM GST", "capital of Niger and Chad", "Oman Peru Togo Fiji Laos Mali", "Kyrgyzstan Turkmenistan",
    "Thiruvananthapuram and Visakhapatnam", "Chhattisgarh and Puducherry", "Odisha and Orissa",
])
def test_protected_names_are_never_changed(text, kb_vocab):
    assert autocorrect_query(text) == (text, False)
    assert autocorrect_query(text, extra_vocab=kb_vocab) == (text, False)


def test_every_protected_word_survives(kb_vocab):
    for word in sorted(PROTECTED_WORDS):
        sentence = f"tell me about {word}"
        assert autocorrect_query(sentence, extra_vocab=kb_vocab) == (sentence, False), word


# ---------------------------------------------------------------- spans that are never edited

@pytest.mark.parametrize("text", [
    "open https://www.uidai.gov.in/adhar and read it",
    "visit www.pythn.org now",
    "see uidai.gov.in/adhar for details",
    "mail adhar.help@uidai.gov.in today",
    "run `pythn script.py` in the terminal",
    'search for "pythn" exactly',
    "search for 'adhar' exactly",
    "what does my_varible hold",
    "rename camelCaseVarible please",
    "open algrithm.py file",
    "the pythn3 binary",
])
def test_skip_spans(text):
    assert autocorrect_query(text) == (text, False)


def test_text_outside_a_skipped_span_is_still_fixed():
    assert autocorrect_query("explian `pythn_x` usage") == ("explain `pythn_x` usage", True)
    assert autocorrect_query('the word "adhar" means adhar') == ('the word "adhar" means aadhaar', True)


@pytest.mark.parametrize("text", [
    "2+2", "calc 15% of 200", "what is 12 * 7", "solve 2x + 3 = 11", "x^2 + 3x = 0", "convert 5 km to miles",
    "integrate sin(x)", "15 percent of 300", "calc lenght * widht",
])
def test_math_expressions_are_untouched(text):
    assert autocorrect_query(text) == (text, False)


def test_math_command_word_is_fixed_but_not_the_expression():
    assert autocorrect_query("caluclate 2+2") == ("calculate 2+2", True)
    assert autocorrect_query("caluclate the percentge of 20 out of 50") == ("calculate the percentage of 20 out of 50", True)


# ---------------------------------------------------------------- fuzzy fixes against the KB vocabulary

@pytest.mark.parametrize("raw,expected", [
    ("explain polymorphisim in java", "explain polymorphism in java"),
    ("what is reccursion", "what is recursion"),
    ("difference beetween tcp and udp", "difference between tcp and udp"),
    ("explain the stucture of atom", "explain the structure of atom"),
    ("tell me about chandrayan mission", "tell me about chandrayaan mission"),
])
def test_fuzzy_fixes(raw, expected, kb_vocab):
    assert autocorrect_query(raw, extra_vocab=kb_vocab) == (expected, True)


@pytest.mark.parametrize("text", [
    "blorp zingle frab",                 # gibberish is never "fixed" into words
    "how do I cook pasta",               # short real words stay
    "what is quantum gravity",
    "what is a widget in python",
    "explain the french revolution",
    "who is sundar pichai",
    "i am confused",
    "what is 3nf",
    "hello", "", "   ",
    "semi-supervised and data-science",  # hyphenated compounds
    "Shubman Gill batting",              # unknown capitalised names
])
def test_no_false_corrections(text, kb_vocab):
    assert autocorrect_query(text, extra_vocab=kb_vocab) == (text, False)


def test_ambiguous_or_capitalised_unknown_words_are_left_alone(kb_vocab):
    # A capitalised unknown word in mid-sentence is treated as a name.
    assert autocorrect_query("who founded Reccursion Labs", extra_vocab=kb_vocab)[1] is False
    # A list of words works as extra vocabulary too.
    assert autocorrect_query("what is the flibbertigibet", extra_vocab=["flibbertigibbet"] * 5) == \
        ("what is the flibbertigibbet", True)


def test_non_string_input_is_returned_unchanged():
    assert autocorrect_query(None) == (None, False)


# ---------------------------------------------------------------- engine wiring

@pytest.fixture(scope="module")
def engine():
    from src.inference import Engine
    return Engine(corpus_dir=ROOT / "data" / "corpus", checkpoint_path=ROOT / "checkpoints" / "best_model.pt")


def test_engine_answers_the_corrected_question(engine):
    ans = engine.answer("Explian recurssion")
    plain = engine.answer("Explain recursion")
    assert ans.corrected_prompt == "Explain recursion"
    assert ans.completion == plain.completion and ans.source == plain.source
    assert plain.corrected_prompt is None


def test_engine_corrects_before_theory_detection(engine):
    ans = engine.answer("what is the consistnet hashing")
    assert ans.corrected_prompt == "what is the consistent hashing"
    assert ans.source == "theory"


def test_engine_leaves_math_untouched(engine):
    ans = engine.answer("12 * 7")
    assert ans.corrected_prompt is None and "84" in ans.completion
    ans = engine.answer("caluclate 15% of 200")
    assert ans.corrected_prompt == "calculate 15% of 200"
    assert ans.tool_used == "calc" and "30" in ans.completion


def test_engine_stream_carries_the_corrected_prompt(engine):
    from src.inference import Answer
    final = [x for x in engine.stream("what is adhar") if isinstance(x, Answer)][-1]
    assert final.corrected_prompt == "what is aadhaar"
