"""The health teacher: hygiene, germs, illness and medicine.

Part A, hygiene: washing hands, coughing and sneezing in the sleeve, nails,
hair and towels – and the **hand washing buddy**: 20–30 seconds of washing
together, a little song line for each step and a drawing of the hands with
the place to wash lit up. Part B, illness and medicine: germs, being ill,
medicine only from a grown-up, the doctor and vaccines (level 1); the immune
system, how illnesses spread, vaccines, medicine and antibiotics, small first
aid (level 2). Built on ovos-teacher-core, which brings the learners, the
listening, the screen, the shared words and the safety layer.

The ground rules, which no text and no code path may break:

* **Never a dose or an amount of medicine** – not even a "normal" one. The
  dose is on the package or the prescription; questions go to the pharmacy or
  the doctor. "How much paracetamol can I take?" – as an intent, in OVOS'
  common query or in a talk – always gets that kind referral.
* **No diagnoses and no symptom checks.** "Am I ill?", "do I have flu?" are
  never answered – the doctor can, tell a grown-up.
* **Medicine only from a grown-up**; never someone else's medicine; medicine
  kept where small children can't reach it.
* **Where to call, always**: your own doctor, the out-of-hours line and the
  emergency number – the country's, from the location in mycroft.conf, each
  with the page it was checked against and the date (teacher-core's care.json).
* **Never asks about the learner's own illnesses, and keeps nothing about
  health.** Only "topic gone through" is kept (TopicsProgress).
* **Every text names its official source** – sundhed.dk, Sundhedsstyrelsen,
  Statens Serum Institut (sources.json) – and every text is marked as not
  reviewed by a health professional yet (review.json), and the README,
  PyPI, the control panel and the Emkay store say so until they are.

teacher-core's safety layer is used as always, poisoning too ("my brother
has eaten pills": a grown-up, the emergency number and the poison line at
once); on top of it this teacher never answers a dose or "am I ill?" in a
talk (safety.py). The numbers to call are teacher-core's care.py.
"""
import re
import threading
import time
from os.path import dirname, join

from ovos_bus_client.message import Message
from ovos_teacher_core import report
from ovos_teacher_core.answer import Answer
from ovos_teacher_core.engine import CHOICE
from ovos_teacher_core.progress import TopicsProgress
from ovos_teacher_core.skill import TeacherSkill, default_parse
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import board, care
from .engines import ILLNESS, LEVEL, TOPICS, all_engines, level_for
from .safety import HealthSafety
from .sources import Sources
from .talk import HealthTalk, care_lines

#: everyday questions (OVOS common query): voc -> (answer, offer, what a yes starts)
QUESTIONS = {
    "qa_bacteria_virus": ("qa_bacteria_virus", "qa_offer_talk", "germs"),
    "qa_vaccine_how": ("qa_vaccine_how", "qa_offer_talk", "vaccines"),
    "qa_wash_long": ("qa_wash_long", "qa_offer_wash", "wash"),
    "qa_cold_spread": ("qa_cold_spread", "qa_offer_talk", "infections"),
    "qa_antibiotics_cold": ("qa_antibiotics_cold", "qa_offer_talk", "medicine"),
}

#: the hand washing buddy: (step, seconds it lasts at least). The rubbing –
#: palms to wrists – is 24 seconds; with water, soap and rinsing about half a minute.
WASH = (("wet", 3), ("soap", 3), ("palms", 4), ("backs", 4), ("between", 4), ("thumbs", 4),
        ("nails", 4), ("wrists", 4), ("rinse", 4), ("dry", 0))
RUBBING = ("palms", "backs", "between", "thumbs", "nails", "wrists")


