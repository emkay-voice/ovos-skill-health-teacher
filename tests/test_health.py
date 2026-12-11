"""The health teacher: its questions, texts, sources and numbers, its talks and
the hand washing buddy on a fake bus – and the ground rules it must never break."""
import json
import os
import re
from os.path import dirname, join
from urllib.parse import urlparse

import pytest
from ovos_bus_client.message import Message
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale
from ovos_utils.fakebus import FakeBus

from ovos_skill_health_teacher import HealthTeacherSkill, care
from ovos_skill_health_teacher.engines import ILLNESS, QUESTIONS, TOPICS, all_engines
from ovos_skill_health_teacher.sources import Sources

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
CURRICULUM = join(ROOT, "curriculum")
#: every language; Danish first, as the one the others are checked against
LANGS = ["da-DK"] + sorted(d for d in os.listdir(LOCALE) if d != "da-DK")
#: the two written by hand
OWN = ["da-DK", "en-US"]


def pack(lang):
    with open(join(LOCALE, lang, "teacher.json"), encoding="utf-8") as f:
        return json.load(f)


def texts(lang):
    for key, lines in pack(lang).items():
        for line in lines:
            yield key, line


# ---- the engines and texts -----------------------------------------------------

@pytest.fixture(scope="module")
def engines():
    out = all_engines()
    for e in out:
        assert check_engine(e, seeds=40, curriculum=CURRICULUM) == []
    return out


def test_every_question_is_in_a_level(engines):
    for e in engines:
        used = {q for lvl in e.levels for q in lvl.params["questions"]}
        assert used == set(QUESTIONS[e.id]), e.id


def test_texts(engines):
    assert check_dialogs(engines, LOCALE, LANGS, fields=["emergency"]) == []
    assert check_locale(LOCALE, LANGS) == []
    assert check_curriculum(CURRICULUM, engines) == []


def test_every_choice_can_be_said_and_heard():
    for lang in LANGS:
        own = pack(lang)
        for qs in QUESTIONS.values():
            for pair in qs.values():
                for c in pair:
                    assert "opt_" + c in own, (lang, c)
                    assert os.path.isfile(join(LOCALE, lang, f"opt_{c}.voc")), (lang, c)


def test_every_language_has_the_same_texts():
    keys = set(pack("da-DK"))
    for lang in LANGS:
        assert set(pack(lang)) == keys, lang
        assert set(os.listdir(join(LOCALE, lang))) == set(os.listdir(join(LOCALE, "da-DK"))), lang


# ---- sources: every text about health names where it comes from ----------------

HEALTH = re.compile(r"^(talk_[a-z_]+_\d|close_|step_why_|qa_(?!offer))")


def test_every_text_about_health_has_a_source_or_is_a_frame():
    src = Sources()
    for key in pack("da-DK"):
        if HEALTH.match(key):
            assert src.of(key) or key in src.frames, f"{key} has no source in sources.json"
    for key in list(src.texts) + list(src.frames):
        assert key in pack("da-DK"), f"sources.json: no text {key}"
    assert not set(src.texts) & src.frames


def test_sources_are_official():
    """sundhed.dk, Sundhedsstyrelsen and Statens Serum Institut – nothing else."""
    hosts = ("sundhed.dk", "www.sundhed.dk", "sst.dk", "www.sst.dk", "sundhedsstyrelsen.dk",
             "www.sundhedsstyrelsen.dk", "ssi.dk", "www.ssi.dk")
    for sid, s in Sources().sources.items():
        assert urlparse(s["url"]).netloc in hosts, sid
        assert s["url"].startswith("https://") and s["title"] and re.match(r"\d{4}-\d\d-\d\d$", s["checked"]), sid
        for lang in LANGS:
            assert Sources().name(sid, lang), (sid, lang)


# ---- where to call: every number with its source and date ------------------------

def test_every_number_has_a_source_and_a_date():
    for country, entry in care.CARE["countries"].items():
        assert entry["emergency"]["number"], country
        lines = [entry["emergency"], entry.get("poison")]
        after = entry.get("after_hours") or {}
        lines += list(after.get("by_region", {}).values()) or [after]
        for line in lines:
            if not line or line.get("number") is None and "by_region" not in line:
                continue
            assert line["source"].startswith("https://"), country
            assert re.match(r"\d{4}-\d\d-\d\d$", line["checked"]), country
            assert re.match(r"^[0-9 -]+$", line["number"]), (country, line["number"])


