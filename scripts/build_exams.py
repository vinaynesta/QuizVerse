#!/usr/bin/env python3
"""Assemble exam-pattern quizzes from the question banks.

Usage: python3 -I scripts/build_exams.py <banks-dir> <english-bank-dir> <data-dir> <answer-keys.json> [<ga-bank-dir>]

Banks: <banks-dir>/{quant,reasoning}_{easy,medium,hard}.json (scripts/gen_banks.py)
       <banks-dir>/groups_{medium,hard}.json (scripts/gen_groups.py: DI tables and puzzles)
       <english-bank-dir>/{easy,medium,hard}.json and rc_{medium,hard}.json (reading comprehension sets)
       <ga-bank-dir>/{computer,banking}/*.json (hand-written, each question with its own "level"; defaults to
       scripts/ga_bank). Computer Knowledge and the General/Financial/Banking Awareness sections use these.
       They are drafts ("needsReview", shown with a Draft badge) until someone checks the facts.
Output: <data-dir>/<exam>/<stage>/<section>/<level>-<n>.json and <data-dir>/index.json.
        Timed exam quizzes are published without "answer" and "explanation": those go to <answer-keys.json>
        (outside static/), and the server scores exam quizzes and mocks with them (leaderboards).

Each quiz has exactly the section's question count; quizzes of one section and
level never share questions. Each exam takes its own slice of the Quant and Reasoning banks (POOL_SIZE questions,
the k-th exam in EXAMS gets slice k), so exams don't repeat each other's questions; English is one shared bank.
Admin corrections exported from the question editor (scripts/question_edits.json, keyed by question id) are applied
on top of the banks; an edited question keeps its original id, so history and bookmarks stay attached.
Bank questions that no quiz uses any more go to <data-dir>/practice-extra.json, so build_topics.py keeps them in
the practice pools and saved bookmarks still find them. Medium and hard Quant quizzes end with one DI set, Reasoning quizzes with one
puzzle set and English quizzes with one reading comprehension passage (GROUP_SIZE questions sharing a table or set-up, carried as "group" on each of them). English, Computer and Banking are
shared banks that every exam draws from in full. A section with no bank can be listed under "unavailable" so the
app shows it as coming soon.
The Java practice quizzes in <data-dir>/java are indexed untimed.
"""
import hashlib
import json
import random
import shutil
import sys
from pathlib import Path

LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]
QUIZZES_PER_LEVEL = 5
GROUP_SIZE = 5  # questions per DI table / puzzle in scripts/gen_groups.py
POOL_SIZE = 250  # QUANT_PER_LEVEL in scripts/gen_banks.py: one exam's slice of a Quant or Reasoning bank
MORE_BANKS = ("quant", "reasoning")  # second banks, <name>_<level>_2.json, MORE_POOLS slices in gen_banks.py
# English has one shared second bank, <english-bank-dir>/more/<level>.json, used by every exam with "moreQuizzes".
GA_SUBJECTS = ("computer", "banking", "history", "polity", "economy", "geography", "science-tech",
               "admin-psych")  # hand-written banks in <ga-bank-dir>/<subject>/*.json
GA_DIR = Path(__file__).resolve().parent / "ga_bank"
GK_MIX = "gk-mix"  # General Awareness for RBI Grade A: a mix of GA_SUBJECTS (see load_mix)
OIR_BANKS = ("oir-verbal", "oir-nonverbal")  # SSB OIR booklets, <banks-dir>/oir_<verbal|nonverbal>_<level>.json


def sec(id_, name, bank, q, marks, minutes, note=None):
    return {"id": id_, "name": name, "bank": bank, "questions": q, "marks": marks, "minutes": minutes, "note": note}


