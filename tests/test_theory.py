# Tests for the theory explainer (electrical, electronics, IoT, logical reasoning) and its
# "explain simpler" follow-up.
import string
from pathlib import Path

import pytest

from src.inference import Engine, find_last_topic
from src.reasoning import CODE_WHY, REASONING_TOPICS, THEORY_WHY, is_why_request
from src.synthesizer import SOLUTIONS, detect_coding_topic, synthesize_code
from src.theory import (
    THEORY_TOPICS,
    detect_theory_answer,
    detect_theory_topic,
    is_simpler_request,
    synthesize_theory,
    synthesize_theory_simple,
    synthesize_theory_why,
)

engine = Engine(corpus_dir=Path("data/corpus"), checkpoint_path=Path("checkpoints/best_model.pt"))

QUESTIONS = {
    "ohms_law": "What is Ohm's law?",
    "kirchhoff_laws": "Explain Kirchhoff's current and voltage law",
    "series_parallel_resistors": "resistors in series and parallel",
    "ac_vs_dc": "difference between AC and DC",
    "electric_power_energy": "how to calculate electricity bill in kWh",
    "capacitor": "how does a capacitor work",
    "transformer": "explain the working of a step down transformer",
    "diode": "what is a PN junction diode",
    "transistor": "how does a transistor work as a switch",
    "logic_gates": "explain logic gates with truth table",
    "what_is_iot": "What is the Internet of Things?",
    "iot_architecture": "explain IoT architecture layers",
    "sensors_actuators": "difference between sensors and actuators",
    "mqtt": "how does MQTT work",
    "iot_protocols_connectivity": "Zigbee vs LoRaWAN",
    "microcontroller_boards": "Arduino vs Raspberry Pi",
    "edge_fog_cloud": "what is edge computing",
    "iot_security": "IoT security challenges",
    "iot_applications": "applications of IoT",
    "adc_pwm": "what is PWM",
    "number_series": "find the next number in the series 2, 6, 12, 20, 30",
    "syllogism": "how to solve syllogism questions",
    "blood_relations": "blood relation questions",
    "clock_angle": "angle between hour and minute hand at 3:15",
    "direction_sense": "direction sense problems",
    "coding_decoding": "coding decoding reasoning",
    "knights_and_knaves": "knights and knaves puzzle",
    "water_jug": "water jug problem with 3 litre and 5 litre jugs",
    "odd_ball_weighing": "find the heavier ball among 9 balls using a balance",
    "calendar_problems": "calendar problems odd days",
    # Analytical reasoning topics (src/reasoning.py)
    "master_theorem": "solve the recurrence T(n) = 2T(n/2) + n with the master theorem",
    "byzantine_generals": "explain the byzantine generals problem",
    "cap_theorem": "why is consistency and availability impossible under partition in the CAP theorem",
    "two_generals": "what is the two generals problem",
    "amortized_analysis": "why is dynamic array append O(1) amortized",
    "p_vs_np": "explain P vs NP",
    "horse_race_puzzle": "25 horses 5 tracks puzzle",
    "river_crossing": "farmer wolf goat and cabbage river crossing",
    "twelve_coins": "12 coins weighing puzzle",
    "deadlock_coffman": "what are the coffman conditions for deadlock",
    # System design and engineering topics (src/reasoning.py)
    "consistent_hashing": "how does consistent hashing work",
    "bloom_filter": "what is a bloom filter",
    "btree_vs_lsm": "B-tree vs LSM-tree storage engines",
    "raft_consensus": "explain the raft consensus algorithm",
    "oauth_vs_jwt": "OAuth 2.0 vs JWT",
    "tls_handshake": "what happens during a TLS handshake?",
    "two_phase_commit": "explain two-phase commit",
    "isolation_levels": "what are transaction isolation levels",
}