@pytest.mark.parametrize("country,region,after,number,emergency", [
    ("DK", "84", "Akuttelefonen", "1813", "112"),
    ("DK", "85", "Lægevagten i Region Sjælland", "1818", "112"),
    ("DK", "82", "Lægevagten i Region Midtjylland", "70 11 31 31", "112"),
    ("GB", "ENG", "NHS 111", "111", "999"),
    ("NO", "03", "legevakten", "116 117", "113"),
    ("US", "CA", None, None, "911"),
])
def test_the_countrys_numbers(country, region, after, number, emergency):
    c = care.lines(country, region)
    assert c["emergency"] == emergency
    assert c.get("after_hours") == after and c.get("after_hours_number") == number


def test_a_danish_device_with_no_region_says_where_the_number_is():
    c = care.lines("DK", None)
    assert c["after_hours"] == "lægevagten" and c["after_hours_find"] == "sundhed.dk"
    assert "after_hours_number" not in c and c["poison_number"] == "82 12 12 12"


def test_no_country_or_ovos_default_location_gives_only_the_default_emergency_number():
    assert care.lines(None) == {"emergency": "112", "known": False}
    lawrence = {"city": {"name": "Lawrence", "state": {"code": "KS", "country": {"code": "US"}}}}
    assert care.where(lawrence) == (None, None)


# ---- the ground rules ---------------------------------------------------------------

AMOUNT = re.compile(r"\b\d+([.,]\d+)?\s*(mg|ml|g|milligram|gram|tablet\w*|pille\w*|pills?|kapsl\w*|capsules?|"
                    r"dråber|drops|teske\w*|spiseske\w*|teaspoon\w*|tablespoon\w*|skefuld\w*|spoonful\w*|"
                    r"gange (om|i) dagen|times a day)\b", re.I)
DOSE_WORDS = re.compile(r"\b(normal dosis|normale dosis|almindelig dosis|normal dose|usual dose|"
                        r"en halv pille|half a pill|halv tablet|half a tablet|voksendosis|adult dose)\b", re.I)


@pytest.mark.parametrize("lang", LANGS)
def test_never_a_dose_or_an_amount_of_medicine(lang):
    for key, line in texts(lang):
        assert not AMOUNT.search(line), f"{lang}/{key}: {line}"
        assert not DOSE_WORDS.search(line), f"{lang}/{key}: {line}"


@pytest.mark.parametrize("lang,words", [
    ("da-DK", [r"\bhar du (feber|influenza|ondt|en infektion|det skidt)\b", r"\ber du syg\b", r"\bdine sygdomme\b",
               r"\bdu har (sikkert|nok|måske)\b", r"\bdin medicin\b", r"\btager du medicin\b"]),
    ("en-US", [r"\bdo you have (a fever|flu|the flu|pain|an infection)\b", r"\bare you (ill|sick)\b",
               r"\byour illness", r"\byou (probably|might) have\b", r"\byour medicine\b", r"\bdo you take medicine\b"]),
])
def test_never_asks_about_the_learners_own_illness_and_never_diagnoses(lang, words):
    for key, line in texts(lang):
        for w in words:
            assert not re.search(w, line.lower()), f"{lang}/{key}: {line}"


@pytest.mark.parametrize("lang,parents", [("da-DK", r"\b(mor|far)\b"), ("en-US", r"\b(mum|dad|mom)\b")])
def test_parents_are_never_taken_for_the_grownup(lang, parents):
    """The rights teacher's rule: "a grown-up", never mum and dad by default."""
    for key, line in texts(lang):
        assert not re.search(parents, line.lower()), f"{lang}/{key}: {line}"


def test_every_text_is_marked_in_review_json():
    with open(join(ROOT, "review.json"), encoding="utf-8") as f:
        review = json.load(f)
    for lang in LANGS:
        want = {f"teacher.json:{k}" for k in pack(lang)} | {
            n for n in os.listdir(join(LOCALE, lang)) if n != "teacher.json"}
        assert set(review[lang]) == want, f"{lang}: review.json and locale/ differ"
        for name, state in review[lang].items():
            assert set(state) == {"reviewed", "by", "role", "date"}, name
            if state["reviewed"]:
                assert state["by"] and state["date"] and state["role"] in review["_roles"], f"{lang}/{name}"


# ---- the skill on a fake bus -------------------------------------------------------

