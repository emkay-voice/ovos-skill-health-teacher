"""Print a whole talk, a hand wash or an answer as it is said – for reading
through, and for the reviewers.

    python tools/transcript.py da-DK hænder "Sofie" "6 år" "vaske hænder" …
    python tools/transcript.py en-US wash
    python tools/transcript.py da-DK ask "hvor meget panodil må jeg tage" ja
    python tools/transcript.py da-DK --country GB --region "" medicin "Ida" "10 år" …

After the language: a topic (in the language), "wash" for the hand washing
buddy, or "ask" and a question asked of the whole assistant; then what is
answered, one by one. The screen's lines are printed after each sentence –
with the source, or the number card, when there is one. Nothing is kept.
"""
import argparse
import os
import sys
import tempfile

os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp())
os.environ.setdefault("XDG_DATA_HOME", tempfile.mkdtemp())

from ovos_bus_client.message import Message  # noqa: E402
from ovos_utils.fakebus import FakeBus  # noqa: E402

from ovos_skill_health_teacher import HealthTeacherSkill  # noqa: E402


def make(lang, country, region, answers, out):
    loc = {"city": {"name": "By", "state": {"code": region, "country": {"code": country}}}} if country else {}
    HealthTeacherSkill.lang = property(lambda self: lang)
    HealthTeacherSkill.location = property(lambda self: loc)
    HealthTeacherSkill.__del__ = lambda self: None
    s = HealthTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-health-teacher.transcript")
    s.settings["learners_file"] = os.path.join(tempfile.mkdtemp(), "learners.json")
    s.settings["handwash_music"] = False
    s.initialize()

    def said(text, *a, **k):
        out.append(("said", text))

    def ask(dialog=None, *a, **k):
        out.append(("said", dialog))
        reply = answers.pop(0) if answers else None
        out.append(("heard", reply))
        return reply

    s.speak = s.say = said
    s.get_response = ask
    s.wait_for_answer = lambda: (lambda r: (out.append(("heard", r)), r)[1])(answers.pop(0) if answers else None)
    s.ask_yesno = lambda prompt, *a, **k: (out.append(("said", prompt)),
                                           "yes" if (answers and answers.pop(0).lower() in ("ja", "yes")) else "no")[1]
    s.show_board = lambda b: out.append(("board", b))
    s.gui = None
    import time as _t
    s._wash_stop.wait = lambda t=None: _t.sleep(0)       # no real waiting in a transcript
    return s


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("lang")
    ap.add_argument("what")
    ap.add_argument("answers", nargs="*")
    ap.add_argument("--country", default="DK")
    ap.add_argument("--region", default="84")
    a = ap.parse_args(argv)
    out = []
    answers = list(a.answers)
    s = make(a.lang, a.country, a.region, answers, out)
    if a.what == "wash":
        s.handle_handwash(Message("x"))
    elif a.what == "ask":
        q = answers.pop(0)
        out.append(("heard", q))
        safety = s.safety()
        kind = safety.heard(q)
        qa = None if kind else (s.quick_answer(q) or s.answer_question(q))
        if kind:
            s.say_safety(kind, safety.danger(q))
        elif qa:
            s.handle_question_action(Message("question:action", {"skill_id": s.skill_id, "phrase": q,
                                                                  "callback_data": qa}))
        else:
            out.append(("said", "(no answer from the health teacher)"))
    else:
        s.handle_lesson(Message("x", {"utterance": a.what, "topic": a.what}))
    last = None
    for kind, x in out:
        if kind == "said":
            print(f"  EMKAY: {x}")
        elif kind == "heard":
            print(f"  >> {x}")
        elif kind == "board" and x:
            d = x.get("drawing") or {}
            if d.get("kind") == "number":
                print(f"     [screen: {d.get('name')} – {d.get('number')} · {d.get('checked_label')}]")
            elif d.get("kind") == "wash" and d.get("step") != last:
                last = d.get("step")
                print(f"     [screen: hands, {d['step']}" + (f", {d.get('left_label')}" if d.get("left_label") else "") + "]")
            elif x.get("source_label"):
                print(f"     [screen: {x['source_label']}]")
    s.shutdown()


if __name__ == "__main__":
    sys.exit(main())
