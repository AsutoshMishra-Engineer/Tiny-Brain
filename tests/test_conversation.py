# Tests for conversation chaining: follow-ups stay on the current topic until the user ends the chat.
from pathlib import Path

import pytest

from src.conversation import (
    Context,
    build_context,
    extract_subject,
    is_follow_up,
    is_terminate,
    resolve,
    resolve_context,
    since_last_reset,
)
from src.inference import TERMINATE_ANSWER, Engine
from src.synthesizer import synthesize_code
from src.theory import synthesize_theory

engine = Engine(corpus_dir=Path("data/corpus"), checkpoint_path=Path("checkpoints/best_model.pt"))


def chat(messages):
    """Run messages through the engine as one chat; returns the list of answers."""
    history, answers = [], []
    for m in messages:
        a = engine.answer(m, history=history[-16:])
        answers.append(a)
        history += [{"role": "user", "content": m}, {"role": "assistant", "content": a.completion}]
    return answers


# ---------------------------------------------------------------- ending a chat

@pytest.mark.parametrize("text", ["end chat", "End the chat.", "new topic", "change the topic", "start over",
                                  "that's all", "thats it for now", "I'm done", "bye", "Goodbye", "see you later",
                                  "thank you, that's all", "stop", "reset the conversation", "new chat please",
                                  "end task", "let's move on",
                                  "drop the chat", "drop this chat", "drop it", "drop this topic", "drop the topic",
                                  "leave this topic", "leave it", "skip this topic", "fresh topic", "okay bye",
                                  "Drop it!", "ok, bye"])
def test_terminate_phrases(text):
    assert is_terminate(text)


@pytest.mark.parametrize("text", ["how do I stop a thread in java", "what is a new chat app", "thank you",
                                  "explain the end to end principle", "done callbacks in javascript", "thanks",
                                  "drop table users", "leave it to me", "skip list in python", "how to drop a column"])
def test_not_terminate(text):
    assert not is_terminate(text)


def test_since_last_reset_keeps_only_the_current_topic():
    h = [{"role": "user", "content": "What is TCP?"}, {"role": "assistant", "content": "..."},
         {"role": "user", "content": "end chat"}, {"role": "assistant", "content": TERMINATE_ANSWER},
         {"role": "user", "content": "What is Docker?"}, {"role": "assistant", "content": "..."}]
    assert [t["content"] for t in since_last_reset(h)] == ["What is Docker?", "..."]


# ---------------------------------------------------------------- resolving follow-ups

def test_extract_subject():
    assert extract_subject("What is TCP?") == "TCP"
    assert extract_subject("explain the CAP theorem") == "the CAP theorem"
    assert extract_subject("binary search in python") == "binary search"
    assert extract_subject("How does a transistor work?") == "transistor"
    assert extract_subject("What are the advantages of TCP?") == "TCP"


@pytest.mark.parametrize("text,expected", [
    ("what are its advantages?", "What are the advantages of TCP?"),
    ("advantages", "What are the advantages of TCP?"),
    ("and disadvantages?", "What are the disadvantages of TCP?"),
    ("give me a real world example", "Give an example of TCP."),
    ("how is it different from UDP?", "What is the difference between TCP and UDP?"),
    ("tcp vs udp", "tcp vs udp"),
    ("compare it with UDP", "What is the difference between TCP and UDP?"),
    ("how does it work?", "How does TCP work?"),
    ("who invented it?", "Who invented TCP?"),
    ("its history", "What is the history of TCP?"),
    ("tell me more", "Explain TCP in more detail."),
    ("what if a packet is lost?", "In TCP: what if a packet is lost?"),
    ("what about UDP?", "What is UDP?"),
])
def test_resolve_follow_ups(text, expected):
    assert resolve(text, Context(subject="TCP")).question == expected


def test_what_about_carries_the_aspect_over():
    ctx = Context(subject="TCP", intent="advantages")
    assert resolve("what about UDP?", ctx).question == "What are the advantages of UDP?"


def test_standalone_questions_are_not_follow_ups():
    for q in ["What is UDP?", "what are the advantages of python?", "binary search in python",
              "explain the master theorem"]:
        assert not is_follow_up(q), q
        assert not resolve(q, Context(subject="TCP")).is_follow_up, q


def test_context_follows_the_chain_and_new_questions_switch_topic():
    h = [{"role": "user", "content": "What is TCP?"}, {"role": "assistant", "content": "TCP is ..."},
         {"role": "user", "content": "what are its advantages?"}, {"role": "assistant", "content": "..."},
         {"role": "user", "content": "explain simpler"}, {"role": "assistant", "content": "..."}]
    assert build_context(h).subject == "TCP"
    h += [{"role": "user", "content": "What is Docker?"}, {"role": "assistant", "content": "Docker ..."}]
    assert build_context(h).subject == "Docker"
    h += [{"role": "user", "content": "end chat"}, {"role": "assistant", "content": TERMINATE_ANSWER}]
    assert build_context(h) is None


