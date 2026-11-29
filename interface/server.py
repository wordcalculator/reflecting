"""Reflecting test bench: the Flask page on 127.0.0.1:5100.
This file is web plumbing only. The rules (questions, scope, search, the gate, the trust rule,
approval and the record) live in service/core.py, so the PyQt6 window and this page share them.
Here: routes, turning refusals into HTTP status codes, and running each question in the background."""
import argparse
import os
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/reflecting/service"))

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

import core
import settings as S

# The modules stay reachable here under their old names, so tests that place stand-ins on them still work.
rb, rt, pr, mc = core.rb, core.rt, core.pr, core.mc

HOST = "127.0.0.1"
PORT = 5100
SCRATCH_DB = S.SCRATCH_DB
LIVE_DB = S.LIVE_DB
STAGES = S.STAGES
GROUPS = S.GROUPS
GROUPED_STAGES = S.GROUPED_STAGES

app = Flask(__name__)
CORS(app, origins=[f"http://{HOST}:{PORT}", f"http://localhost:{PORT}"])

MODE = {"name": "scratch", "db": SCRATCH_DB}
SERVICE = {"svc": None}
SERVICE_LOCK = threading.Lock()

# The HTTP status for each refusal named in service/CONTRACT.md.
STATUS = {
    "empty_question": 400, "question_too_long": 400, "unknown_stage": 400, "unknown_group": 400,
    "group_needs_drafts": 400, "web_disabled": 400, "unknown_sentence": 400,
    "unknown_answer": 404, "unknown_record": 404, "unknown_conversation": 404,
    "not_waiting": 409, "not_for_the_record": 409, "no_sentences": 409,
    "gate_refused": 409, "source_not_cleared": 409,
    "busy": 429,
    "certification_failed": 500, "retrieval_failed": 500, "model_unavailable": 503,
}


def service():
    """The service this page uses. main() opens it explicitly. When the page is loaded without main()
    (as the tests do), it opens on the record rt.DB_PATH names, except that the live record is replaced
    by the scratch record unless live mode was chosen: the service itself refuses the live record otherwise."""
    with SERVICE_LOCK:
        if SERVICE["svc"] is None:
            path = rt.DB_PATH
            if MODE["name"] != "live" and os.path.realpath(path) == os.path.realpath(LIVE_DB):
                path = SCRATCH_DB
            SERVICE["svc"] = core.open_service(path, MODE["name"])
        return SERVICE["svc"]


class _WorkSlot:
    """The one working slot, under the name tests have always used (WORK_LOCK). The slot itself
    belongs to the service; this only passes acquire and release through to it."""

    def acquire(self, blocking=True):
        return service()._work.acquire(blocking)

    def release(self):
        service()._work.release()


WORK_LOCK = _WorkSlot()

def refusal(e):
    return jsonify(error=e.text), STATUS.get(e.name, 400)


def draft_view(view):
    """The service's answer under the names this page has always used."""
    view = dict(view)
    view["draft_id"] = view.pop("answer_id")
    view.pop("care", None)
    return view


@app.get("/")
def index():
    return send_from_directory(HERE, "index.html")


@app.get("/api/info")
def api_info():
    info = service().info()
    return jsonify(mode=MODE["name"], db=MODE["db"], stages=info["stages"], groups=info["groups"],
                   grouped_stages=info["grouped_stages"], cleared_trust=info["cleared_trust"])


@app.post("/api/explore")
def api_explore():
    body = request.get_json(silent=True) or {}
    try:
        return jsonify(service().explore(body.get("question"), body.get("stage"), body.get("group") or None))
    except core.Refusal as e:
        return refusal(e)


@app.post("/api/ask")
def api_ask():
    body = request.get_json(silent=True) or {}
    svc = service()
    try:
        answer_id = svc.start_ask(body.get("question"), body.get("stage"), body.get("group") or None)
    except core.Refusal as e:
        return refusal(e)
    threading.Thread(target=svc.finish_ask, args=(answer_id,), daemon=True).start()
    return jsonify(draft_id=answer_id)


