# Tests for the theory explainer (electrical, electronics, IoT, logical reasoning) and its
# "explain simpler" follow-up.
import string
from pathlib import Path

import pytest

from src.inference import Engine
from src.synthesizer import detect_coding_topic
from src.theory import (
    THEORY_TOPICS,
    detect_theory_answer,
    detect_theory_topic,
    is_simpler_request,
    synthesize_theory,
    synthesize_theory_simple,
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
}


def test_every_topic_has_a_question_and_both_versions():
    assert set(QUESTIONS) == set(THEORY_TOPICS)
    for key, topic in THEORY_TOPICS.items():
        assert topic["detailed"].strip() and topic["simple"].strip(), key
        assert len(topic["simple"]) < len(topic["detailed"]), f"{key}: simple version should be shorter"
        for field in ("title", "category", "detailed", "simple"):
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