def test_topic_survives_a_short_history_window():
    # The question that started the topic is gone, but the generated answer heading names it.
    h = [{"role": "assistant", "content": "### Binary Search: Complexity\n\n- **Time Complexity**: `O(log n)`"}]
    ctx = build_context(h)
    assert ctx.kind == "code" and ctx.key == "binary_search"


# ---------------------------------------------------------------- the engine end to end

def test_engine_chain_with_curated_answers():
    a = chat(["What is TCP?", "how is it different from UDP?", "end chat", "what are its advantages?"])
    assert a[1].source == "knowledge" and a[1].matched_question == "What is the difference between TCP and UDP?"
    assert a[2].source == "command" and a[2].completion.startswith("Yes, ask me what you want!")
    assert a[3].source == "context" and "no topic yet" in a[3].completion  # the old topic is gone


def test_engine_aspect_follow_up_never_gets_the_wrong_curated_answer():
    a = chat(["What is Docker?", "advantages"])
    assert a[1].resolved_prompt == "What are the advantages of Docker?"
    # The plain "What is Docker?" answer does not answer "advantages", so it is not reused.
    assert a[1].matched_question != "What is Docker?"


def test_engine_theory_follow_ups_answer_from_the_topic():
    a = chat(["What is Ohm's law?", "give an example", "what is the formula?", "why?", "explain simpler"])
    assert a[1].source == "context" and a[1].completion.startswith("### Ohm's Law: Worked Example")
    assert a[2].completion.startswith("### Ohm's Law: Formula") and "V = I x R" in a[2].completion
    assert a[3].source == "reasoning" and a[3].completion.startswith("### Why It Works: Ohm's Law")
    assert a[4].completion.startswith("### Ohm's Law: Simple Explanation")


def test_engine_code_follow_ups():
    a = chat(["binary search in python", "in java", "what is its time complexity?", "show me another approach"])
    assert a[1].tool_used == "converter" and "```java" in a[1].completion
    assert a[2].completion.startswith("### Binary Search: Complexity") and "O(log n)" in a[2].completion
    assert a[3].completion.startswith("### Binary Search: Another Approach")
    # Stays in the language the user switched to, or says plainly that it is not available there.
    assert "```java" in a[3].completion or "not available in Java" in a[3].completion


def test_engine_follow_up_does_not_repeat_the_same_answer():
    first = synthesize_code("binary search in python")
    history = [{"role": "user", "content": "binary search in python"}, {"role": "assistant", "content": first}]
    a = engine.answer("what if the array is not sorted?", history=history)
    assert a.resolved_prompt == "In binary search: what if the array is not sorted?"
    assert a.completion != first


def test_engine_tell_me_more_after_a_theory_answer_is_not_a_repeat():
    history = [{"role": "user", "content": "explain the CAP theorem"},
               {"role": "assistant", "content": synthesize_theory("cap_theorem")}]
    a = engine.answer("tell me more", history=history)
    assert a.completion.strip() != synthesize_theory("cap_theorem").strip()
    assert a.resolved_prompt == "Explain the CAP theorem in more detail."


def test_greeting_and_plain_questions_still_work_without_history():
    assert engine.answer("What is TCP?").source == "knowledge"
    assert engine.answer("advantages").source == "context"  # no topic: asks which topic


# ---------------------------------------------------------------- casual topic drops and the reply

@pytest.mark.parametrize("drop", ["drop the chat", "drop it", "bye"])
def test_drop_phrases_reply_and_reset(drop):
    a = chat(["What is TCP?", "how is it different from UDP?", drop, "what are its advantages?"])
    assert a[2].source == "command" and a[2].tool_used == "command"
    assert a[2].completion == "Yes, ask me what you want! I have cleared the previous topic so we can start fresh."
    assert a[2].completion.startswith("Yes, ask me what you want!")
    # The old topic is gone: the follow-up has nothing to attach to.
    assert a[3].source == "context" and "no topic yet" in a[3].completion
    assert "TCP" not in (a[3].resolved_prompt or "")


@pytest.mark.parametrize("drop", ["drop the chat", "leave this topic", "skip this topic", "okay bye", "fresh topic"])
def test_since_last_reset_stops_at_every_drop_phrase(drop):
    h = [{"role": "user", "content": "What is TCP?"}, {"role": "assistant", "content": "..."},
         {"role": "user", "content": drop}, {"role": "assistant", "content": TERMINATE_ANSWER},
         {"role": "user", "content": "What is Docker?"}, {"role": "assistant", "content": "Docker ..."}]
    assert [t["content"] for t in since_last_reset(h)] == ["What is Docker?", "Docker ..."]