# From the exam-pattern table supplied by the user (IBPS / SBI / IBPS RRB 2026 patterns).
EXAMS = [
    {
        "id": "ibps-clerk", "name": "IBPS Clerk", "extraPool": 0, "moreQuizzes": 5,
        "description": "Customer Service Associate. Prelims 100 questions in 60 minutes; Mains 160 questions in 125 minutes.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("english", "English Language", "english", 30, 30, 20),
                sec("numerical-ability", "Numerical Ability", "quant", 35, 35, 20),
                sec("reasoning", "Reasoning Ability", "reasoning", 35, 35, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("reasoning", "Reasoning Ability", "reasoning", 40, 60, 35),
                sec("english", "English Language", "english", 40, 40, 35),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 40, 50, 35),
                sec("general-financial-awareness", "General/Financial Awareness", "banking", 40, 50, 20)],
             "unavailable": []},
        ],
    },
    {
        "id": "sbi-clerk", "name": "SBI Clerk", "extraPool": 1, "moreQuizzes": 5,
        "description": "Junior Associate. Prelims 100 questions in 60 minutes; Mains 190 questions in 160 minutes.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("english", "English Language", "english", 30, 30, 20),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 35, 35, 20),
                sec("reasoning", "Reasoning Ability", "reasoning", 35, 35, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("english", "General English", "english", 40, 40, 35),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 50, 50, 45),
                sec("reasoning", "Reasoning Ability", "reasoning", 50, 60, 45,
                    "The real section is Reasoning Ability & Computer Aptitude; these quizzes cover the reasoning part only."),
                sec("general-financial-awareness", "General/Financial Awareness", "banking", 50, 50, 35)],
             "unavailable": []},
        ],
    },
    {
        "id": "rrb-clerk", "name": "IBPS RRB Clerk", "extraPool": 2, "moreQuizzes": 5,
        "generatedBlocks": [
            {"suffix": "_4", "slice": 0, "quizzes": 5, "seed": "#3"},
            {"suffix": "_5", "slice": 0, "quizzes": 5, "seed": "#5", "stages": ["prelims"]},
            {"suffix": "_6", "slice": 0, "size": 600, "quizzes": 15, "seed": "#6", "stages": ["prelims"]},
        ],
        "englishThirdQuizzes": 5,
        "description": "Office Assistant (Multipurpose). Prelims 80 questions in 45 minutes; Mains 200 questions in 120 minutes.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("reasoning", "Reasoning Ability", "reasoning", 40, 40, 25),
                sec("numerical-ability", "Numerical Ability", "quant", 40, 40, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("reasoning", "Reasoning Ability", "reasoning", 40, 50, 30),
                sec("english", "English Language", "english", 40, 40, 30),
                sec("numerical-ability", "Numerical Ability", "quant", 40, 50, 30),
                sec("computer-knowledge", "Computer Knowledge", "computer", 40, 20, 15),
                sec("general-awareness", "General Awareness", "banking", 40, 40, 15)],
             "unavailable": []},
        ],
    },
    # Added Nov 2026. Officer Scale I, from the CRP RRBs pattern: Prelims 80 questions in 45 minutes (split here like
    # RRB Clerk), Mains 200 questions in 120 minutes. Its Quant and Reasoning come from the third generated bank.
    {
        "id": "rrb-po", "name": "IBPS RRB PO", "pool": ("_3", 1), "extraPool": ("_3", 2), "moreQuizzes": 5,
        "description": "Officer Scale I (Probationary Officer) in Regional Rural Banks. Prelims 80 questions in 45 "
                       "minutes; Mains 200 questions in 120 minutes, then an interview.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("reasoning", "Reasoning", "reasoning", 40, 40, 25),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 40, 40, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("reasoning", "Reasoning", "reasoning", 40, 50, 30),
                sec("english", "English Language", "english", 40, 40, 30),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 40, 50, 30),
                sec("computer-knowledge", "Computer Knowledge", "computer", 40, 20, 15),
                sec("general-awareness", "General Awareness", "banking", 40, 40, 15)],
             "unavailable": []},
        ],
    },
    # Added Oct 2026 (#17) from the last notified patterns; check each new notification, these change often.
    # PO Mains also has a descriptive paper (letter and essay) that a quiz can't mark, so it's left out.
    {
        "id": "ibps-po", "name": "IBPS PO", "pool": 3, "moreQuizzes": 5, "extraPool": ("_3", 0),
        "description": "Probationary Officer. Prelims 100 questions in 60 minutes; Mains 155 questions in 180 minutes, "
                       "plus a descriptive paper.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("english", "English Language", "english", 30, 30, 20),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 35, 35, 20),
                sec("reasoning", "Reasoning Ability", "reasoning", 35, 35, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("reasoning", "Reasoning & Computer Aptitude", "reasoning", 45, 60, 60,
                    "These quizzes cover the reasoning part only."),
                sec("english", "English Language", "english", 35, 40, 40),
                sec("data-analysis", "Data Analysis & Interpretation", "quant", 35, 60, 45),
                sec("general-economy-banking-awareness", "General/Economy/Banking Awareness", "banking", 40, 40, 35)],
             "unavailable": []},
        ],
    },
    {
        "id": "sbi-po", "name": "SBI PO", "pool": 4, "moreQuizzes": 5,
        "description": "Probationary Officer. Prelims 100 questions in 60 minutes; Mains 155 questions in 180 minutes, "
                       "plus a descriptive paper.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("english", "English Language", "english", 40, 40, 20),
                sec("quantitative-aptitude", "Quantitative Aptitude", "quant", 30, 30, 20),
                sec("reasoning", "Reasoning Ability", "reasoning", 30, 30, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("reasoning", "Reasoning & Computer Aptitude", "reasoning", 40, 60, 50,
                    "These quizzes cover the reasoning part only."),
                sec("data-analysis", "Data Analysis & Interpretation", "quant", 30, 60, 45),
                sec("english", "English Language", "english", 35, 40, 40),
                sec("general-economy-banking-awareness", "General/Economy/Banking Awareness", "banking", 50, 60, 45)],
             "unavailable": []},
        ],
    },
    {
        "id": "rbi-assistant", "name": "RBI Assistant", "pool": 5, "moreQuizzes": 5,
        "description": "Assistant, Reserve Bank of India. Prelims 100 questions in 60 minutes; Mains 200 questions in "
                       "135 minutes.",
        "stages": [
            {"id": "prelims", "name": "Prelims", "sections": [
                sec("english", "English Language", "english", 30, 30, 20),
                sec("numerical-ability", "Numerical Ability", "quant", 35, 35, 20),
                sec("reasoning", "Reasoning Ability", "reasoning", 35, 35, 20)],
             "unavailable": []},
            {"id": "mains", "name": "Mains", "sections": [
                sec("reasoning", "Reasoning", "reasoning", 40, 40, 30),
                sec("english", "English Language", "english", 40, 40, 30),
                sec("numerical-ability", "Numerical Ability", "quant", 40, 40, 30),
                sec("general-awareness", "General Awareness", "banking", 40, 40, 25),
                sec("computer-knowledge", "Computer Knowledge", "computer", 40, 40, 20)],
             "unavailable": []},
        ],
    },
    # Added Dec 2026 from the RBI Grade A (General) 2026 notification: one online exam, Paper I (170 objective
    # questions, 135 minutes, one-third negative marking; the sectional timings add up to 135) and Paper II, a
    # descriptive English paper (two essays and a precis) that a quiz can't mark, so it's left out. Quant and
    # Reasoning come from the generated banks "_7" (quizzes 1-10) and "_8" (quizzes 11-25); English is the shared bank
    # (10 quizzes, 5 from the third English block, then 10 from questions the first two blocks left unused). General
    # Awareness is one all-India mix of the hand-written banking, economy, polity, geography, history and science-tech
    # banks (see GK_MIX), 30 quizzes per level: 11-20 from questions blocks 1 and 2 left unused, 21-25 from the rest
    # plus the RBI-only block in scripts/ga_bank/banking/rbi-extra/, 26-30 from what remains plus rbi-extra-2/.
    # Quant and Reasoning 26-30 come from "_9", English 26-30 from the third English block's unused questions. Mocks
    # take the smallest quiz count of the sections, so every section must grow together.
    {
        "id": "rbi-grade-a", "name": "RBI Grade A",
        "description": "Officer (General) in the Reserve Bank of India. Paper I 170 objective questions in 135 minutes, "
                       "one-third negative marking; Paper II (descriptive English) and the interview are not included.",
        "negativeMarking": 1 / 3, "pool": ("_7", 0), "extraPool": ("_7", 1), "moreQuizzes": 5,
        "generatedBlocks": [{"suffix": "_8", "slice": 0, "quizzes": 5, "seed": "#8"},  # Quant, Reasoning 11-15
                            # 16-30 take their DI tables and puzzles from the second set bank (groups_<level>_2.json)
                            {"suffix": "_8", "slice": 1, "quizzes": 5, "seed": "#9", "groups": "_2"},  # 16-20
                            {"suffix": "_8", "slice": 2, "quizzes": 5, "seed": "#10", "groups": "_2"},  # 21-25
                            {"suffix": "_9", "slice": 0, "quizzes": 5, "seed": "#11", "groups": "_2"}],  # and 26-30
        "englishThirdQuizzes": 5,  # English quizzes 11-15 from the third English block (shared with IBPS RRB Clerk)
        "leftoverBlocks": [
            {"bank": GK_MIX, "from": "first", "quizzes": 5, "seed": "#3"},  # General Awareness 11-15
            {"bank": GK_MIX, "from": ["more", "first"], "quizzes": 5, "seed": "#9"},  # General Awareness 16-20
            {"bank": "english", "from": "first", "quizzes": 5, "seed": "#9", "sets": True},  # English 16-20
            {"bank": "english", "from": ["more", "first"], "quizzes": 5, "seed": "#10", "sets": True},  # English 21-25
            # General Awareness 21-25: what is left of the mix plus scripts/ga_bank/banking/rbi-extra (Dec 2026)
            {"bank": GK_MIX, "from": ["more", "ga:banking/rbi-extra"], "quizzes": 5, "seed": "#10"},
            {"bank": "english", "from": "third", "quizzes": 5, "seed": "#11", "sets": True},  # English 26-30
            # General Awareness 26-30: the last of the earlier blocks plus scripts/ga_bank/banking/rbi-extra-2 (Dec 2026)
            {"bank": GK_MIX, "from": ["more", "ga:banking/rbi-extra-2"], "quizzes": 5, "seed": "#11"},
        ],
        "stages": [
            {"id": "paper-1", "name": "Paper I (Objective)", "sections": [
                sec("reasoning", "Reasoning", "reasoning", 50, 50, 45),
                sec("quantitative-aptitude", "Quantitative Aptitude incl. Data Interpretation", "quant", 50, 50, 45),
                sec("english", "English Language", "english", 20, 20, 15),
                sec("general-awareness", "General Awareness", GK_MIX, 50, 50, 30)],
             "unavailable": []},
        ],
    },
    # Added Nov 2026. APPSC Group 1 Prelims (screening): two papers of 120 questions / 120 marks / 120 minutes,
    # 1/3 negative marking. The notification lists each paper's sections but not a count per section, so these use
    # the usual split (30 per Paper I section; Paper II: 60 mental ability and administrative/psychological, 30
    # science and technology, 30 current events). Current events go stale, so that section stays "coming soon".
    # Mental ability comes from the generated reasoning bank and shares IBPS Clerk's slice (pool 0).
    {
        "id": "appsc-group-1", "name": "APPSC Group 1",
        "description": "Andhra Pradesh Public Service Commission Group 1 Prelims (screening test): Paper I General "
                       "Studies and Paper II General Aptitude, 120 questions in 120 minutes each.",
        "negativeMarking": 1 / 3, "quizzesPerLevel": 3, "pool": 0, "extraPool": 3, "moreQuizzes": 2,
        "stages": [
            {"id": "paper-1", "name": "Prelims Paper I", "sections": [
                sec("history-culture", "History and Culture", "history", 30, 30, 30),
                sec("polity", "Constitution, Polity, Social Justice & International Relations", "polity", 30, 30, 30),
                sec("economy", "Indian and Andhra Pradesh Economy and Planning", "economy", 30, 30, 30),
                sec("geography", "Geography", "geography", 30, 30, 30)],
             "unavailable": []},
            {"id": "paper-2", "name": "Prelims Paper II", "sections": [
                sec("mental-ability", "General Mental Ability", "reasoning", 30, 30, 30),
                sec("admin-psych", "Administrative and Psychological Abilities", "admin-psych", 30, 30, 30),
                sec("science-tech", "Science and Technology", "science-tech", 30, 30, 30)],
             "unavailable": [sec("current-events", "Current Events of Regional, National and International Importance",
                                 None, 30, 30, 30)]},
        ],
    },    # Added Dec 2026. SSB (Services Selection Board) Stage I screening for officer entries (NDA, CDS, AFCAT, TES, NCC
    # and others): the OIR test, a verbal and a non-verbal booklet. Nothing official is published; coaching sources give
    # about 40-55 questions in about 17 minutes per booklet, no negative marking, so these use 50 questions in 17
    # minutes. OIR is rated 1-5 against the batch, so marks here are just one per question. PP&DT, the psychology
    # tests, GTO tasks and the interview can't be marked as quizzes and are left out. Both banks come from
    # scripts/gen_oir.py (every answer computed); non-verbal figures are drawn by static/js/figures.js.
    {
        "id": "ssb-oir", "name": "SSB OIR Test",
        "description": "Officer Intelligence Rating test, the first part of SSB Stage I screening (NDA, CDS, AFCAT, TES "
                       "and other officer entries): a verbal and a non-verbal booklet, 50 questions in 17 minutes "
                       "each, no negative marking. PP&DT, psychology tests, GTO tasks and the interview are not "
                       "included.",
        "negativeMarking": 0, "quizzesPerLevel": 10,
        "stages": [
            {"id": "screening", "name": "Stage I Screening (OIR)", "sections": [
                sec("verbal", "OIR Booklet 1: Verbal Reasoning", "oir-verbal", 50, 50, 17),
                sec("non-verbal", "OIR Booklet 2: Non-verbal Reasoning", "oir-nonverbal", 50, 50, 17)],
             "unavailable": []},
        ],
    },
]


