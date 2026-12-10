"""Write sources.json: every source the health teacher builds on, and which
texts build on which.

    python tools/write_sources.py

Only sundhed.dk, the Danish Health Authority (Sundhedsstyrelsen) and Statens
Serum Institut – a test checks it. "checked" is the day the page was read
through. A text with no source is listed in FRAMES: it says nothing about
health ("Would you like to practise?", "you may always ask the doctor").
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKED = "2026-12-10"

SUNDHED = {"da-DK": "sundhed.dk", "en-US": "sundhed.dk"}
SST = {"da-DK": "Sundhedsstyrelsen", "en-US": "the Danish Health Authority"}
SSI = {"da-DK": "Statens Serum Institut", "en-US": "Statens Serum Institut"}

SOURCES = {
    "sst_handwash_poster": (SST, "Sådan vasker du hænder (Ren Rutine, plakat)",
                            "https://sundhedsstyrelsen.dk/-/media/Udgivelser/2021/Ren-Rutine/SST_A4_Hygiejne_Plakat_02.ashx"),
    "sst_ren_rutine": (SST, "Ren Rutine – inspirationsmateriale til skoler (2021)",
                       "https://sst.dk/-/media/Udgivelser/2021/Hygiejne/SST_inspirationsmateriale_skoler.ashx"),
    "sst_hygiene_handbook": (SST, "Håndbog om hygiejne og miljø i dagtilbud (2019)",
                             "https://sst.dk/-/media/Udgivelser/2019/Hygiejne-dagtilbud/Haandbog-om-hygiejne-2019.ashx"),
    "sst_lice": (SST, "Lus – information til forældre (2023)",
                 "https://www.sst.dk/-/media/Udgivelser/2023/Smitsomme-sygdomme/Lus/Lus-april-23.ashx"),
    "sundhed_lice": (SUNDHED, "Lus og kæmning (Patienthåndbogen)",
                     "https://www.sundhed.dk/borger/patienthaandbogen/hud/sygdomme/kloeende-lidelser/lus-og-kaemning/"),
    "sundhed_daycare_germs": (SUNDHED, "Bakterier og virus i daginstitutioner (Patienthåndbogen)",
                              "https://www.sundhed.dk/borger/patienthaandbogen/boern/sygdomme/diverse/bakterier-og-virus-i-daginstitutioner/"),
    "sundhed_daycare_sick": (SUNDHED, "Børnehave, syge børn (Patienthåndbogen)",
                             "https://www.sundhed.dk/borger/patienthaandbogen/boern/sygdomme/diverse/boernehave-syge-boern/"),
    "sundhed_immune": (SUNDHED, "Immunsystemet (Patienthåndbogen)",
                       "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/om-infektioner/immunsystemet/"),
    "sundhed_antibiotics": (SUNDHED, "Antibiotika (Patienthåndbogen)",
                            "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/sygdomme/diverse/antibiotika/"),
    "sundhed_antibiotics_children": (SUNDHED, "Antibiotika til børn, hvornår er det nødvendigt? (Patienthåndbogen)",
                                     "https://www.sundhed.dk/borger/patienthaandbogen/boern/sygdomme/antibiotikafrie-recepter/antibiotikabrug-hos-boern-hvornaar-er-det-noedvendigt/"),
    "sundhed_antibiotics_leaflet": (SUNDHED, "Antibiotika og infektioner – patientinformation",
                                    "https://sundhed.dk/content/cms/65/129465_patientinformation-antibiotika-infektioner.pdf"),
    "sundhed_cold": (SUNDHED, "Forkølelse (Patienthåndbogen)",
                     "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/sygdomme/virusinfektioner/forkoelelse/"),
    "sundhed_gastro": (SUNDHED, "Omgangssyge (virus) (Patienthåndbogen)",
                       "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/sygdomme/virusinfektioner/omgangssyge-virus/"),
    "sundhed_chickenpox": (SUNDHED, "Skoldkopper (Patienthåndbogen)",
                           "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/sygdomme/virusinfektioner/skoldkopper/"),
    "sundhed_kids_medicine": (SUNDHED, "Børn og medicin (Patienthåndbogen)",
                              "https://www.sundhed.dk/borger/patienthaandbogen/boern/sygdomme/diverse/boern-og-medicin/"),
    "sundhed_poison_plants": (SUNDHED, "Hvis dit barn har spist giftige planter (Patienthåndbogen)",
                              "https://www.sundhed.dk/borger/patienthaandbogen/akutte-sygdomme/foerstehjaelp/forgiftninger/naar-dit-barn-har-spist-giftige-planter/"),
    "sundhed_vaccination": (SUNDHED, "Vaccination – animation (Patienthåndbogen)",
                            "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/illustrationer/animationer/vaccination/"),
    "ssi_programme": (SSI, "Det danske børnevaccinationsprogram",
                      "https://www.ssi.dk/vaccinationer/boernevaccination"),
    "sundhed_wounds": (SUNDHED, "Snitsår og hudafskrabninger (Patienthåndbogen)",
                       "https://www.sundhed.dk/borger/patienthaandbogen/akutte-sygdomme/foerstehjaelp/saar-og-bloedninger/snitsaar-og-hudafskrabninger/"),
    "sundhed_wounds_big": (SUNDHED, "Akutte sårskader (Patienthåndbogen)",
                           "https://www.sundhed.dk/borger/patienthaandbogen/akutte-sygdomme/foerstehjaelp/saar-og-bloedninger/saarskader/"),
    "sundhed_burns": (SUNDHED, "Forbrændinger, førstehjælp (Patienthåndbogen)",
                      "https://www.sundhed.dk/borger/patienthaandbogen/akutte-sygdomme/sygdomme/brandskader/forbraendinger-foerstehjaelp/"),
    # kitchen hygiene, bacteria or virus?
    "sundhed_food_poisoning": (SUNDHED, "Madforgiftning (Patienthåndbogen)",
                               "https://www.sundhed.dk/borger/patienthaandbogen/mave-og-tarm/sygdomme/oevrige-sygdomme/madforgiftning/"),
    "sundhed_flu": (SUNDHED, "Influenzavaccination (Patienthåndbogen)",
                    "https://www.sundhed.dk/borger/patienthaandbogen/infektioner/sygdomme/virusinfektioner/influenzavaccination/"),
    "sundhed_impetigo": (SUNDHED, "Børnesår (impetigo) (Patienthåndbogen)",
                         "https://www.sundhed.dk/borger/patienthaandbogen/hud/sygdomme/pusholdigt-udslaet-ekskl-akne/boernesaar-impetigo/"),
    "sundhed_uti_kids": (SUNDHED, "Urinvejsinfektion hos børn (Patienthåndbogen)",
                         "https://www.sundhed.dk/borger/patienthaandbogen/boern/sygdomme/infektioner/urinvejsinfektion-hos-boern/"),
    # level 3
    "sundhed_fungus": (SUNDHED, "Svampeinfektioner (Patienthåndbogen)",
                       "https://www.sundhed.dk/borger/patienthaandbogen/hud/sygdomme/skaellende-udslaet-ekskl-eksem-og-psoriasis/svampeinfektioner/"),
    "sundhed_athletes_foot": (SUNDHED, "Fodsvamp (Patienthåndbogen)",
                              "https://www.sundhed.dk/borger/patienthaandbogen/hud/sygdomme/skaellende-udslaet-ekskl-eksem-og-psoriasis/fodsvamp/"),
    "sundhed_medicine_advice": (SUNDHED, "Medicin, generelle råd om brug (Patienthåndbogen)",
                                "https://www.sundhed.dk/borger/patienthaandbogen/sundhedsoplysning/medicininformationer/generelle-raad/medicin-generelle-raad-om-brug/"),
    "sundhed_about": (SUNDHED, "About Patienthåndbogen",
                      "https://www.sundhed.dk/borger/patienthaandbogen/om-patienthaandbogen/in-english/"),
    "sundhed_asthma_kids": (SUNDHED, "Astma hos børn (Patienthåndbogen)",
                            "https://www.sundhed.dk/borger/patienthaandbogen/lunger/sygdomme/astma/astma-hos-boern/"),
    "sundhed_asthma_treatment": (SUNDHED, "Astmabehandling af børn (Patienthåndbogen)",
                                 "https://www.sundhed.dk/borger/patienthaandbogen/lunger/sygdomme/astma/astma-behandling-af-boern/"),
    "sst_asthma_nkr": (SST, "National klinisk retningslinje for non-farmakologisk behandling af astma hos børn og unge (2015)",
                       "https://sundhedsstyrelsen.dk/-/media/Udgivelser/2015/NKR-astma-b%C3%B8rn-og-unge/National-klinisk-retningslinje-for-non-farmakologisk-behandling-af-astma-hos-boern-og-unge.ashx"),
    "sundhed_t1": (SUNDHED, "Type 1-diabetes (Patienthåndbogen)",
                   "https://www.sundhed.dk/borger/patienthaandbogen/hormoner-og-stofskifte/sygdomme/diabetes-type-1-hvad-er-det/type-1-diabetes/"),
    "sundhed_t1_kids": (SUNDHED, "Diabetes hos børn (Patienthåndbogen)",
                        "https://www.sundhed.dk/borger/patienthaandbogen/boern/sygdomme/hormonsygdomme/diabetes-hos-boern/"),
    "sundhed_insulin": (SUNDHED, "Insulinbehandling ved type 1-diabetes (Patienthåndbogen)",
                        "https://www.sundhed.dk/borger/patienthaandbogen/hormoner-og-stofskifte/sygdomme/diabetes-type-1-behandling/insulinbehandling-ved-type-1-diabetes/"),
    "sundhed_t1_control": (SUNDHED, "Kontrol ved type 1-diabetes (Patienthåndbogen)",
                           "https://www.sundhed.dk/borger/patienthaandbogen/hormoner-og-stofskifte/sygdomme/diabetes-type-1-hvem-behandler-hvad/kontrol-ved-type-1-diabetes/"),
    "sundhed_food_allergy_kids": (SUNDHED, "Kost og allergi, børn og gravide (Patienthåndbogen)",
                                  "https://www.sundhed.dk/borger/patienthaandbogen/allergi/sygdomme/foedevareallergi-og-intolerance-kostraad/kost-og-allergi-boern-og-gravide/"),
    "sundhed_food_allergy_checklist": (SUNDHED, "Tjekliste for børn med fødevareallergi eller intolerans (Patienthåndbogen)",
                                       "https://www.sundhed.dk/borger/patienthaandbogen/allergi/sygdomme/foedevareallergi-og-intolerance-tjeklister/tjekliste-for-boern-med-foedevareallergi-intolerans/"),
    "sundhed_anaphylaxis": (SUNDHED, "Allergisk shock (anafylaksi) (Patienthåndbogen)",
                            "https://www.sundhed.dk/borger/patienthaandbogen/akutte-sygdomme/sygdomme/oevrige-sygdomme/allergisk-shock-anafylaksi/"),
}

TEXTS = {
    # hands
    "talk_hands_1": ["sst_ren_rutine"],
    "talk_hands_2": ["sst_ren_rutine", "sst_hygiene_handbook"],
    "talk_hands_3": ["sst_handwash_poster"],
    "talk_hands_4": ["sst_handwash_poster", "sst_ren_rutine"],
    "step_why_before_food": ["sst_hygiene_handbook"],
    "step_why_wash_long": ["sst_handwash_poster", "sst_ren_rutine"],
    "step_why_forgotten_spots": ["sst_handwash_poster"],
    # coughs and sneezes
    "talk_sneeze_1": ["sundhed_cold"],
    "talk_sneeze_2": ["sst_ren_rutine"],
    "talk_sneeze_3": ["sst_ren_rutine"],
    "talk_sneeze_4": ["sst_ren_rutine"],
    "step_why_sneeze_where": ["sst_ren_rutine"],
    "step_why_after_nose": ["sst_ren_rutine"],
    "step_why_sick_home": ["sst_ren_rutine", "sundhed_daycare_sick"],
    # nails, hair and towels
    "talk_clean_1": ["sst_handwash_poster", "sst_hygiene_handbook"],
    "talk_clean_2": ["sst_hygiene_handbook"],
    "talk_clean_3": ["sst_hygiene_handbook"],
    "talk_clean_4": ["sundhed_lice", "sst_lice"],
    "step_why_own_towel": ["sst_hygiene_handbook"],
    "step_why_lice_dirty": ["sundhed_lice"],
    "step_why_nails_dirt": ["sst_handwash_poster", "sst_hygiene_handbook"],
    # bacteria and viruses
    "talk_germs_1": ["sundhed_immune"],
    "talk_germs_2": ["sundhed_antibiotics"],
    "talk_germs_3": ["sundhed_cold", "sundhed_daycare_germs"],
    "talk_germs_4": ["sundhed_cold", "sundhed_antibiotics_children"],
    "step_why_germs_see": ["sundhed_immune"],
    "step_why_good_bacteria": ["sundhed_antibiotics"],
    "step_why_germs_spread": ["sundhed_cold"],
    # being ill
    "talk_being_sick_1": ["sundhed_cold"],
    "talk_being_sick_2": ["sundhed_cold"],
    "talk_being_sick_3": ["sundhed_daycare_sick", "sst_ren_rutine"],
    "step_why_cold_rest": ["sundhed_cold"],
    "step_why_cold_goes": ["sundhed_cold"],
    # medicine and safety
    "talk_medicine_safety_1": ["sundhed_kids_medicine"],
    "talk_medicine_safety_2": ["sundhed_kids_medicine"],
    "talk_medicine_safety_3": ["sundhed_kids_medicine"],
    "talk_medicine_safety_4": ["sundhed_kids_medicine"],
    "close_medicine_safety_1": ["sundhed_kids_medicine"],
    "step_why_found_pills": ["sundhed_kids_medicine", "sundhed_poison_plants"],
    "step_why_friends_medicine": ["sundhed_kids_medicine"],
    "step_why_who_gives": ["sundhed_kids_medicine"],
    # the doctor and vaccines
    "talk_doctor_vaccine_2": ["sundhed_vaccination"],
    "talk_doctor_vaccine_3": ["ssi_programme"],
    "step_why_vaccine_why": ["sundhed_vaccination", "ssi_programme"],
    # the immune system
    "talk_immune_1": ["sundhed_immune"],
    "talk_immune_2": ["sundhed_wounds"],
    "talk_immune_3": ["sundhed_immune", "sundhed_vaccination"],
    "talk_immune_4": ["sundhed_vaccination"],
    "talk_immune_5": ["sundhed_cold"],
    "step_why_white_cells": ["sundhed_immune", "sundhed_vaccination"],
    "step_why_memory_cells": ["sundhed_vaccination"],
    "step_why_many_colds": ["sundhed_cold"],
    # how illnesses spread
    "talk_infections_1": ["sundhed_cold"],
    "talk_infections_2": ["sundhed_antibiotics_leaflet"],
    "talk_infections_3": ["sundhed_gastro"],
    "talk_infections_4": ["sundhed_chickenpox"],
    "talk_infections_5": ["sst_ren_rutine"],
    "step_why_cold_cause": ["sundhed_cold"],
    "step_why_stomach_hands": ["sundhed_gastro"],
    "step_why_chickenpox_once": ["sundhed_chickenpox"],
    # how vaccines work
    "talk_vaccines_1": ["sundhed_vaccination"],
    "talk_vaccines_2": ["ssi_programme"],
    "talk_vaccines_3": ["ssi_programme"],
    "talk_vaccines_4": ["ssi_programme"],
    "step_why_vaccine_train": ["sundhed_vaccination"],
    "step_why_vaccine_others": ["ssi_programme"],
    "step_why_vaccine_free": ["ssi_programme"],
    # medicine and antibiotics
    "talk_medicine_1": ["sundhed_kids_medicine"],
    "talk_medicine_2": ["sundhed_kids_medicine"],
    "talk_medicine_3": ["sundhed_kids_medicine"],
    "talk_medicine_4": ["sundhed_antibiotics", "sundhed_cold"],
    "talk_medicine_5": ["sundhed_antibiotics_children"],
    "talk_medicine_6": ["sundhed_kids_medicine"],
    "close_medicine_1": ["sundhed_kids_medicine"],
    "step_why_antibiotics_cold": ["sundhed_cold", "sundhed_antibiotics"],
    "step_why_read_package": ["sundhed_kids_medicine"],
    "step_why_ask_who": ["sundhed_kids_medicine"],
    # small first aid
    "talk_first_aid_1": ["sundhed_wounds"],
    "talk_first_aid_2": ["sundhed_wounds"],
    "talk_first_aid_3": ["sundhed_burns"],
    "talk_first_aid_4": ["sundhed_burns", "sundhed_wounds_big"],
    "step_why_small_cut": ["sundhed_wounds"],
    "step_why_burn_water": ["sundhed_burns"],
    "step_why_big_burn": ["sundhed_burns"],
    # answers to everyday questions
    "qa_bacteria_virus": ["sundhed_antibiotics"],
    "qa_vaccine_how": ["sundhed_vaccination"],
    "qa_wash_long": ["sst_handwash_poster"],
    "qa_cold_spread": ["sundhed_cold"],
    "qa_antibiotics_cold": ["sundhed_cold"],
    # kitchen hygiene
    "talk_kitchen_1": ["sundhed_food_poisoning"],
    "talk_kitchen_2": ["sst_hygiene_handbook"],
    "talk_kitchen_3": ["sst_hygiene_handbook"],
    "talk_kitchen_4": ["sundhed_food_poisoning"],
    "talk_kitchen_5": ["sst_hygiene_handbook"],
    "talk_kitchen_6": ["sundhed_food_poisoning"],
    "step_why_kitchen_meat": ["sst_hygiene_handbook"],
    "step_why_leftovers": ["sundhed_food_poisoning"],
    "step_why_reheat": ["sundhed_food_poisoning"],
    "step_why_rinse_fruit": ["sundhed_food_poisoning"],
    # bacteria or virus?
    "talk_germ_sort_1": ["sundhed_antibiotics"],
    "talk_germ_sort_2": ["sundhed_cold", "sundhed_flu", "sundhed_chickenpox"],
    "talk_germ_sort_3": ["sundhed_impetigo", "sundhed_uti_kids"],
    "talk_germ_sort_4": ["sundhed_antibiotics_children"],
    "step_why_sort_flu": ["sundhed_flu"],
    "step_why_sort_chickenpox": ["sundhed_chickenpox"],
    "step_why_sort_impetigo": ["sundhed_impetigo"],
    "step_why_sort_bladder": ["sundhed_uti_kids"],
    # level 3: bacteria, viruses and fungi
    "talk_microbes_1": ["sundhed_antibiotics", "sundhed_fungus"],
    "talk_microbes_2": ["sundhed_fungus"],
    "talk_microbes_3": ["sundhed_athletes_foot"],
    "talk_microbes_4": ["sundhed_antibiotics"],
    "talk_microbes_5": ["sundhed_antibiotics"],
    "talk_microbes_6": ["sundhed_antibiotics"],
    "step_why_fungus_spread": ["sundhed_athletes_foot"],
    "step_why_resistant_who": ["sundhed_antibiotics"],
    "step_why_antibiotics_more": ["sundhed_antibiotics"],
    "step_why_finish_course": ["sundhed_antibiotics"],
    # level 3: how medicine works
    "talk_medicine_body_1": ["sundhed_medicine_advice"],
    "talk_medicine_body_2": ["sundhed_medicine_advice"],
    "talk_medicine_body_3": ["sundhed_medicine_advice"],
    "talk_medicine_body_4": ["sundhed_medicine_advice"],
    "talk_medicine_body_5": ["sundhed_medicine_advice"],
    "talk_medicine_body_6": ["sundhed_medicine_advice"],
    "step_why_leaflet": ["sundhed_medicine_advice"],
    "step_why_side_effect": ["sundhed_medicine_advice"],
    "step_why_triangle": ["sundhed_medicine_advice"],
    "step_why_old_medicine": ["sundhed_medicine_advice"],
    "close_medicine_body_1": ["sundhed_kids_medicine", "sundhed_medicine_advice"],
    # level 3: reliable health information
    "talk_health_info_3": ["sundhed_about"],
    "talk_health_info_4": ["sundhed_medicine_advice"],
    "step_why_ringworm": ["sundhed_fungus"],
    "step_why_t1_sweets": ["sundhed_t1"],
    "step_why_who_wrote": ["sundhed_about"],
    # level 3: chronic illnesses
    "talk_chronic_1": ["sundhed_asthma_kids"],
    "talk_chronic_2": ["sundhed_asthma_kids", "sundhed_asthma_treatment"],
    "talk_chronic_3": ["sst_asthma_nkr"],
    "talk_chronic_4": ["sundhed_t1_kids", "sundhed_insulin", "sundhed_t1_control"],
    "talk_chronic_5": ["sundhed_food_allergy_kids"],
    "talk_chronic_6": ["sundhed_anaphylaxis"],
    "talk_chronic_7": ["sundhed_anaphylaxis", "sundhed_food_allergy_checklist"],
    "step_why_asthma_sport": ["sst_asthma_nkr"],
    "step_why_allergy_shock": ["sundhed_anaphylaxis"],
    "step_why_insulin_from": ["sundhed_t1", "sundhed_insulin"],
    "step_why_party_food": ["sundhed_food_allergy_checklist"],
    # the hand washing buddy
    "wash_start": ["sst_handwash_poster", "sst_ren_rutine"],
}

#: texts that say nothing about health, so they have no source
FRAMES = ["close_hands_1", "talk_being_sick_4", "step_why_tell_grownup", "talk_doctor_vaccine_1",
          "talk_doctor_vaccine_4", "step_why_ask_doctor",
          # level 3: how to judge what you read – no health claim of its own
          "talk_health_info_1", "talk_health_info_2", "talk_health_info_5", "step_why_share_claim"]


def main():
    data = {
        "_about": "Where every text the health teacher says about health comes from. 'texts' maps a dialog key (the same in every language) to its sources; 'checked' is the day the source was last read through. 'frames' are texts that say nothing about health (\"would you like to practise?\") and so have no source. Only sundhed.dk, Sundhedsstyrelsen and Statens Serum Institut. The numbers to call are in teacher-core's care.json, each with its own source.",
        "sources": {sid: {"name": name, "title": title, "url": url, "checked": CHECKED}
                    for sid, (name, title, url) in SOURCES.items()},
        "texts": TEXTS,
        "frames": FRAMES,
    }
    (ROOT / "sources.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(SOURCES), "sources,", len(TEXTS), "texts,", len(FRAMES), "frames")


if __name__ == "__main__":
    main()
