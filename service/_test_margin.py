"""Tests for Talk's margin (item 7, November 23): the sections Talk is given, built from the five questions measured
on November 23, then the margin read from settings.py, then the two prompts' new lines. Search and the glossary are
stand-ins, so no model runs, Qdrant is not searched and no record is opened."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

S, P, rb = core.S, core.P, core.rb
rb.load_key_terms = lambda path=None: ["repulsor"]
results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def meaning(*pairs):
    return [{"text": "text of " + cid, "score": score, "found_by": ["meaning"], "metadata": {"chunk_id": cid}}
            for score, cid in pairs]


def given(meaning_results, keyword_only=()):
    chosen, covered, best = core.talk_material(meaning_results, list(keyword_only))
    return [e["metadata"]["chunk_id"] for e in chosen], covered, round(best, 3)


RELATIVITY = meaning((0.417, "physics#models"), (0.343, "physics#what"), (0.300, "field#move"),
                     (0.291, "self#record"), (0.274, "physics#example"))
check("M1 relativity: the off-topic section 0.117 below the best is left out; the question is still covered",
      given(RELATIVITY) == (["physics#models", "physics#what"], True, 0.417))
check("M2 What can you do?: the three Reflecting sections, all within 0.08 of the best, are given",
      given(meaning((0.638, "principles#move"), (0.608, "knows#what"), (0.559, "principles#teaching"),
                    (0.166, "tacit#visible"), (0.155, "tacit#vocabulary")))[0]
      == ["principles#move", "knows#what", "principles#teaching"])
check("M3 trust and M4 observe keep their three sections, at most three as before",
      given(meaning((0.686, "trust#earned"), (0.651, "knows#what"), (0.633, "knows#stops"),
                    (0.552, "social#trust"), (0.462, "vetting#label")))[0] == ["trust#earned", "knows#what", "knows#stops"]
      and given(meaning((0.606, "observation#move"), (0.560, "observation#what"), (0.546, "glossary#observation"),
                        (0.538, "physics#observer"), (0.527, "physics#what")))[0]
      == ["observation#move", "observation#what", "glossary#observation"])
check("M5 flat scores, like the repulsor question, are all within the margin, so all three are given as before",
      given(meaning((0.265, "field#revisit"), (0.242, "traditional#vocabulary"), (0.238, "glossary#steering"),
                    (0.236, "knows#checks"), (0.234, "heuristics#record")))[0]
      == ["field#revisit", "traditional#vocabulary", "glossary#steering"])
hit = {"text": "a repulsor is a forbidden state", "score": None, "found_by": ["keyword:repulsor"],
       "metadata": {"chunk_id": "glossary#steering"}}
check("M6 a defined-term hit is given first, and the margin never removes it",
      given(meaning((0.600, "best#one"), (0.300, "far#below")), [hit]) == (["glossary#steering", "best#one"], True, 0.6)
      and given(meaning((0.200, "weak#one")), [hit])[0] == ["glossary#steering"])
check("M7 the margin is read from settings.py when Talk chooses",
      S.TALK_MARGIN == 0.10 and given(RELATIVITY)[0] == ["physics#models", "physics#what"])
S.TALK_MARGIN = 0.20
wider = given(RELATIVITY)[0]
S.TALK_MARGIN = 0.10
check("M8 a wider margin in settings lets the third section back in", wider == ["physics#models", "physics#what", "field#move"])
check("M9 the familiarity dial is judged as before, on the best score", core.familiarity(RELATIVITY, []) == "high")
covered_prompt = P.TALK_COVERED.format(material="M", gist="G", earlier="", question="Q")
general_prompt = P.TALK_GENERAL.format(gist="G", earlier="", question="Q")
check("M10 both prompts begin with the answer and write about Reflecting in the third person, by name; the note stays "
      "for the model alone",
      all("Begin with the answer itself" in p and "write about Reflecting in the third person, by name" in p
          and "Speak of Reflecting by name" not in p and "for you alone" in p for p in (covered_prompt, general_prompt))
      and "plain statements of its content" in covered_prompt)

failed = [name for name, ok in results if not ok]
print("\n%d of %d assertions passed" % (len(results) - len(failed), len(results)))
if failed:
    print("FAILED:", failed)