class HealthTeacherSkill(TeacherSkill):
    teacher_id = "health"

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    def make_engines(self):
        return all_engines()

    def make_progress(self, path, owner):
        # only "topic gone through" – never an answer, a choice or anything about health
        return TopicsProgress(path, owner=owner)

    def initialize(self):
        super().initialize()
        self.sources = Sources()
        self._washing = threading.Event()
        self._wash_stop = threading.Event()
        self.register_intent_file("handwash.intent", self.handle_handwash)
        self.register_intent_file("medicine_question.intent", self.handle_medicine_question)
        self.register_intent_file("sick_question.intent", self.handle_sick_question)
        self.register_intent_file("care_numbers.intent", self.handle_care_numbers)

    # ---- where the assistant is: the numbers to call, and the safety layer ------
    def _where(self):
        try:
            return care.where(self.location)
        except Exception:  # noqa: BLE001 – no location: no country, the default emergency number
            return None, None

    def care(self) -> dict:
        return care.lines(*self._where())

    def safety(self, lang=None) -> HealthSafety:
        """teacher-core's safety layer (poisoning too), and the dose and "am I ill?" referrals (safety.py)."""
        country, region = self._where()
        return HealthSafety(lang or self.lang, country, region, join(self.res_dir, "locale"))

    # ---- how the choices are said and heard, and the screen ---------------------
    def say_value(self, value, field, lang):
        if field in ("first", "second", "answer") and isinstance(value, str):
            words = self._teacher(lang).renderer
            return words.line("opt_" + value) if words.has("opt_" + value) else None
        return None

    def draw_board(self, b):
        return board.svg(b)

    def _said(self, utterance: str, name: str, lang: str) -> int:
        """How long the longest phrase of ``name``.voc in ``utterance`` is (0: none)."""
        words = re.sub(r"[^\w\s]", " ", (utterance or "").lower()).split()
        text = f" {' '.join(words)} "
        best = 0
        for phrase in self.voc_list(name, lang) or []:
            phrase = " ".join(re.sub(r"[^\w\s]", " ", phrase.lower()).split())
            if phrase and f" {phrase} " in text:
                best = max(best, len(phrase))
        return best

    def parse_answer(self, utterance, problem, lang):
        """One of the question's two choices, by its own words – the longest
        phrase wins. teacher-core's TalkReader tries this after its own."""
        if problem is None or problem.kind != CHOICE:
            return default_parse(utterance, problem, lang)
        found = sorted(((self._said(utterance, "opt_" + c, lang), c) for c in problem.choices), reverse=True)
        if found[0][0] and found[0][0] != found[1][0]:
            return found[0][1]
        return None

    # ---- the ground rules: doses and "am I ill?" go to the pharmacy or the doctor --
    def referral(self, utterance: str):
        """"refer_dose" or "refer_sick" if ``utterance`` asks for a dose, whether
        to take something, or whether someone is ill – else None."""
        if self._said(utterance, "ask_dose", self.lang):
            return "refer_dose"
        if self._said(utterance, "ask_sick", self.lang):
            return "refer_sick"
        return None

    def referral_answer(self, key: str) -> Answer:
        """The kind referral – at full confidence, so no other skill answers a
        dose or "am I ill?" with a number – and "would you like the number?"."""
        r = self._teacher().renderer
        a = Answer(r.pair("care_title")[1], kind=key, conf=1.0)
        a.add(r.pair(key + "_short"))
        a.offer, a.then = "refer_offer", "care"
        return a

    def care_answer(self, poison: bool = False) -> Answer:
        """Who to call, a line each, with the emergency number big on the board
        and where and when it was checked under it."""
        r, care = self._teacher().renderer, self.care()
        lines = care_lines(r, care, poison)
        # one drawing for the whole answer: the emergency number's card (a card per number:
        # emkay-voice/ovos-teacher-core#61)
        cards = [d for _, _, d in lines if d]
        card = next((d for d in cards if d["number"] == care.get("emergency")), cards[0] if cards else None)
        a = Answer(r.pair("care_title")[1], kind="care_poison" if poison else "care", conf=0.95, drawing=card)
        for said, written, _ in lines:
            a.add((said, written))
        return a

    def then_care(self, data: dict):
        self.say_answer(self.care_answer(poison=data.get("answer_kind") in ("refer_dose", "care_poison")))

    def handle_medicine_question(self, message):
        self.say_answer(self.referral_answer("refer_dose"))

    def handle_sick_question(self, message):
        self.say_answer(self.referral_answer("refer_sick"))

    def handle_care_numbers(self, message):
        self.say_answer(self.care_answer(poison=True))

    # ---- the talks ----------------------------------------------------------------
    def covered(self, learner: dict, topic: str):
        """The one thing kept: that ``topic`` was gone through, and when."""
        self.progress.covered(learner, self.teacher_id, topic)
        self.progress.save()

    def _covered(self, learner: dict) -> dict:
        return (learner or {}).get("teachers", {}).get(self.teacher_id, {})

    def choose(self, learner: dict):
        """No topic asked for: the first topic of the learner's level not gone
        through yet, else the first of the level."""
        done = self._covered(learner)
        mine = [t for t in TOPICS if LEVEL[t] == level_for(learner.get("grade"))]
        left = [t for t in mine if t not in done]
        return (left or mine)[0], None, "lesson"

    def start_talk(self, learner: dict, eid: str):
        lang = self.lang
        self.run(HealthTalk(self._teacher(), learner, eid, covered=self.covered,
                            sources=self.sources.for_talk(lang), care=self.care(),
                            with_care=eid in ILLNESS))

    def _talk(self, message):
        utterance = message.data.get("utterance", "")
        key = self.referral(utterance)
        if key:
            self.say_answer(self.referral_answer(key))   # "teach me how much paracetamol …": never a dose
            return
        learner = self._learner()
        if not learner:
            return
        topic = message.data.get("topic") or ""
        eid = self.engine_for(topic, learner) if topic else None
        eid = eid or self.engine_for(utterance, learner)
        if topic and not eid:
            self._say("topic_unknown", {"topics": self._topics()})
            return
        self.start_talk(learner, eid or self.choose(learner)[0])

    def handle_lesson(self, message):
        self._talk(message)

    def handle_explain(self, message):
        self._talk(message)

    def handle_quick(self, message):
        self._talk(message)

    def handle_quiz(self, message):
        self._talk(message)

    # ---- the hand washing buddy ---------------------------------------------------
    def handle_handwash(self, message):
        """Wash hands together: each step's song line, the hands on the screen
        with the place to wash lit up, and a ring counting down the rubbing.
        Nobody is asked anything and nothing is kept."""
        if self._washing.is_set():
            return
        self._washing.set()
        self._wash_stop.clear()
        r = self._teacher().renderer
        title = r.pair("wash_title")[1]
        total = sum(s for name, s in WASH if name in RUBBING)
        left = float(total)
        music = self._wash_music_start()
        try:
            self._wash_show(title, "wet", r.pair("wash_start")[1], None, total, r)
            self.say(r.line("wash_start"))
            for name, seconds in WASH:
                if self._wash_stop.is_set():
                    break
                said, written = r.pair("wash_" + name)
                rubbing = name in RUBBING
                self._wash_show(title, name, written, left if rubbing else None, total, r)
                start = time.monotonic()
                self.say(said)
                while rubbing and not self._wash_stop.is_set():
                    passed = time.monotonic() - start
                    if passed >= seconds:
                        break
                    self._wash_show(title, name, written, max(0.0, left - passed), total, r)
                    self._wash_stop.wait(min(1.0, seconds - passed))
                if not rubbing and seconds:
                    self._wash_stop.wait(max(0.0, seconds - (time.monotonic() - start)))
                if rubbing:
                    left = max(0.0, left - seconds)
            if self._wash_stop.is_set():
                self.say(r.line("wash_stopped"))
            else:
                self._wash_show(title, "dry", r.pair("wash_done")[1], None, total, r)
                self.say(r.line("wash_done"))
        finally:
            self._wash_music_stop(music)
            self._washing.clear()

    def _wash_show(self, title, step, written, left, total, r):
        drawing = {"kind": "wash", "step": step, "total": total}
        if left is not None:
            drawing.update(left=left, left_label=r.pair("wash_left", {"left": int(round(left))})[1])
        self.show_board({"title": title, "lines": [written], "current": written, "drawing": drawing})

    def _wash_music_start(self) -> bool:
        """A little background tune from the jam band, if it is installed and
        the setting is on. Without it, the song lines are the song."""
        if not self.settings.get("handwash_music", True):
            return False
        try:
            answer = self.bus.wait_for_response(
                Message("ovos.jamband.background.start",
                        {"style": "pop", "parts": ["drums", "bass", "piano"], "volume": 0.4, "tempo": 120,
                         "intro": 1, "steady": True, "source": self.skill_id, "lang": self.lang, "tune": "any"}),
                "ovos.jamband.background.start.response", timeout=3)
        except Exception:  # noqa: BLE001 – no band, no music
            return False
        return bool(answer and answer.data.get("ok"))

    def _wash_music_stop(self, playing: bool):
        if playing:
            self.bus.emit(Message("ovos.jamband.background.stop", {"finish": True, "source": self.skill_id}))

    def stop(self):
        if getattr(self, "_washing", None) is not None and self._washing.is_set():
            self._wash_stop.set()
            return True
        return super().stop()

    # ---- everyday questions in OVOS' common query ------------------------------------
    def answer_question(self, utterance: str):
        """Doses and "am I ill?" always get the referral – at full confidence,
        so no other skill answers them with a number. Then short answers with
        their source: "what's the difference between bacteria and viruses?",
        "how do vaccines work?", "how long should you wash your hands?"."""
        key = self.referral(utterance)
        if key:
            return self.referral_answer(key)
        if self._said(utterance, "ask_care", self.lang):
            return self.care_answer(poison=True)
        best, found = 0, None
        for voc, entry in QUESTIONS.items():
            n = self._said(utterance, voc, self.lang)
            if n > best:
                best, found = n, entry
        if not found:
            return None
        key, offer, topic = found
        r = self._teacher().renderer
        if topic == "wash":
            a = Answer(r.pair("wash_title")[1], kind=key, conf=0.9)
            a.offer, a.then = offer, "wash"
        else:
            a = Answer(r.pair("topic_" + topic)[1], kind=key, conf=0.9)
            a.offer, a.then = offer, "talk"
            a.offer_data = {"topic": r.line("topic_" + topic), "eid": topic}
        return a.add(r.pair(key))

    def then_wash(self, data: dict):
        self.handle_handwash(Message("health.wash"))

    def then_talk(self, data: dict):
        eid = (data.get("offer_data") or {}).get("eid")
        learner = self._learner() if eid in self.engines else None
        if learner:
            self.start_talk(learner, eid)

    # ---- what a parent sees: only the topics gone through --------------------------
    def section(self, learner) -> dict:
        r = self._teacher().renderer
        done = self._covered(learner)
        topics = [{"title": r.line(f"topic_{t}"), "step": 1, "steps": 1, "full": True,
                   "last_seen": done[t].get("covered_at")} for t in TOPICS if t in done]
        return {"teacher": self.teacher_id, "title": r.line("subject"), "made": int(time.time()),
                "grade": learner.get("grade"), "topics": topics}

    def handle_progress(self, message):
        learner = self._learner(ask=False)
        if not learner:
            self._say("progress_nobody")
            return
        r = self._teacher().renderer
        done = [r.line(f"topic_{t}") for t in TOPICS if t in self._covered(learner)]
        if not done:
            self._say("progress_none", {"name": learner["name"]})
            return
        self._say("progress_talked", {"name": learner["name"], "topics": r.join(done)})

    def handle_panel_learners(self, message):
        r = self._teacher().renderer
        rows = []
        for name in self.progress.names():
            ln = self.progress.learner(name)
            done = [r.line(f"topic_{t}") for t in TOPICS if t in self._covered(ln)]
            grade = r.line(f'grade_{ln["grade"]}') + (f' · {r.line("calm_mode_name")}' if ln.get("calm") else "")
            rows.append({"name": ln["name"], "grade": grade, "topics": ", ".join(done), "totals": ""})
        self.bus.emit(message.response({"items": rows}))

    def handle_panel_report(self, message):
        # one PDF: the same section the staff room shows – the topics gone through
        import base64
        r = self._teacher().renderer
        name = (message.data or {}).get("name")
        names = [name] if name else self.progress.names()
        learners = [ln for ln in (self.progress.learner(n) for n in names) if ln]
        data = report.staffroom_pdf([{**ln, "sections": {self.teacher_id: self.section(ln)}}
                                     for ln in learners], r)
        file = "-".join(x for x in (r.line("subject"), learners[0]["name"] if name and learners else "") if x)
        self.bus.emit(message.response({"pdf": base64.b64encode(data).decode("ascii"), "file": file or "report"}))


__all__ = ["HealthTeacherSkill", "TOPICS"]