def test_every_topic_has_a_question_and_both_versions():
    assert set(QUESTIONS) == set(THEORY_TOPICS)
    for key, topic in THEORY_TOPICS.items():
        assert topic["detailed"].strip() and topic["simple"].strip(), key
        assert len(topic["simple"]) < len(topic["detailed"]), f"{key}: simple version should be shorter"
        for field in ("title", "category", "detailed", "simple", "why"):
            assert all(ch in string.printable for ch in topic[field]), f"{key}.{field} has non-ASCII text"


@pytest.mark.parametrize("key,question", sorted(QUESTIONS.items()))
def test_detection(key, question):
    assert detect_theory_topic(question) == key


def test_detection_leaves_other_questions_alone():
    for q in ["what is the transformer architecture in deep learning", "write binary search in python",
              "what time is it", "fibonacci series in python", "hello"]:
        assert detect_theory_topic(q) is None, q


def test_answers_round_trip_to_their_topic():
    for key in THEORY_TOPICS:
        assert detect_theory_answer(synthesize_theory(key)) == key
        assert detect_theory_answer(synthesize_theory_simple(key)) == key


def test_simpler_requests():
    for q in ["explain simpler", "I don't understand", "not clear", "explain in simple words", "simplify",
              "i am confused", "explain it again"]:
        assert is_simpler_request(q), q
    assert not is_simpler_request("what is ohms law")


def test_engine_gives_detailed_then_simple_answer():
    first = engine.answer("What is Ohm's law?")
    assert first.source == "theory" and first.tool_used == "theory"
    assert "### Ohm's Law" in first.completion and "Worked Example" in first.completion
    history = [{"role": "user", "content": "What is Ohm's law?"}, {"role": "assistant", "content": first.completion}]
    second = engine.answer("I don't understand", history=history)
    assert second.source == "theory" and second.tool_used == "theory_simple"
    assert "Simple Explanation" in second.completion


def test_simplify_after_code_still_goes_to_code():
    history = [{"role": "user", "content": "What is Ohm's law?"},
               {"role": "assistant", "content": synthesize_theory("ohms_law")},
               {"role": "user", "content": "binary search in python"},
               {"role": "assistant", "content": "Here is binary search..."}]
    ans = engine.answer("simplify", history=history)
    assert ans.source == "simplifier"


def test_answers_have_no_suggested_prompt_footer():
    for key in THEORY_TOPICS:
        for text in (synthesize_theory(key), synthesize_theory_simple(key)):
            assert "Reply" not in text and "Still stuck" not in text and "Not clear?" not in text, key


def test_code_requests_are_not_theory():
    assert detect_coding_topic("write binary search in python") == "binary_search"
    ans = engine.answer("write an mqtt client in python")
    assert ans.source != "theory"


# ---------------- Analytical reasoning topics and "why?" follow-ups ----------------

def test_reasoning_topics_are_registered_with_proofs():
    assert len(REASONING_TOPICS) == 18
    for key in REASONING_TOPICS:
        assert key in THEORY_TOPICS
        assert THEORY_TOPICS[key]["why"].strip(), key
    assert set(THEORY_WHY) | set(REASONING_TOPICS) == set(THEORY_TOPICS)


def test_every_code_solution_has_a_why_explanation():
    assert set(CODE_WHY) == set(SOLUTIONS)
    for key, text in CODE_WHY.items():
        assert text.strip(), key
        assert all(ch in string.printable for ch in text), f"{key} has non-ASCII text"