def question_id(subject, q, group=None):
    """Stable id from the content, so it survives rebuilds (option order doesn't matter). A grouped question
    ("Who lives on the top floor?") is only unique with its set-up, so that is part of the key.
    Keep in sync with scripts/build_questions.py and build_topics.py."""
    parts = [subject, q["question"], *sorted(q["options"])]
    if group:
        parts.insert(1, json.dumps(group["setup"], sort_keys=True, ensure_ascii=False))
    return "q" + hashlib.sha1("\x1f".join(parts).encode()).hexdigest()[:11]


EDITS_FILE = Path(__file__).resolve().parent / "question_edits.json"
EDITS = json.loads(EDITS_FILE.read_text()) if EDITS_FILE.exists() else {}
EDIT_FIELDS = ("question", "options", "answer", "explanation")


def edited(subject, q, group=None):
    """The bank question with any admin edit applied, carrying its original id in "_id"."""
    qid = question_id(subject, q, group)
    edit = EDITS.get(qid, {})
    out = {**q, **{k: edit[k] for k in EDIT_FIELDS if k in edit}, "_id": qid}
    if "options" in edit:
        out.pop("hi", None)  # the Hindi text no longer matches; it comes back when the bank itself is fixed
    if edit.get("hidden"):
        out["hidden"] = True
    return out


