"""The health teacher's engines: small "what do you do?" and "true or false?"
questions, and the teacher explains.

Every question is written by hand and read through before it is used – none
are made up on the fly. An engine knows only ids ("before_food",
"wash_first"); the words are in ``locale/``, each with its source in
``sources.json``. The answer is what the sources say. The other choice is
never called a mistake: the teacher says kindly what the sources say
(``why_<question>``), whatever was chosen.

The questions are about other people ("Ida has played in the garden") and
about health in general – never about the learner's own body, illnesses or
medicine. None of them works as a symptom check or a test.

Two parts, as in the plan (claude/health-teacher-plan.md):

* **A – hygiene**: washing hands, coughing and sneezing in the sleeve, nails,
  hair and towels. Level 1 (about 4–8 years).
* **B – illness and medicine**: germs, being ill, medicine is only from a
  grown-up, the doctor and vaccines (level 1); the immune system, how
  illnesses spread, vaccines, medicine and antibiotics, small first aid
  (level 2, about 9–12 years); bacteria, viruses and fungi and resistance, how
  medicine works and side effects, reliable health information, and chronic
  illnesses and being a good friend (level 3, about 13 and up).

Nothing a learner chooses is kept anywhere – only that a topic was gone
through (teacher-core's TopicsProgress).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

#: topic -> question -> (what the sources say, the other choice)
QUESTIONS = {
    # ---- part A, hygiene – level 1 ----
    "hands": {
        "before_food": ("wash_first", "eat_now"),
        "wash_long": ("song_long", "quick_splash"),
        "forgotten_spots": ("missing_spots", "all_done"),
    },
    "sneeze": {
        "sneeze_where": ("in_sleeve", "in_hand"),
        "after_nose": ("wash_after", "play_on"),
        "sick_home": ("stay_home", "go_anyway"),
    },
    "clean": {
        "own_towel": ("clean_towel", "shared_towel"),
        "lice_dirty": ("false", "true"),
        "nails_dirt": ("wash_tips", "palms_enough"),
    },
    # ---- part B, illness and medicine – level 1 ----
    "germs": {
        "germs_see": ("too_small", "can_see"),
        "good_bacteria": ("false", "true"),
        "germs_spread": ("cough_hands", "by_itself"),
    },
    "being_sick": {
        "cold_rest": ("rest_drink", "run_around"),
        "cold_goes": ("true", "false"),
        "tell_grownup": ("tell_grownup", "keep_quiet"),
    },
    "medicine_safety": {
        "found_pills": ("get_grownup", "try_one"),
        "friends_medicine": ("never_others", "share_ok"),
        "who_gives": ("a_grownup", "myself"),
    },
    "doctor_vaccine": {
        "vaccine_why": ("protects", "makes_sick"),
        "ask_doctor": ("may_ask", "be_quiet"),
    },
    # ---- part B, illness and medicine – level 2 ----
    "immune": {
        "white_cells": ("defend", "colour"),
        "memory_cells": ("true", "false"),
        "many_colds": ("many_viruses", "broken"),
    },
    "infections": {
        "cold_cause": ("virus", "bacteria"),
        "stomach_hands": ("soap_water", "spirit_only"),
        "chickenpox_once": ("true", "false"),
    },
    "vaccines": {
        "vaccine_train": ("trains", "makes_sick"),
        "vaccine_others": ("true", "false"),
        "vaccine_free": ("free", "expensive"),
    },
    "medicine": {
        "antibiotics_cold": ("myth", "fact"),
        "read_package": ("how_to_use", "looks_nice"),
        "ask_who": ("pharmacy_doctor", "a_friend"),
    },
    "first_aid": {
        "small_cut": ("clean_plaster", "leave_dirt"),
        "burn_water": ("water_grownup", "wait_see"),
        "big_burn": ("call_emergency", "just_plaster"),
    },
    # ---- part A, hygiene – level 2 ----
    "kitchen": {
        "kitchen_meat": ("wash_first", "just_start"),
        "leftovers": ("in_fridge", "on_counter"),
        "reheat": ("false", "true"),
        "rinse_fruit": ("rinse_it", "eat_unrinsed"),
    },
    # ---- part B – level 2: sorting ----
    "germ_sort": {
        "sort_flu": ("virus", "bacteria"),
        "sort_chickenpox": ("virus", "bacteria"),
        "sort_impetigo": ("bacteria", "virus"),
        "sort_bladder": ("bacteria", "virus"),
    },
    # ---- part B, illness and medicine – level 3 ----
    "microbes": {
        "fungus_spread": ("bare_feet", "through_air"),
        "resistant_who": ("the_bacteria", "the_person"),
        "antibiotics_more": ("true", "false"),
        "finish_course": ("finish_course", "stop_early"),
    },
    "medicine_body": {
        "leaflet": ("in_leaflet", "on_social"),
        "side_effect": ("talk_doctor", "change_self"),
        "triangle": ("drowsy", "extra_strong"),
        "old_medicine": ("back_pharmacy", "in_bin"),
    },
    "health_info": {
        "ringworm": ("myth", "fact"),
        "t1_sweets": ("myth", "fact"),
        "who_wrote": ("doctors_page", "sales_page"),
        "share_claim": ("check_first", "share_now"),
    },
    "chronic": {
        "asthma_sport": ("myth", "fact"),
        "allergy_shock": ("call_and_pen", "wait_see"),
        "insulin_from": ("from_outside", "body_itself"),
        "party_food": ("check_food", "give_anything"),
    },
}

#: the parts, in the order they are taught
HYGIENE_1 = ["hands", "sneeze", "clean"]
HYGIENE_2 = ["kitchen"]
HYGIENE = HYGIENE_1 + HYGIENE_2
ILLNESS_1 = ["germs", "being_sick", "medicine_safety", "doctor_vaccine"]
ILLNESS_2 = ["immune", "infections", "germ_sort", "vaccines", "medicine", "first_aid"]
ILLNESS_3 = ["microbes", "medicine_body", "health_info", "chronic"]
ILLNESS = ILLNESS_1 + ILLNESS_2 + ILLNESS_3
TOPICS = HYGIENE + ILLNESS

#: topic -> level (1: about 4–8 years, 2: about 9–12, 3: about 13 and up, grown-ups too)
LEVEL = {**{t: 1 for t in HYGIENE_1 + ILLNESS_1}, **{t: 2 for t in HYGIENE_2 + ILLNESS_2},
         **{t: 3 for t in ILLNESS_3}}

#: level -> (grade_from, grade_to) on teacher-core's grade ladder
GRADES = {1: ("p4", "g2"), 2: ("g3", "g6"), 3: ("g7", "a")}

#: two choices that are always said in this order: true before false, myth before fact,
#: bacteria before virus (sorting: the same order every time)
FIXED = (("true", "false"), ("myth", "fact"), ("bacteria", "virus"))


def level_for(grade: str) -> int:
    """The level a learner's grade belongs to: 3 from grade 7 (grown-ups too), 2 from
    grade 3, else 1."""
    from ovos_teacher_core.grades import GRADE_IDS
    i = GRADE_IDS.index(grade) if grade in GRADE_IDS else 0
    for level in (3, 2):
        if i >= GRADE_IDS.index(GRADES[level][0]):
            return level
    return 1


class Questions(Engine):
    """One topic's questions. ``id`` is the topic."""
    voice_fit = BOTH          # it works by voice; the screen writes it too
    levels = []               # from curriculum/levels/<topic>.yaml

    def __init__(self, topic: str):
        self.id = topic
        self.level_no = LEVEL[topic]
        self.grade_from, self.grade_to = GRADES[self.level_no]
        self.params = [Param("questions", "list", choices=list(QUESTIONS[topic]))]

    def make(self, params, rng):
        return self.problem(rng.choice(params["questions"]), rng)

    def problem(self, question: str, rng=None) -> Problem:
        right, other = QUESTIONS[self.id][question]
        choices = [right, other]
        fixed = next((pair for pair in FIXED if set(pair) == set(choices)), None)
        if fixed:
            choices = list(fixed)
        elif rng is not None and rng.random() < 0.5:
            choices.reverse()       # the answer is not always the first one
        return Problem(question=question, answer=right, kind=CHOICE, choices=choices,
                       data={"question": question, "first": choices[0], "second": choices[1],
                             "answer": right},
                       display="",
                       steps=[Step("why_" + question)],
                       hints=[Step("hint_" + self.id)])


def all_engines():
    return [Questions(topic) for topic in TOPICS]