def test_reasoning_answers_contain_the_key_results():
    expected = {
        "master_theorem": ["log_b(a)", "Theta(n log n)", "regularity"],
        "byzantine_generals": ["3f + 1", "signed messages"],
        "cap_theorem": ["linearizability", "partition", "Gilbert and Lynch"],
        "two_generals": ["finite number of messages", "Idempotent"],
        "amortized_analysis": ["2n", "Phi = 2 x size - capacity"],
        "p_vs_np": ["certificate", "Cook-Levin", "NP-complete"],
        "horse_race_puzzle": ["7 races", "A2, A3, B1, B2, C1"],
        "river_crossing": ["Bring the goat back", "7 crossings"],
        "twelve_coins": ["3 weighings", "27", "24"],
        "deadlock_coffman": ["Mutual exclusion", "Hold and wait", "No preemption", "Circular wait"],
        "consistent_hashing": ["first server clockwise", "Virtual Nodes", "K / N keys move"],
        "bloom_filter": ["No false negatives", "(1 - e^(-k n / m))^k", "k = (m / n) ln 2"],
        "btree_vs_lsm": ["memtable", "Compaction", "Sequential beats random"],
        "raft_consensus": ["majority", "AppendEntries", "any two majorities"],
        "oauth_vs_jwt": ["token format", "PKCE", "signed, not encrypted"],
        "tls_handshake": ["ClientHello", "CertificateVerify", "forward secrecy"],
        "two_phase_commit": ["Prepare", "in doubt", "blocking"],
        "isolation_levels": ["Dirty read", "Phantom read", "Write skew", "Serializable"],
    }
    for key, phrases in expected.items():
        text = synthesize_theory(key) + synthesize_theory_why(key)
        for phrase in phrases:
            assert phrase in text, f"{key}: missing {phrase!r}"


def test_why_answers_round_trip_to_their_topic():
    for key in THEORY_TOPICS:
        assert detect_theory_answer(synthesize_theory_why(key)) == key


def test_why_request_detection():
    for q in ["why?", "Why", "but why?", "explain why", "explain why this works", "why does this work?",
              "why does it work", "why is this correct?", "prove it", "what is the invariant?", "show me the proof"]:
        assert is_why_request(q), q
    for q in ["why is the sky blue", "why do we use docker", "explain the master theorem", "why python is popular"]:
        assert not is_why_request(q), q


def test_why_after_theory_answer():
    first = engine.answer("explain the CAP theorem")
    assert first.source == "theory"
    history = [{"role": "user", "content": "explain the CAP theorem"}, {"role": "assistant", "content": first.completion}]
    why = engine.answer("why does this work?", history=history)
    assert why.source == "reasoning" and why.tool_used == "why"
    assert why.completion.startswith("### Why It Works: CAP Theorem")
    assert "a node cannot know what it was never told" in why.completion


def test_why_after_code_answer():
    code = synthesize_code("binary search in python")
    history = [{"role": "user", "content": "binary search in python"}, {"role": "assistant", "content": code}]
    why = engine.answer("explain why", history=history)
    assert why.source == "reasoning"
    assert why.completion.startswith("### Why It Works: Binary Search")
    assert "Invariant" in why.completion


def test_why_uses_the_latest_topic_and_chains_with_simpler():
    history = [{"role": "user", "content": "explain the master theorem"},
               {"role": "assistant", "content": synthesize_theory("master_theorem")},
               {"role": "user", "content": "25 horses 5 tracks puzzle"},
               {"role": "assistant", "content": synthesize_theory("horse_race_puzzle")},
               {"role": "user", "content": "why?"},
               {"role": "assistant", "content": synthesize_theory_why("horse_race_puzzle")}]
    assert find_last_topic(history) == ("theory", "horse_race_puzzle")
    simpler = engine.answer("explain simpler", history=history)
    assert simpler.completion.startswith("### 25 Horses, 5 Tracks Puzzle: Simple Explanation")


def test_why_without_a_known_topic_does_not_reach_back():
    history = [{"role": "user", "content": "explain the master theorem"},
               {"role": "assistant", "content": synthesize_theory("master_theorem")},
               {"role": "user", "content": "what is your favourite colour"},
               {"role": "assistant", "content": "I do not have one."}]
    assert find_last_topic(history) == (None, None)
    ans = engine.answer("why?", history=history)
    assert ans.source == "reasoning" and "Master Theorem" not in ans.completion