@app.get("/api/draft/<draft_id>")
def api_draft(draft_id):
    try:
        return jsonify(draft_view(service().get_answer(draft_id)))
    except core.Refusal as e:
        return refusal(e)


@app.post("/api/draft/<draft_id>/decide")
def api_decide(draft_id):
    body = request.get_json(silent=True) or {}
    decision = body.get("decision")
    if decision not in ("approve", "reject"):
        return jsonify(error="decision must be approve or reject"), 400
    chosen = body.get("items")
    if chosen is not None and (not isinstance(chosen, list) or not chosen
                               or not all(isinstance(i, int) for i in chosen)):
        return jsonify(error="items must be a non-empty list of sentence numbers"), 400
    try:
        if decision == "reject":
            return jsonify(service().reject(draft_id))
        return jsonify(service().approve(draft_id, chosen))
    except core.Refusal as e:
        return refusal(e)


@app.get("/api/records")
def api_records():
    return jsonify(records=service().read_records(50))


# The Talk page: the human face of Reflecting. Every word it shows comes from labels.py through /api/wording.

@app.get("/talk")
def talk_page():
    return send_from_directory(HERE, "talk.html")


@app.get("/api/wording")
def api_wording():
    """Every word the Talk page shows, read from labels.py, so the page carries no copy of its own."""
    L = core.L
    return jsonify(care={k: {"name": v[0], "text": v[1]} for k, v in L.CARE.items()}, care_levels=S.CARE_LEVELS,
                   dials=L.DIALS, bands=L.BANDS, standing=L.STANDING, lights=L.LIGHTS, limits=L.LIMITS,
                   check_labels=L.CHECK_LABELS, status_text=L.STATUS_TEXT, passing_is_not_truth=L.PASSING_IS_NOT_TRUTH,
                   gist_heading=L.GIST_HEADING, gist_heading_not_given=L.GIST_HEADING_NOT_GIVEN,
                   catalogue_sources=L.CATALOGUE_SOURCES, catalogue_checks=L.CATALOGUE_CHECKS,
                   earlier_heading=L.EARLIER_HEADING, earlier_note=L.EARLIER_NOTE,
                   groups=S.GROUPS, web_enabled=S.WEB_ENABLED, mode=MODE["name"])


@app.post("/api/talk/ask")
def api_talk_ask():
    """Asks across every stage at once, with the care level given (Talk by default), in the conversation given."""
    body = request.get_json(silent=True) or {}
    svc = service()
    try:
        answer_id = svc.start_ask(body.get("question"), None, body.get("group") or None, body.get("care") or "talk",
                                  bool(body.get("web")), body.get("conversation_id") or None)
    except core.Refusal as e:
        return refusal(e)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    threading.Thread(target=svc.finish_ask, args=(answer_id,), daemon=True).start()
    return jsonify(answer_id=answer_id)


@app.get("/api/answer/<answer_id>")
def api_answer(answer_id):
    try:
        return jsonify(service().get_answer(answer_id))
    except core.Refusal as e:
        return refusal(e)


@app.get("/api/history")
def api_history():
    return jsonify(conversations=service().history())


@app.get("/api/conversation/<conversation_id>")
def api_conversation(conversation_id):
    try:
        return jsonify(turns=service().read_conversation(conversation_id))
    except core.Refusal as e:
        return refusal(e)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true",
                        help="write approved entries to the LIVE tangle instead of the scratch DB")
    args = parser.parse_args()
    if args.live:
        MODE.update(name="live", db=LIVE_DB)
    SERVICE["svc"] = core.open_service(MODE["db"], MODE["name"])
    print("Reflecting interface | mode: %s | db: %s" % (MODE["name"], MODE["db"]))
    print("Open http://%s:%d in a browser on this machine." % (HOST, PORT))
    app.run(host=HOST, port=PORT, threaded=True, debug=False)


if __name__ == "__main__":
    main()
