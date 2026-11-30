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
    assert len(REASONING_TOPICS) == 10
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