def test_why_with_no_history_is_not_a_follow_up():
    assert engine.answer("why?").source != "reasoning"


# ---------------- System design and engineering reasoning topics ----------------

NEW_TOPICS = {
    "consistent_hashing": "how does consistent hashing work",
    "bloom_filter": "what is a bloom filter",
    "btree_vs_lsm": "B-tree vs LSM-tree storage engines",
    "raft_consensus": "explain the raft consensus algorithm",
    "oauth_vs_jwt": "OAuth 2.0 vs JWT",
    "tls_handshake": "what happens during a TLS handshake?",
    "two_phase_commit": "explain two-phase commit",
    "isolation_levels": "what are transaction isolation levels",
}


@pytest.mark.parametrize("key,question", sorted(NEW_TOPICS.items()))
def test_new_topic_detailed_answer(key, question):
    ans = engine.answer(question)
    assert ans.source == "theory" and ans.tool_used == "theory", (key, ans.source, ans.tool_used)
    title = THEORY_TOPICS[key]["title"]
    assert ans.completion.startswith(f"### {title}\n")
    assert "#### " in ans.completion and "\n- " in ans.completion
    assert all(ch in string.printable for ch in ans.completion)


@pytest.mark.parametrize("key,question", sorted(NEW_TOPICS.items()))
def test_new_topic_simple_mode(key, question):
    ans = engine.answer(question, simple_mode=True)
    assert ans.source == "theory" and ans.tool_used == "theory_simple", (key, ans.source, ans.tool_used)
    assert ans.completion.startswith(f"### {THEORY_TOPICS[key]['title']}: Simple Explanation")
    assert "**In one line:**" in ans.completion


@pytest.mark.parametrize("key,question", sorted(NEW_TOPICS.items()))
def test_new_topic_why_follow_up(key, question):
    first = engine.answer(question)
    history = [{"role": "user", "content": question}, {"role": "assistant", "content": first.completion}]
    assert find_last_topic(history) == ("theory", key)
    why = engine.answer("why?", history=history)
    assert why.source == "reasoning" and why.tool_used == "why"
    assert why.completion.startswith(f"### Why It Works: {THEORY_TOPICS[key]['title']}")
    assert why.completion.strip().endswith(THEORY_TOPICS[key]["why"].strip()[-60:])


@pytest.mark.parametrize("key,question", sorted(NEW_TOPICS.items()))
def test_new_topic_simpler_follow_up(key, question):
    history = [{"role": "user", "content": question}, {"role": "assistant", "content": synthesize_theory(key)}]
    ans = engine.answer("explain simpler", history=history)
    assert ans.source == "theory" and ans.tool_used == "theory_simple"
    assert ans.completion.startswith(f"### {THEORY_TOPICS[key]['title']}: Simple Explanation")


def test_new_topic_patterns_do_not_false_trigger():
    for q in ["what is a b tree", "what is a binary search tree", "rate limiting", "token bucket rate limiter",
              "what is a hash table", "hashing passwords with bcrypt", "what is a hash map",
              "what is the difference between raft and paxos", "two phase commit vs saga pattern",
              "how do i verify a jwt in express", "what is the default isolation level in postgresql",
              "what is a tls certificate", "what is jwt", "what is a filter in python", "raft",
              "what is a transaction", "commit changes in git", "what is a phase in electrical",
              "write a merkle tree", "what is compaction in an lsm storage engine"]:
        key = detect_theory_topic(q)
        assert key not in NEW_TOPICS, (q, key)


def test_new_topic_code_requests_go_to_code_paths():
    for q in ["implement a bloom filter in python", "write consistent hashing code in python",
              "python code for two phase commit", "implement raft in go code"]:
        ans = engine.answer(q)
        assert ans.source != "theory", q
    assert detect_coding_topic("token bucket rate limiting") == "rate_limiter"