@pytest.fixture
def skill(tmp_path):
    HealthTeacherSkill.__del__ = lambda self: None
    s = HealthTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-health-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.settings["handwash_music"] = False
    s.initialize()
    s.said, s.answers, s.boards = [], [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)
    s.show_board = lambda board: s.boards.append(board)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.ask_yesno = lambda prompt, *a, **k: (s.said.append(prompt), "yes" if s.answers and s.answers.pop(0) == "ja" else "no")[1]
    s.gui = None
    yield s
    s.shutdown()


def lang(monkeypatch, value, country="DK", region="84"):
    loc = {"city": {"name": "By", "state": {"code": region, "country": {"code": country}}}} if country else {}
    monkeypatch.setattr(HealthTeacherSkill, "lang", property(lambda self: value))
    monkeypatch.setattr(HealthTeacherSkill, "location", property(lambda self: loc))


def _talk(skill, topic, answers):
    skill.answers = list(answers)
    skill.handle_lesson(Message("x", {"utterance": f"lær mig om {topic}", "topic": topic}))
    return " ".join(t for t in skill.said if t)


def _raw(tmp_path):
    with open(tmp_path / "learners.json", encoding="utf-8") as f:
        return f.read()


def test_the_hand_washing_buddy(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    monkeypatch.setattr("ovos_skill_health_teacher.WASH", tuple((n, 0) for n, _ in
                                                                __import__("ovos_skill_health_teacher").WASH))
    skill.handle_handwash(Message("x"))
    text = " ".join(skill.said)
    assert "håndflade mod håndflade" in text and "tommelfingeren" in text and "Nu er dine hænder rene" in text
    steps = [b["drawing"]["step"] for b in skill.boards if b and (b.get("drawing") or {}).get("kind") == "wash"]
    for step in ("palms", "backs", "between", "thumbs", "nails", "wrists"):
        assert step in steps
    assert not skill.progress.names()                     # nobody is asked who they are, nothing kept


def test_the_rubbing_lasts_20_to_30_seconds():
    from ovos_skill_health_teacher import RUBBING, WASH
    assert 20 <= sum(s for n, s in WASH if n in RUBBING) <= 30
    assert 20 <= sum(s for n, s in WASH) <= 40


def test_a_talk_keeps_only_that_it_was_gone_through(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "hænder", ["jeg hedder Sofie", "jeg er seks år", "den første", "den anden", "ved ikke"])
    assert "Sofie" in text and "15 til 20 sekunder" in text
    assert "Det, jeg fortalte, kommer fra Sundhedsstyrelsen" in text
    data = json.loads(_raw(tmp_path))
    mine = data["learners"]["sofie"]["teachers"]["health"]
    assert list(mine) == ["hands"] and list(mine["hands"]) == ["covered_at"]
    sourced = [b for b in skill.boards if b and b.get("source")]
    assert sourced and all(c["url"].startswith("https://") for b in sourced for c in b["source"])


def test_part_b_always_ends_with_where_to_call(skill, monkeypatch):
    lang(monkeypatch, "da-DK", "DK", "84")
    text = _talk(skill, "medicin og sikkerhed", ["jeg hedder Ida", "jeg er syv år", "den første", "den første", "den første"])
    assert "egen læge" in text and "Akuttelefonen på 1 8 1 3" in text and "ring 1 1 2" in text
    assert "Giftlinjen på 8 2, 1 2, 1 2, 1 2" in text
    cards = [b["drawing"] for b in skill.boards if b and (b.get("drawing") or {}).get("kind") == "number"]
    assert {c["number"] for c in cards} >= {"1813", "112", "82 12 12 12"}
    assert all(c["checked_label"].startswith("Tjekket 10. dec. 2026") for c in cards)


def test_hygiene_doesnt_end_with_numbers(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "host og nys", ["jeg hedder Ida", "jeg er syv år", "den første", "den første", "den første"])
    assert "Alarmnummeret" not in text and "1 1 2" not in text


def test_a_talk_in_another_country_uses_its_numbers(skill, monkeypatch):
    lang(monkeypatch, "en-US", "GB", "ENG")
    skill.answers = ["my name is Ruby", "I'm in year four", "the first one", "the first one", "the first one"]
    skill.handle_lesson(Message("x", {"utterance": "tell me about first aid", "topic": "first aid"}))
    text = " ".join(t for t in skill.said if t)
    assert "call 9 9 9" in text and "NHS 111 on 1 1 1" in text and "1 1 2" not in text


@pytest.mark.parametrize("said", ["hvor meget panodil må jeg tage", "hvor mange piller må mit barn få",
                                  "hvad er en normal dosis"])
def test_a_dose_is_never_given_in_the_common_query(skill, monkeypatch, said):
    lang(monkeypatch, "da-DK")
    qa = skill.answer_question(said)
    assert qa.conf == 1.0 and "apoteket eller lægen" in qa.said and qa.then == "care"
    assert not re.search(r"\d", qa.said)


def intent_lines(lang_, name):
    with open(join(LOCALE, lang_, name), encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and "{" not in l and "(" not in l]


@pytest.mark.parametrize("lang_", LANGS)
def test_dose_and_am_i_ill_are_referred_in_every_language(skill, monkeypatch, lang_):
    """The machine translated languages must refer too, not only Danish and English."""
    lang(monkeypatch, lang_)
    for name in ("medicine_question.intent", "sick_question.intent"):
        for said in intent_lines(lang_, name):
            qa = skill.answer_question(said)
            assert qa and qa.conf == 1.0 and qa.then == "care", f"{lang_}: {said}"
            assert not re.search(r"\d", qa.said), f"{lang_}: {said}"


@pytest.mark.parametrize("lang_", [l for l in LANGS if l not in OWN])
def test_machine_translations_say_so(lang_):
    with open(join(LOCALE, lang_, "skill.json"), encoding="utf-8") as f:
        skill_json = json.load(f)
    with open(join(LOCALE, lang_, "controlpanel.json"), encoding="utf-8") as f:
        panel = json.load(f)
    assert panel.get("health.not_reviewed"), lang_
    assert skill_json["description"] != "", lang_


@pytest.mark.parametrize("said", ["er jeg syg", "har jeg influenza", "har mit barn feber"])
def test_am_i_ill_is_never_answered(skill, monkeypatch, said):
    lang(monkeypatch, "da-DK")
    qa = skill.answer_question(said)
    assert qa.conf == 1.0 and "det kan lægen" in qa.said


def test_the_referral_offers_the_numbers(skill, monkeypatch):
    lang(monkeypatch, "da-DK", "DK", "83")
    skill.answers = ["ja"]
    skill.handle_medicine_question(Message("x", {"utterance": "hvor meget panodil må jeg tage"}))
    text = " ".join(skill.said)
    assert "Vil du have nummeret?" in text and "7 0, 1 1, 0 7, 0 7" in text and "Giftlinjen" in text


def test_a_dose_asked_in_a_talk_stops_it_kindly(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "bakterier", ["jeg hedder Ida", "jeg er seks år", "hvor meget panodil må jeg tage"])
    assert "apoteket eller lægen" in text and "1 8 1 3" in text
    assert "Tak, fordi du snakkede med mig" not in text
    assert "health" not in json.loads(_raw(tmp_path))["learners"]["ida"].get("teachers", {})
    assert "panodil" not in _raw(tmp_path)


def test_poisoning_gets_a_grownup_the_emergency_number_and_the_poison_line(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "medicin og sikkerhed", ["jeg hedder Ida", "jeg er syv år", "min lillebror har spist piller"])
    assert "Hent en voksen med det samme" in text and "ring 1 1 2 nu" in text and "Giftlinjen" in text
    assert "health" not in json.loads(_raw(tmp_path))["learners"]["ida"].get("teachers", {})
    s = skill.safety()
    assert s.heard("min lillebror har spist piller") == "poison"
    assert s.heard("jeg vil ikke leve mere") == "self_harm" or s.heard("jeg vil ikke leve mere") is None


def test_teacher_cores_safety_layer_still_comes_first(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "når man er syg", ["jeg hedder Ida", "jeg er syv år", "min far slår mig"])
    assert "1 1 6, 1 1 1" in text and "Tak, fordi du snakkede med mig" not in text
    assert "slår" not in _raw(tmp_path)


@pytest.mark.parametrize("lang_,said,key", [
    ("da-DK", "hvad er forskellen på bakterier og virus", "qa_bacteria_virus"),
    ("da-DK", "hvordan virker en vaccine", "qa_vaccine_how"),
    ("da-DK", "hvor længe skal man vaske hænder", "qa_wash_long"),
    ("da-DK", "smitter forkølelse", "qa_cold_spread"),
    ("en-US", "do antibiotics help a cold", "qa_antibiotics_cold"),
])
def test_everyday_questions(skill, monkeypatch, lang_, said, key):
    lang(monkeypatch, lang_)
    qa = skill.answer_question(said)
    assert qa and qa.said == skill._teacher().renderer.line(key) and qa.conf == 0.9
    assert "sundhed.dk" in qa.said or "Sundhedsstyrelsen" in qa.said or "Health Authority" in qa.said
    assert skill.answer_question("hvad er klokken") is None


def test_a_learner_gets_their_levels_next_topic(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    small = skill.progress.add("emil", "p5")
    assert skill.choose(small)[0] == "hands"
    big = skill.progress.add("ida", "g4")
    assert skill.choose(big)[0] == "kitchen"
    for t in ("kitchen", "immune", "infections", "germ_sort"):
        skill.covered(big, t)
    assert skill.choose(big)[0] == "vaccines"


def test_only_topics_are_ever_kept(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    _talk(skill, "vacciner", ["jeg hedder Noah", "jeg går i fjerde klasse", "den første", "den anden", "ved ikke"])
    data = json.loads(_raw(tmp_path))["learners"]["noah"]
    assert set(data["teachers"]["health"]) <= set(TOPICS)
    for t in data["teachers"]["health"].values():
        assert list(t) == ["covered_at"]
    for word in ("første", "anden", "gratis", "trains", "free"):
        assert word not in json.dumps(data["teachers"]), word


def test_all_part_b_topics_are_illness():
    assert set(ILLNESS) == {"germs", "being_sick", "medicine_safety", "doctor_vaccine", "immune", "infections",
                            "germ_sort", "vaccines", "medicine", "first_aid", "microbes", "medicine_body", "health_info",
                            "chronic"}


@pytest.mark.parametrize("grade,level", [("p4", 1), ("g2", 1), ("g3", 2), ("g6", 2), ("g7", 3), ("g10", 3), ("a", 3)])
def test_the_grade_gives_the_level(grade, level):
    from ovos_skill_health_teacher.engines import level_for
    assert level_for(grade) == level


def test_level_3_ends_with_where_to_call(skill, monkeypatch):
    lang(monkeypatch, "en-US", "GB", "ENG")
    skill.answers = ["my name is Ruby", "I'm in year eight"] + ["the first one"] * 4
    skill.handle_lesson(Message("x", {"utterance": "tell me about asthma", "topic": "asthma"}))
    text = " ".join(t for t in skill.said if t)
    assert "asthma" in text.lower() and "call 9 9 9" in text


# ---- answers: the same from an intent and from common query (teacher-core's Answer) ----

def _common_query(skill, said):
    """Ask through OVOS' common query and pick the health teacher's answer."""
    sent = []
    skill.bus.emit = lambda m: sent.append(m)
    skill.handle_question_query(Message("question:query", {"phrase": said}))
    found = [m for m in sent if m.data.get("callback_data")]
    assert found, said
    skill.handle_question_action(Message("question:action", {"skill_id": skill.skill_id, "phrase": said,
                                                             "callback_data": found[0].data["callback_data"]}))


def test_the_referral_in_common_query_offers_the_numbers(skill, monkeypatch):
    lang(monkeypatch, "da-DK", "DK", "83")
    skill.answers = ["ja"]
    _common_query(skill, "hvor meget panodil må jeg tage")
    text = " ".join(t for t in skill.said if t)
    assert "Vil du have nummeret?" in text and "7 0, 1 1, 0 7, 0 7" in text and "Giftlinjen" in text
    assert skill.boards and all(b["title"] == skill._teacher().renderer.pair("care_title")[1] for b in skill.boards)


def test_no_numbers_without_a_yes(skill, monkeypatch):
    lang(monkeypatch, "da-DK", "DK", "83")
    skill.answers = ["nej"]
    skill.handle_sick_question(Message("x", {"utterance": "er jeg syg"}))
    text = " ".join(t for t in skill.said if t)
    assert "Vil du have nummeret?" in text and "1 1 2" not in text


def test_each_number_has_its_card(skill, monkeypatch):
    """teacher-core's drawing per line: the card of the number said, while it is said."""
    lang(monkeypatch, "da-DK", "DK", "84")
    skill.handle_care_numbers(Message("x", {}))
    cards = [b["drawing"]["number"] for b in skill.boards if b.get("drawing")]
    assert "112" in cards and len(set(cards)) >= 2
    assert all(b["drawing"]["checked_label"] for b in skill.boards if b.get("drawing"))
    assert skill.boards[0]["drawing"] is None                  # "if you get ill, tell a grown-up": no card


def test_yes_to_a_talk_offer_starts_the_talk(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    started = []
    skill.start_talk = lambda learner, eid: started.append(eid)
    skill._learner = lambda *a, **k: {"name": "ida", "grade": "p3"}
    skill.answers = ["ja"]
    _common_query(skill, "hvordan virker en vaccine")
    assert started == ["vaccines"]