def group_meta(subject, s):
    """What every question of a set carries: the set-up to show above it. The id ties the set's questions together."""
    g = {"id": "g" + hashlib.sha1(json.dumps([subject, s["setup"]], sort_keys=True, ensure_ascii=False)
                                  .encode()).hexdigest()[:11],
         "kind": s["kind"], "title": s["title"], "setup": s["setup"]}
    if s.get("needsReview"):
        g["needsReview"] = True
    return g


def published(subject, level, q, group=None):
    """A question as the public quiz file shows it: no answer or explanation."""
    out = {"id": q.get("_id") or question_id(subject, q, group), "subject": subject, "topic": q["topic"], "level": level,
           "question": q["question"], "options": q["options"]}
    if group:
        out["group"] = group
    if q.get("needsReview"):  # hand-written draft: the quiz shows a "Draft" badge until someone checks it
        out["needsReview"] = True
    if q.get("hi"):  # Hindi text (#18); its explanation is secret like the English one, see hi_explanation
        out["hi"] = {"question": q["hi"]["question"], "needsReview": q["hi"].get("needsReview", False)}
    return out


def hi_explanation(q):
    return q["hi"]["explanation"] if q.get("hi") else None


# One method line per English question type, added under each hand-written explanation so every answer shows
# how to approach that kind of question, not just why this option is right.
ENGLISH_TIPS = {
    "error-spotting": "Method: check subject-verb agreement, tense, pronouns, articles and prepositions part by part; "
                      "if every part is correct, choose 'No error'.",
    "sentence-improvement": "Method: read the sentence with each option in place; keep the original only if no option "
                            "fixes grammar or idiom without changing the meaning.",
    "idioms": "Method: idioms are not literal; learn them as fixed phrases and test each option in a sentence.",
    "articles-prepositions": "Method: 'a/an' depends on the sound of the next word; prepositions follow fixed pairings "
                             "(good at, interested in, depend on).",
    "fill-blank": "Method: find the clue words around the blank (tense, contrast words like 'but', fixed phrases), then "
                  "test each option.",
    "double-blank": "Method: eliminate options where either word fails; both blanks must fit the same sentence.",
    "para-jumble": "Method: find the opening sentence (introduces the subject, no pronoun or 'however'), then link pairs "
                   "by pronouns, connectors and time order.",
    "synonyms": "Method: think of the word in a sentence, then pick the option that could replace it without changing "
                "the meaning.",
    "antonyms": "Method: first find the word's meaning, then the option with the opposite meaning; beware of synonyms "
                "placed as traps.",
    "synonyms-antonyms": "Method: check whether the question asks for the same or the opposite meaning before choosing.",
    "tense-agreement": "Method: find the time words (yesterday, since, by next year) and the subject, then match tense "
                       "and number.",
    "vocabulary": "Method: use roots, prefixes and the sentence's context to narrow the meaning.",
    "spelling": "Method: look for doubled consonants, -ie/-ei and silent letters; say the word in syllables.",
    "one-word": "Method: match every part of the description; similar words often differ in one detail.",
    "word-usage": "Method: check that the word fits both meaning and grammar (noun, verb or adjective) in that sentence.",
    "confused-words": "Method: learn the pair (affect/effect, principle/principal) and check which meaning the "
                      "sentence needs.",
}


