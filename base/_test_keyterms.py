import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reflecting_base as rb

ATTRACTOR = ("Attractor — In prompt design, an attractor is a target state the model moves toward, "
             "produced by positive instructions.")
REPULSOR = ("Repulsor — In prompt design, a repulsor is a forbidden state the model moves away from, "
            "produced by negative restrictions.")
CONTENT = [{"text": ATTRACTOR}, {"text": REPULSOR}]
TERMS = ["Attractor", "Repulsor", "Negation parity"]
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def one(sentence, quote, terms=TERMS):
    return rb.verify_candidate("prompt design", [{"sentence": sentence, "quote": quote}], "retrieved",
                               CONTENT, key_terms=terms)


swap = one("A repulsor is a desired state the model moves toward, produced by positive instructions.", ATTRACTOR)
item = swap["items"][0]
check("K1 a repulsor sentence on the attractor quote is refused for the missing term",
      swap["status"] == "refused" and item["checks"]["key_term_containment"] is False
      and "key_term_not_in_quote" in item["decisive"] and item["terms_missing"] == ["Repulsor"])

true = one("An attractor is a target state the model moves toward, produced by positive instructions.", ATTRACTOR)
check("K2 a faithful attractor sentence passes all eight checks",
      true["status"] == "certifiable" and len(true["checks_run"]) == 8
      and all(v is True for v in true["items"][0]["checks"].values()))

plural = rb.key_term_containment("Attractors pull the model toward a state.", ATTRACTOR, TERMS)
check("K3 a plural term is matched in the quote", plural == (True, []))

plain = rb.key_term_containment("The model moves toward a target state.", ATTRACTOR, TERMS)
check("K4 a sentence with no defined term passes the check", plain == (True, []))

two_word = rb.key_term_containment("Negation parity compares negation words.", ATTRACTOR, TERMS)
check("K5 a two-word term missing from the quote is caught", two_word == (False, ["Negation parity"]))

saved = rb.KEY_TERMS_FILE
rb._key_terms_cache.clear()
missing_list = rb.load_key_terms("/nonexistent/glossary.md")
none_case = rb.key_term_containment("An attractor is a target state.", ATTRACTOR, None if missing_list is None else missing_list)
check("K6 an unreadable glossary gives no term list", missing_list is None)
rb._key_terms_cache.clear()

orig_loader = rb.load_key_terms
rb.load_key_terms = lambda path=None: None
unread = rb.verify_candidate("prompt design", [{"sentence": "An attractor is a target state the model moves toward, "
                                                "produced by positive instructions.", "quote": ATTRACTOR}],
                             "retrieved", CONTENT)
rb.load_key_terms = orig_loader
check("K7 with no term list the check is not scored, so nothing is certifiable",
      unread["items"][0]["checks"]["key_term_containment"] is None and unread["status"] != "certifiable")

loaded = rb.load_key_terms()
check("K8 the real glossary loads and includes Repulsor and Attractor",
      bool(loaded) and "Repulsor" in loaded and "Attractor" in loaded)

failed = [n for n, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