def test_history_ending_with_a_reset_makes_the_next_message_a_fresh_root():
    h = [{"role": "user", "content": "What is TCP?"}, {"role": "assistant", "content": "TCP ..."},
         {"role": "user", "content": "drop it"}]
    assert build_context(h) is None
    assert resolve_context("what are its advantages?", h) == "what are its advantages?"
    h += [{"role": "assistant", "content": TERMINATE_ANSWER},
          {"role": "user", "content": "What is Docker?"}, {"role": "assistant", "content": "Docker ..."}]
    ctx = build_context(h)
    assert ctx.subject == "Docker" and ctx.anchor == "Docker"


# ---------------------------------------------------------------- research anchor chaining

def _research_history():
    return [{"role": "user", "content": "What is TCP?"}, {"role": "assistant", "content": "TCP is ..."},
            {"role": "user", "content": "what are its advantages?"}, {"role": "assistant", "content": "..."},
            {"role": "user", "content": "what about UDP?"}, {"role": "assistant", "content": "UDP is ..."}]


def test_chain_tracks_the_anchor_and_the_latest_sub_topic():
    ctx = build_context(_research_history())
    assert ctx.anchor == "TCP"          # the root question of the chain
    assert ctx.subject == "UDP"         # the latest sub-topic
    h = _research_history() + [{"role": "user", "content": "What is QUIC?"}, {"role": "assistant", "content": "QUIC ..."}]
    ctx = build_context(h)
    assert ctx.anchor == "TCP" and ctx.subject == "QUIC"


@pytest.mark.parametrize("text,expected", [
    ("summarize", "Summarize the key points of TCP, including UDP."),
    ("give me a summary of the whole discussion", "Summarize the key points of TCP, including UDP."),
    ("compare them", "What is the difference between TCP and UDP?"),
    ("how are they related?", "How is UDP related to TCP?"),
    ("latest developments", "What are the latest developments in UDP? (in the context of TCP)"),
    ("dig deeper", "What are the key points of UDP and why do they matter? (in the context of TCP)"),
    ("its disadvantages?", "What are the disadvantages of UDP?"),  # narrow follow-ups use the latest sub-topic
])
def test_broad_follow_ups_stay_connected_to_the_chain(text, expected):
    assert resolve_context(text, _research_history()) == expected


def test_single_topic_chain_summary_uses_the_anchor():
    h = [{"role": "user", "content": "What is TCP?"}, {"role": "assistant", "content": "TCP is ..."},
         {"role": "user", "content": "how does it work?"}, {"role": "assistant", "content": "..."}]
    assert resolve_context("summarize", h) == "Summarize the key points of TCP."


def test_engine_research_chain_stays_anchored_until_drop():
    a = chat(["What is TCP?", "what about UDP?", "compare them", "summarize", "drop the chat", "summarize"])
    assert a[2].resolved_prompt == "What is the difference between TCP and UDP?"
    assert a[2].source == "knowledge" and a[2].matched_question == "What is the difference between TCP and UDP?"
    assert a[3].resolved_prompt == "Summarize the key points of TCP, including UDP."
    assert a[3].completion != a[0].completion  # not the stock "What is TCP?" answer again
    assert a[4].completion.startswith("Yes, ask me what you want!")
    assert a[5].source == "context" and "no topic yet" in a[5].completion


def test_engine_research_chain_resets_on_bye():
    a = chat(["explain the CAP theorem", "give me a real world example", "summarize", "bye", "what about PACELC?"])
    assert a[2].source == "context" and a[2].completion.startswith("### CAP Theorem: Summary")
    assert a[3].source == "command"
    # After the reset, "what about PACELC?" is a fresh root question, not tied to the CAP chain.
    assert a[4].resolved_prompt == "What is PACELC?"


@pytest.mark.parametrize("follow_up,expected", [
    ("how to apply?", "How do I apply for Ayushman Bharat PM-JAY?"),
    ("eligibility criteria?", "Who is eligible for Ayushman Bharat PM-JAY?"),
    ("key features?", "What are the key features of Ayushman Bharat PM-JAY?"),
    ("official portal?", "What is the official portal or helpline for Ayushman Bharat PM-JAY?"),
])
def test_indian_scheme_follow_ups_resolve_in_chain(follow_up, expected):
    h = [
        {"role": "user", "content": "What is Ayushman Bharat PM-JAY?"},
        {"role": "assistant", "content": "Ayushman Bharat PM-JAY is the Government of India's public health assurance scheme."},
    ]
    assert resolve_context(follow_up, h) == expected


def test_simpler_follow_up_on_corpus_topic_resolves_subject():
    h = [
        {"role": "user", "content": "What is UPI in India?"},
        {"role": "assistant", "content": "Unified Payments Interface (UPI) is India's instant bank-to-bank payment system."},
    ]
    a = chat_turn = engine.answer("explain simpler", history=h)
    assert "UPI in India" in (chat_turn.resolved_prompt or "")
    assert "simple" in (chat_turn.resolved_prompt or "").lower()