def with_tip(subject, q):
    """English explanations with the topic's method line; generated banks already carry worked steps."""
    expl = q.get("explanation", "")
    tip = ENGLISH_TIPS.get(q["topic"]) if subject == "english" else None
    return f"{expl}\n{tip}" if tip and expl else expl or tip or ""


def load_groups(subject, level, banks_dir, english_dir, suffix=""):
    """Grouped sets for a section; suffix "_2" reads the second generated set bank (only blocks that ask for it)."""
    path = Path(english_dir) / f"rc_{level}.json" if subject == "english" else Path(banks_dir) / f"groups_{level}{suffix}.json"
    if not path.exists():
        return []
    sets = [s for s in json.loads(path.read_text()) if s["subject"] == subject]
    for s in sets:
        if len(s["questions"]) != GROUP_SIZE:
            sys.exit(f"{path}: set {s['id']} has {len(s['questions'])} questions, expected {GROUP_SIZE}")
    return sets


GA_KEYS = {"topic", "level", "question", "options", "answer", "explanation"}


def load_ga_bank(subject, ga_dir=None, more=False, skip=(), sub=None):
    """Every hand-written question of a subject bank, all levels, in a fixed order (files by name). more=True gives
    the second bank in <subject>/more/ instead: it forms quizzes after the existing ones (or joins practice only when
    there aren't enough for a full set), so adding to it never changes a published quiz. Each question may appear in
    only one of the two. sub="<folder>" reads an extra block in <subject>/<folder>/ that only the exams naming it use
    (e.g. banking/rbi-extra for RBI Grade A); it may not repeat a question of the first or second bank either."""
    root = Path(ga_dir or GA_DIR) / subject
    out, seen = [], set()
    if more or sub:  # questions already in the earlier banks count as seen, so a repeat stops the build
        seen = {question_id(subject, q) for q in load_ga_bank(subject, ga_dir, skip=skip)}
        if sub:
            seen |= {question_id(subject, q) for q in load_ga_bank(subject, ga_dir, more=True, skip=skip)}
    folder = root / sub if sub else root / "more" if more else root
    for path in sorted(folder.glob("*.json")):
        if path.name in skip:
            continue
        for n, q in enumerate(json.loads(path.read_text())):
            where = f"{path} #{n + 1}"
            if not GA_KEYS <= set(q) <= GA_KEYS | {"needsReview"}:
                sys.exit(f"{where}: keys must be {sorted(GA_KEYS)} plus optional needsReview")
            opts = q["options"]
            if len(opts) != 4 or len(set(opts)) != 4 or not all(isinstance(o, str) and o.strip() for o in opts):
                sys.exit(f"{where}: needs 4 distinct non-empty options")
            if not isinstance(q["answer"], int) or not 0 <= q["answer"] < 4:
                sys.exit(f"{where}: answer must be 0-3")
            if q["level"] not in {lv for lv, _ in LEVELS}:
                sys.exit(f"{where}: level must be easy, medium or hard")
            qid = question_id(subject, q)
            if qid in seen:
                sys.exit(f"{where}: duplicate question")
            seen.add(qid)
            out.append(q)
    return out


# General Awareness for RBI Grade A: one all-India mix of these hand-written subject banks (each question keeps its
# own subject id, so the mix never changes an existing question's id). Andhra-only files are left out.
GK_MIX_SUBJECTS = ("banking", "economy", "polity", "geography", "history", "science-tech")
ANDHRA_ONLY = ("ap-economy.json", "andhra-pradesh.json")


def _text_key(q):
    return " ".join("".join(c for c in q["question"].lower() if c.isalnum() or c.isspace()).split())


def load_mix(level, ga_dir=None, more=False, taken=()):
    """The mix for one level: the first bank of each subject, or its more/ banks (more=True). Questions already in
    `taken` (by question text) are skipped, so the two blocks never repeat each other."""
    out, seen = [], set(taken)
    for sub in GK_MIX_SUBJECTS:
        for q in load_ga_bank(sub, ga_dir, more=more, skip=ANDHRA_ONLY):
            if q["level"] != level or _text_key(q) in seen:
                continue
            seen.add(_text_key(q))
            out.append({**q, "_subject": sub})
    return out


def load_ga_extra(ref, level, ga_dir=None):
    """An extra hand-written block named "ga:<subject>/<folder>" in leftoverBlocks, for one level, tagged with its
    subject. Questions whose text is already in the GK mix are left out."""
    subject, folder = ref[len("ga:"):].split("/")
    taken = {_text_key(q) for q in load_mix(level, ga_dir) + load_mix(level, ga_dir, more=True)}
    return [{**q, "_subject": subject} for q in load_ga_bank(subject, ga_dir, sub=folder)
            if q["level"] == level and _text_key(q) not in taken]


