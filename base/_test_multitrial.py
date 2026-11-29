import os
import sys

sys.path.insert(0, os.path.expanduser("~/reflecting/base"))
import reflecting_base as rb

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def run_with(scores):
    """Runs the multi-trial check with a stand-in scorer that returns the given scores in order."""
    sequence = iter(scores)
    original = rb.evaluate_reliability
    rb.evaluate_reliability = lambda topic, content, retrieved_content=None: {"reliability": next(sequence)}
    try:
        return rb.evaluate_reliability_multi_trial("t", "content", trials=len(scores))
    finally:
        rb.evaluate_reliability = original


# M1 the S5 hole: one good score and four unscored trials must not recommend certification
r = run_with([0.9, None, None, None, None])
check("M1 1 scored + 4 unscored -> not recommended, pass_rate 0.2, unscored 4",
      r["recommend_certification"] is False and r["pass_rate"] == 0.2 and r["unscored_trials"] == 4)

# M2 five good scores still recommend
r = run_with([0.9, 0.9, 0.9, 0.9, 0.9])
check("M2 5 good scores -> recommended, pass_rate 1.0, unscored 0",
      r["recommend_certification"] is True and r["pass_rate"] == 1.0 and r["unscored_trials"] == 0)

# M3 four good and one unscored meets the 0.8 bar exactly
r = run_with([0.9, 0.9, 0.9, 0.9, None])
check("M3 4 good + 1 unscored -> pass_rate 0.8, recommended", r["pass_rate"] == 0.8 and r["recommend_certification"] is True)

# M4 three good and two unscored falls below the bar
r = run_with([0.9, 0.9, 0.9, None, None])
check("M4 3 good + 2 unscored -> pass_rate 0.6, not recommended",
      r["pass_rate"] == 0.6 and r["recommend_certification"] is False)

# M5 nothing scored at all
r = run_with([None, None, None, None, None])
check("M5 all unscored -> not recommended, unscored 5",
      r["recommend_certification"] is False and r["unscored_trials"] == 5)

# M6 low scores fail as before
r = run_with([0.5, 0.5, 0.5, 0.5, 0.5])
check("M6 5 low scores -> pass_rate 0.0, not recommended",
      r["pass_rate"] == 0.0 and r["recommend_certification"] is False)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
