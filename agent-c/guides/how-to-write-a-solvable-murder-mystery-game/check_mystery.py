#!/usr/bin/env python3
"""check_mystery.py - is your murder mystery party game fair and solvable?

Model: a suspect can be the killer only with MOTIVE, MEANS and OPPORTUNITY.
Each clue card either clears one suspect on one of those three factors
("clears") or points at the killer ("points").

Checks:
  1. exactly one suspect is left once every clue is read (solvable);
  2. the case is not solved too early (round 1 clears at most one suspect,
     and at least one innocent is still open before the last round);
  3. every innocent is cleared by at least two cards, so one forgotten card
     doesn't break the evening;
  4. no card clears the killer (contradiction);
  5. at least two cards point at the real killer, so the accusation rests
     on evidence, not only on elimination.

Usage:
  python3 check_mystery.py                    # runs the built-in example
  python3 check_mystery.py my_game.json       # checks your own game
Exit code 0 = PASS, 1 = NEEDS WORK, 2 = bad input file.

License: MIT. From Midwinter Mysteries. Method explained in the guide
https://atelier10e.github.io/agents-web/agent-c/guides/how-to-write-a-solvable-murder-mystery-game/
"""
import json
import sys

FACTORS = ("motive", "means", "opportunity")
KINDS = ("clears", "points")

EXAMPLE = {
    "suspects": ["Ada", "Ben", "Cleo", "Dev"],
    "killer": "Cleo",
    "clues": [
        {"id": "R1-a", "round": 1, "kind": "clears", "suspect": "Ada", "factor": "opportunity", "text": "Phone log: Ada was on a video call from 20:30 to 21:00."},
        {"id": "R1-b", "round": 1, "kind": "points", "suspect": "Cleo", "factor": "means", "text": "The cocoa tin is kept on the top shelf; only Cleo has the step-stool key."},
        {"id": "R2-a", "round": 2, "kind": "clears", "suspect": "Ben", "factor": "opportunity", "text": "Snow tracks: Ben walked to the woodshed at 20:35 and back at 20:55."},
        {"id": "R2-b", "round": 3, "kind": "clears", "suspect": "Dev", "factor": "motive", "text": "The will: Dev inherits nothing and loses his job if the victim dies."},
        {"id": "R2-c", "round": 2, "kind": "clears", "suspect": "Ada", "factor": "motive", "text": "Bank letter: the loan Ada owed was repaid in November."},
        {"id": "R3-a", "round": 3, "kind": "clears", "suspect": "Ben", "factor": "means", "text": "Ben is allergic to almonds and never touches the almond cocoa."},
        {"id": "R3-b", "round": 3, "kind": "clears", "suspect": "Dev", "factor": "opportunity", "text": "Dev was mending the fuse box with the cook from 20:30 to 20:50."},
        {"id": "R3-c", "round": 3, "kind": "points", "suspect": "Cleo", "factor": "motive", "text": "Torn page of the will: Cleo was about to be written out."},
    ],
}


def validate(game):
    """Return a list of input errors (empty if the file is usable)."""
    errors = []
    suspects = game.get("suspects")
    if not isinstance(suspects, list) or len(suspects) < 2:
        return ["'suspects' must be a list of at least 2 names."]
    if game.get("killer") not in suspects:
        errors.append("'killer' must be one of the suspects.")
    for i, c in enumerate(game.get("clues", [])):
        where = f"clue #{i + 1} ({c.get('id', '?')})"
        if c.get("kind") not in KINDS:
            errors.append(f"{where}: kind must be one of {KINDS}.")
        if c.get("suspect") not in suspects:
            errors.append(f"{where}: unknown suspect {c.get('suspect')!r}.")
        if c.get("factor") not in FACTORS:
            errors.append(f"{where}: factor must be one of {FACTORS}.")
        if not isinstance(c.get("round"), int):
            errors.append(f"{where}: round must be an integer.")
    if not game.get("clues"):
        errors.append("'clues' is empty.")
    return errors


def open_suspects(suspects, clues):
    cleared = {(c["suspect"], c["factor"]) for c in clues if c["kind"] == "clears"}
    return [s for s in suspects if not any((s, f) in cleared for f in FACTORS)]


def check(game, verbose=True):
    suspects, killer, clues = game["suspects"], game["killer"], game["clues"]
    problems = []
    final = open_suspects(suspects, clues)
    if final != [killer]:
        problems.append(f"After every clue, open suspects are {final}, expected only {killer}.")
    rounds = sorted({c["round"] for c in clues})
    for r in rounds:
        left = open_suspects(suspects, [c for c in clues if c["round"] <= r])
        if verbose:
            print(f"  after round {r}: {len(left)} open {left}")
        if r == rounds[0] and len(rounds) > 1 and len(left) < len(suspects) - 1:
            problems.append(f"Solved too early: round {r} clears more than one suspect.")
        if len(rounds) > 2 and r == rounds[-2] and left == [killer]:
            problems.append(f"Solved before the last round: only {killer} is open after round {r}, so round {rounds[-1]} adds no suspense.")
    for s in suspects:
        if s == killer:
            continue
        n = sum(1 for c in clues if c["kind"] == "clears" and c["suspect"] == s)
        if n < 2:
            problems.append(f"{s} is cleared by only {n} card(s): add a second, independent one.")
    if any(c["kind"] == "clears" and c["suspect"] == killer for c in clues):
        problems.append(f"A card clears the killer {killer}: contradiction.")
    pointing = sum(1 for c in clues if c["kind"] == "points" and c["suspect"] == killer)
    if pointing < 2:
        problems.append(f"Only {pointing} card(s) point at {killer}: add positive evidence.")
    return problems


def main(argv):
    if len(argv) > 1:
        try:
            with open(argv[1], encoding="utf-8") as f:
                game = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"Cannot read {argv[1]}: {e}")
            return 2
    else:
        print("No file given: checking the built-in example.")
        game = EXAMPLE
    errors = validate(game)
    if errors:
        for e in errors:
            print("  INPUT ERROR:", e)
        return 2
    problems = check(game)
    for p in problems:
        print("  PROBLEM:", p)
    print("PASS: fair and solvable" if not problems else f"NEEDS WORK ({len(problems)} problem(s))")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