def load_more(name, level, banks_dir, extra_pool, english_dir=None, ga_dir=None):
    """The second English or hand-written bank, the exam's slice of a second Quant/Reasoning bank, or []."""
    if name == GK_MIX:
        return load_mix(level, ga_dir, more=True, taken={_text_key(q) for q in load_mix(level, ga_dir)})
    if name in GA_SUBJECTS:
        return [q for q in load_ga_bank(name, ga_dir, more=True) if q["level"] == level]
    if name == "english":
        path = Path(english_dir) / "more" / f"{level}.json" if english_dir else None
        return json.loads(path.read_text()) if path and path.exists() else []
    if name not in MORE_BANKS or extra_pool is None:
        return []
    return generated_slice(name, level, banks_dir, extra_pool, "_2")


def generated_slice(name, level, banks_dir, ref, default_suffix="", size=POOL_SIZE):
    """One POOL_SIZE slice of a generated bank. `ref` is a slice number in the bank named by default_suffix ("" for
    the main bank, "_2" for the second), or (suffix, number) to name the bank, e.g. ("_3", 1)."""
    suffix, k = ref if isinstance(ref, tuple) else (default_suffix, ref)
    bank = json.loads((Path(banks_dir) / f"{name}_{level}{suffix}.json").read_text())
    if len(bank) < (k + 1) * size:
        sys.exit(f"{name}_{level}{suffix}: no slice {k} of {size} (bank has {len(bank)}); add pools in gen_banks.py")
    return bank[k * size:(k + 1) * size]


def load_english_more2(level, english_dir):
    """The third English block (scripts/english_bank/more2/<level>.json), or [] when there isn't one yet."""
    path = Path(english_dir) / "more2" / f"{level}.json"
    return json.loads(path.read_text()) if path.exists() else []


def load_bank(name, level, banks_dir, english_dir, pool=0, ga_dir=None):
    """The whole English, Computer or Banking bank, or the exam's slice of a generated bank."""
    if name == "english":
        return json.loads((Path(english_dir) / f"{level}.json").read_text())
    if name == GK_MIX:
        return load_mix(level, ga_dir)
    if name in OIR_BANKS:  # scripts/gen_oir.py: the whole bank, as for English
        return json.loads((Path(banks_dir) / f"{name.replace('-', '_')}_{level}.json").read_text())
    if name in GA_SUBJECTS:
        return [q for q in load_ga_bank(name, ga_dir) if q["level"] == level]
    return generated_slice(name, level, banks_dir, pool)


FIXED_MARKERS = ("No error", "No improvement", "Part (", "conclusion", "None of", "All of", "Both ")


def is_fixed_order(q):
    """Options whose order carries meaning (error parts, orderings, 'none of these')."""
    opts = q["options"]
    return (any(m in o for o in opts for m in FIXED_MARKERS)
            or all(o.isalpha() and o.isupper() and len(o) <= 5 for o in opts))


def balance_answers(bank, rng):
    """Spread correct answers evenly over A-D by swapping options (skips fixed-order questions)."""
    free = [q for q in bank if not is_fixed_order(q)]
    rng.shuffle(free)
    for n, q in enumerate(free):
        target = n % 4
        if q["answer"] != target:
            o = q["options"]
            o[q["answer"]], o[target] = o[target], o[q["answer"]]
            q["answer"] = target


# Last published prelims cutoffs, General category, for the reference line on mock results. They vary by
# state, so each gives the range and a few large states. From coaching sites that copy the scorecard figures
# (no official consolidated notice exists); check the official result for your state and category.
# Only add figures with a source. Researched 17 Oct 2026.
CUTOFFS = {
    ("ibps-clerk", "prelims"): {
        "cycle": "2025", "outOf": 100, "low": 45.25, "lowState": "Gujarat", "high": 86.5, "highState": "Chandigarh",
        "states": {"Uttar Pradesh": 69.75, "Bihar": 61.25, "Maharashtra": 46, "Karnataka": 46},
        "sources": ["https://www.adda247.com/jobs/ibps-clerk-cut-off/", "https://www.careerpower.in/ibps-clerk-cut-off.html"],
    },
    ("sbi-clerk", "prelims"): {
        "cycle": "2025-26", "outOf": 100, "low": 52, "lowState": "Tamil Nadu", "high": 81.75, "highState": "Jammu & Kashmir",
        "states": {"Uttar Pradesh": 79.5, "West Bengal": 81.5, "Maharashtra": 65.5},
        "sources": ["https://www.adda247.com/jobs/sbi-clerk-cut-off/", "https://www.mahendras.org/blogs/sbi-clerk-previous-year-cut-off"],
    },
    ("rrb-clerk", "prelims"): {
        "cycle": "2025", "outOf": 80, "low": 48.5, "lowState": "Mizoram", "high": 77.5, "highState": "Punjab",
        "states": {"Uttar Pradesh": 71.75, "Maharashtra": 73.5, "Tamil Nadu": 62.5, "Karnataka": 58.25},
        "sources": ["https://www.practicemock.com/rrb-clerk-cut-offs/", "https://www.careerpower.in/ibps-rrb-clerk-cut-off.html"],
    },
}


def meta(s):
    return {"id": s["id"], "name": s["name"], "questions": s["questions"], "marks": s["marks"],
            "minutes": s["minutes"], "note": s["note"]}


def make_quizzes(s, level, level_name, key, seed, bank, all_sets, count, first, out, keys, used, required=False,
                 rest=None):
    """`count` quizzes of section `s` from `bank`, numbered from `first`, shuffled with `seed`. Writes the public
    files and their answer keys; returns the index entries and the group sets used. Without enough questions it
    stops the build (required) or returns no quizzes (an optional second bank). A `rest` list receives the questions
    of `bank` that no quiz used, for a later leftover block."""
    rng = random.Random(seed)
    sets = rng.sample(all_sets, count) if len(all_sets) >= count else []
    single = s["questions"] - (GROUP_SIZE if sets else 0)
    need = single * count
    if len(bank) < need:
        if required:
            sys.exit(f"{key}: need {need}, bank has {len(bank)}")
        if rest is not None:
            rest.extend(bank)
        return [], set()
    balance_answers(bank, rng)
    rng.shuffle(bank)
    quizzes = []
    for k in range(count):
        n = first + k
        chunk = [(edited(q.get("_subject", s["bank"]), q), None) for q in bank[k * single:(k + 1) * single]]
        if sets:
            g = group_meta(s["bank"], sets[k])
            chunk += [(edited(s["bank"], q, g), g) for q in sets[k]["questions"]]
        rel = f"{key}-{n}.json"
        qs = [published(q.get("_subject", s["bank"]), level, q, g) for q, g in chunk]
        used.update(q["id"] for q in qs)
        keys[rel] = {"ids": [q["id"] for q in qs], "answers": [q["answer"] for q, _ in chunk],
                     "explanations": [with_tip(q.get("_subject", s["bank"]), q) for q, _ in chunk]}
        hidden = [i for i, (q, _) in enumerate(chunk) if q.get("hidden")]
        if hidden:  # still in the paper (the section needs its count), left out of practice pools
            keys[rel]["hidden"] = hidden
        if any(q.get("hi") for q, _ in chunk):
            keys[rel]["hiExplanations"] = [hi_explanation(q) for q, _ in chunk]
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(json.dumps(qs, indent=1, ensure_ascii=False) + "\n")
        quizzes.append({"id": f"{level}-{n}", "title": f"{level_name} Quiz {n}", "file": rel})
    if rest is not None:
        rest.extend(bank[need:])
    return quizzes, {g["id"] for g in sets}


def main(banks_dir, english_dir, data_dir, keys_path, ga_dir=None):
    out = Path(data_dir)
    keys = {}
    for exam in EXAMS:  # drop stale output of earlier layouts
        shutil.rmtree(out / exam["id"], ignore_errors=True)
    index = {"negativeMarking": 0.25, "exams": []}
    used = set()
    for n_exam, exam in enumerate(EXAMS):
        pool = exam.get("pool", n_exam)
        per_level = exam.get("quizzesPerLevel", QUIZZES_PER_LEVEL)
        entry = {k: exam[k] for k in ("id", "name", "description")}
        if "negativeMarking" in exam:  # the exam's own penalty; otherwise index["negativeMarking"]
            entry["negativeMarking"] = exam["negativeMarking"]
        entry["stages"] = []
        for stage in exam["stages"]:
            st = {"id": stage["id"], "name": stage["name"], "sections": [],
                  "unavailable": [meta(u) for u in stage["unavailable"]]}
            cutoff = CUTOFFS.get((exam["id"], stage["id"]))
            if cutoff:
                total = sum(x["marks"] for x in stage["sections"])
                if cutoff["outOf"] != total:
                    sys.exit(f"{exam['id']}/{stage['id']}: cutoff is out of {cutoff['outOf']} but the stage has {total} marks")
                st["cutoff"] = cutoff
            for s in stage["sections"]:
                s_entry = meta(s)
                s_entry["levels"] = []
                for level, level_name in LEVELS:
                    bank = load_bank(s["bank"], level, banks_dir, english_dir, pool, ga_dir)
                    key = f"{exam['id']}/{stage['id']}/{s['id']}/{level}"
                    all_sets = load_groups(s["bank"], level, banks_dir, english_dir)
                    # Block 1 is the original bank, exactly as before; block 2 (a second bank) adds quizzes after
                    # it with its own seed, so earlier quizzes, mocks and saved scores never change.
                    rests = {"first": [], "more": []}  # questions each block left unused, for leftoverBlocks
                    quizzes, taken = make_quizzes(s, level, level_name, key, key, bank, all_sets, per_level, 1,
                                                  out, keys, used, required=True, rest=rests["first"])
                    more = load_more(s["bank"], level, banks_dir, exam.get("extraPool"), english_dir, ga_dir)
                    taken_all = set(taken)
                    if more and exam.get("moreQuizzes"):
                        spare = [g for g in all_sets if g["id"] not in taken_all]
                        extra, taken2 = make_quizzes(s, level, level_name, key, f"{key}#2", more, spare,
                                                     exam["moreQuizzes"], per_level + 1, out, keys, used,
                                                     rest=rests["more"])
                        quizzes += extra
                        taken_all |= taken2
                    # A third English block, for exams with extra English quizzes (RRB Clerk: quizzes 11-15).
                    if exam.get("englishThirdQuizzes") and s["bank"] == "english":
                        third_en = load_english_more2(level, english_dir)
                        if third_en:
                            rests["third"] = []
                            extra, _ = make_quizzes(s, level, level_name, key, f"{key}#4", third_en, [],
                                                    exam["englishThirdQuizzes"], len(quizzes) + 1, out, keys, used,
                                                    rest=rests["third"])
                            quizzes += extra
                    # A third block (a fourth generated bank), for exams that need more Quant and Reasoning quizzes.
                    # Each generated block: a slice of <name>_<level><suffix>.json, `quizzes` quizzes, in the listed stages
                    # only (all stages when "stages" is absent). Blocks run in order, so earlier quizzes never move.
                    for blk in exam.get("generatedBlocks", []):
                        if s["bank"] not in MORE_BANKS or ("stages" in blk and stage["id"] not in blk["stages"]):
                            continue
                        block = generated_slice(s["bank"], level, banks_dir, (blk["suffix"], blk["slice"]),
                                                size=blk.get("size", POOL_SIZE))
                        pool_sets = load_groups(s["bank"], level, banks_dir, english_dir, blk["groups"]) \
                            if blk.get("groups") else all_sets
                        spare = [g for g in pool_sets if g["id"] not in taken_all]
                        extra, taken_blk = make_quizzes(s, level, level_name, key, f"{key}{blk['seed']}", block, spare,
                                                        blk["quizzes"], len(quizzes) + 1, out, keys, used)
                        quizzes += extra
                        taken_all |= taken_blk
                    # Leftover blocks: quizzes after all the others, from the questions block 1 ("first") or block 2
                    # ("more") of this section did not use, so no question repeats inside the section. Each has its own
                    # seed and runs in the listed order, so adding one never moves an earlier quiz.
                    for blk in exam.get("leftoverBlocks", []):
                        if blk["bank"] != s["bank"]:
                            continue
                        froms = blk["from"] if isinstance(blk["from"], list) else [blk["from"]]
                        for f in froms:  # an extra hand-written block joins on first use
                            if f not in rests:
                                rests[f] = load_ga_extra(f, level, ga_dir)
                        left = [q for f in froms for q in rests[f]]
                        spare = [g for g in all_sets if g["id"] not in taken_all] if blk.get("sets") else []
                        rest = []
                        extra, taken_blk = make_quizzes(s, level, level_name, key, f"{key}{blk['seed']}", left, spare,
                                                        blk["quizzes"], len(quizzes) + 1, out, keys, used,
                                                        required=True, rest=rest)
                        for f in froms:  # what this block left is what later leftover blocks may use
                            rests[f] = []
                        rests[froms[0]] = rest
                        quizzes += extra
                        taken_all |= taken_blk
                    s_entry["levels"].append({"id": level, "name": level_name, "quizzes": quizzes})
                st["sections"].append(s_entry)
            entry["stages"].append(st)
        index["exams"].append(entry)

    write_extra(out, used, banks_dir, english_dir)
    java_quizzes = json.loads((out / "java" / "quizzes.json").read_text())
    index["exams"].append({
        "id": "java", "name": "Java Practice", "description": "Untimed Java practice quizzes.",
        "stages": [{"id": "practice", "name": "Practice", "unavailable": [], "sections": [{
            "id": "java", "name": "Java", "questions": None, "marks": None, "minutes": None, "note": None,
            "levels": [{"id": q["id"], "name": q["title"].replace(" Questions", ""),
                        "quizzes": [{"id": q["id"], "title": q["title"], "file": q["file"]}]}
                       for q in java_quizzes]}]}],
    })
    (out / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    keys_file = Path(keys_path)
    keys_file.parent.mkdir(parents=True, exist_ok=True)
    keys_file.write_text(json.dumps({"negativeMarking": index["negativeMarking"], "quizzes": keys},
                                    separators=(",", ":"), ensure_ascii=False, sort_keys=True) + "\n")
    check_ids(out, index)
    print(f"built {len(EXAMS)} exams + java into {out}")


def with_answer(p, answer, explanation, hi_expl=None):
    """A published question plus its answer, for the practice pools (which work offline)."""
    out = {**p, "answer": answer, "explanation": explanation}
    if hi_expl:
        out["hi"] = {**p["hi"], "explanation": hi_expl}
    return out


def write_extra(out, used, banks_dir, english_dir):
    """Questions of the original banks (slice 0, which older builds used for every exam) that no quiz uses now."""
    extra = []
    for subject in ("english", "quant", "reasoning") + OIR_BANKS:
        for level, _ in LEVELS:
            for q in load_bank(subject, level, banks_dir, english_dir):
                q = edited(subject, q)
                p = published(subject, level, q)
                if p["id"] not in used and not q.get("hidden"):
                    used.add(p["id"])
                    extra.append(with_answer(p, q["answer"], with_tip(subject, q), hi_explanation(q)))
    for level, _ in LEVELS:
        for q in load_more("english", level, banks_dir, None, english_dir) + load_english_more2(level, english_dir):
            q = edited("english", q)
            p = published("english", level, q)
            if p["id"] not in used and not q.get("hidden"):
                used.add(p["id"])
                extra.append(with_answer(p, q["answer"], with_tip("english", q), hi_explanation(q)))
    (out / "practice-extra.json").write_text(json.dumps(extra, indent=1, ensure_ascii=False) + "\n")


def check_ids(out, index):
    """The same id must always mean the same question, or saved answers would point at the wrong one."""
    seen = {}
    for exam in index["exams"]:
        for stage in exam["stages"]:
            for section in stage["sections"]:
                for level in section["levels"]:
                    for quiz in level["quizzes"]:
                        for q in json.loads((out / quiz["file"]).read_text()):
                            key = (q["subject"], json.dumps(q.get("group", {}).get("setup"), sort_keys=True),
                                   q["question"], tuple(sorted(q["options"])))
                            if seen.setdefault(q["id"], key) != key:
                                sys.exit(f"id clash: {q['id']} in {quiz['file']}")


if __name__ == "__main__":
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    main(*sys.argv[1:6])
