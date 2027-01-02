"""Friendly command line for ai-automation-toolkit.

Every command only plans, drafts or checks and prints the result as JSON
(or plain text for briefings/summaries). Nothing is sent, bought, deleted
or scheduled: a human reads the output and decides.

Examples:
    automation-toolkit reminder "call mom in 2 hours"
    automation-toolkit reminder "ligar para mãe em 30 minutos"
    automation-toolkit organize photo.jpg report.pdf song.mp3
    automation-toolkit price 100 79.9 --target 85
    automation-toolkit study math history --days 7
    automation-toolkit actions "TODO: call Ana" "lembrar de: pagar conta"
"""

from __future__ import annotations

import argparse
import json
import sys

from automation_toolkit import (
    __version__,
    extract_action_items,
    one_button_start,
    organize_files_plan,
    parse_reminder,
    price_watch,
    study_plan,
    summarize_text,
)


def _print_json(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="automation-toolkit",
        description="Safe automation helpers. Plans and drafts only; "
                    "a human always decides.",
    )
    parser.add_argument("--version", action="version",
                        version=f"ai-automation-toolkit {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser(
        "start",
        help="configure autonomous-by-exception mode; prints the plan")
    p.add_argument("--owner", default="GLOBAL")
    p.add_argument("--purpose", default="home")
    p.add_argument("--language", default="")
    p.add_argument("--country", default="")
    p.add_argument("--schedule", default="")
    p.add_argument("--max-actions", type=int, default=None)

    sub.add_parser("autonomy", help="what runs with no person per task, "
                   "plus a simulated shift")

    sub.add_parser("ros2-mqtt", help="ROS 2 / MQTT shadow adapters: "
                   "catalog + offline conformance (plan only, "
                   "nothing connects or moves)")

    sub.add_parser("conformance-kit", help="manufacturer conformance "
                   "kit: checklist report + fault-injection "
                   "simulation (shadow only, certifies nothing)")

    sub.add_parser("everyday-areas", help="accessibility, civil "
                   "emergencies, family farming, small shops: "
                   "plan/checklist only, nothing executes")

    sub.add_parser("construction-robots", help="builder robots / "
                   "humanoids for general construction: team plan + "
                   "shift simulation, nothing commands a real robot")

    sub.add_parser("lifesaving-robots", help="BEACH lifesaving "
                   "robots only (salva-vidas, praia): mission plan "
                   "+ simulation, nothing commands a real robot")

    sub.add_parser("firefighter-robots", help="firefighter robots "
                   "(bombeiros: fire, collapse, flood): mission "
                   "plan + simulation, separate from beach "
                   "lifesaving")

    sub.add_parser("hospital-robots", help="hospital robots "
                   "(logistics/support, never treatment): team "
                   "plan + simulation, nothing commands a real "
                   "robot or medical device")

    sub.add_parser("eldercare-robots", help="eldercare robots "
                   "(home/care home, with consent): team plan + "
                   "simulation, separate from hospital robots")

    sub.add_parser("farm-robots", help="farm / harvest robots "
                   "(scouting, planting, weeding, harvest, packing): "
                   "team plan + simulation, never sprays chemicals, "
                   "nothing commands a real robot")

    sub.add_parser("ocean-cleanup-robots", help="ocean and beach "
                   "cleanup robots (beach litter, floating debris, "
                   "mangrove, sorting): team plan + simulation, "
                   "never handles hazardous waste or wildlife")

    sub.add_parser("sewer-drain-robots", help="sewer and drain "
                   "inspection/cleaning robots (pipe camera, "
                   "blockage location, water-jet support plan): "
                   "team plan + simulation, never confined-space "
                   "entry or raw sewage")

    sub.add_parser("exploration-robots", help="space exploration "
                   "+ deep-sea robots (rover, orbital inspection, "
                   "ROV/AUV survey, wreck documentation): team "
                   "plan + simulation, domains strictly apart, "
                   "never commands a real vehicle")

    sub.add_parser("teaching-library-robots", help="teaching + "
                   "library robots (classroom assistant, tutoring "
                   "practice, shelving, returns): team plan + "
                   "simulation, teacher/librarian in charge, "
                   "never records children")

    sub.add_parser("delivery-logistics-robots", help="delivery + "
                   "logistics robots (warehouse picking, returns, "
                   "sidewalk/drone delivery support): team plan + "
                   "simulation, never opens parcels or enters homes")

    sub.add_parser("classroom-teacher-robots", help="classroom "
                   "teacher robots (guided lesson, reading, language, "
                   "practice, preparation): human teacher always "
                   "present, never grades/disciplines/collects child data")

    sub.add_parser("infrastructure-inspection-robots", help="bridge/tunnel + power-plant inspection robots: survey plan, never repairs/operates/enters confined spaces")

    sub.add_parser("reforestation-robots", help="reforestation / planting robots: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("smart-home", help="smart home assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("pets-care", help="pets care assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("personal-finance", help="personal finance assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("housing", help="housing assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("restaurants", help="restaurants assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bakeries", help="bakeries assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("hotels", help="hotels assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("gyms", help="gyms assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("workshops", help="workshops / repair shops assistant: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("industrial-shadow", help="opc ua / modbus shadow adapters: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("conformance-sbom", help="signable conformance report + sbom: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("visual-builder", help="visual builder (drag blocks): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("encrypted-memory", help="optional encrypted memory (opt-in): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("plugin-sandbox", help="plugin sandbox: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("ten-minute-test-kit", help="10-minute test kit + feedback: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("robot-visual-simulation", help="clickable visual simulation of robot systems: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("preventive-health", help="preventive health testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("education-testable", help="education testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("elderly-children-testable", help="elderly and children testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-depth", help="recipe depth audit and deepening: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("language-review", help="native language review queue: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("release-signing-badges", help="release signing and badge freshness: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fuzz-security-audit", help="fuzzing and security audit for all robot systems: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-simulator-all", help="demo and simulator for all systems: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-manufacturer-guides", help="sector test guides and manufacturer connection guide: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("accessibility-testable", help="accessibility testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("civil-emergencies-testable", help="civil emergencies testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("family-farming-testable", help="family farming testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("small-shops-testable", help="small shops testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("local-transport-testable", help="local transport testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("home-energy-testable", help="home energy testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("environment-testable", help="environment testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deep-recipe-pack", help="deep recipe pack builder: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("food-security-testable", help="food security testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("digital-literacy-testable", help="digital literacy testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("work-safety-testable", help="work safety testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("culture-heritage-testable", help="culture and heritage testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("language-phrase-packs", help="language phrase packs and review packets: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("safety-redteam-expansion", help="safety red-team expansion: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-guided-tours", help="demo guided tours for every audience: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tester-feedback-triage", help="tester feedback triage and sector guides: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("water-sanitation-home", help="water and sanitation at home testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("housing-repairs-triage", help="housing repairs triage testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("childcare-routines-guardian", help="childcare routines with guardian testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("youth-mentoring", help="youth mentoring labels testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("disability-led-services", help="disability-led services testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("migrant-welcome", help="migrant welcome logistics testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("refugee-shelter", help="refugee shelter logistics testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("homeless-outreach", help="homeless outreach logistics testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("food-bank-logistics", help="food bank logistics testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-kitchen", help="community kitchen testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("urban-gardens", help="urban gardens testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("seed-libraries", help="seed libraries testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tool-libraries", help="tool libraries testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("repair-cafes", help="repair cafes testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bike-kitchens", help="bike kitchens testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-transport", help="community transport testable categories: plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("park-maintenance-robots", help="park maintenance robots (simulation/shadow): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("selective-collection-robots", help="selective collection robots (simulation/shadow): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("mobile-library-support", help="mobile library support (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("roof-inspection-robots", help="roof inspection robots (simulation/shadow): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("urban-river-cleanup-robots", help="urban river cleanup robots (simulation/shadow): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("new-professions-assistants", help="new professions assistants (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("condominiums-street-markets", help="condominiums and street markets (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-venues-markets", help="community venues and municipal markets (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("offline-phone-base", help="full offline mode on phone (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("voice-accessibility-base", help="voice accessibility base (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("plan-export-print", help="export plan as pdf/print draft (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("plan-version-history", help="plan version history (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("power-comms-failure", help="power and communication failure simulation (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("plan-b-fallback", help="plan-b fallback test (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("consent-audit", help="consent audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("emergency-phrases-country", help="emergency phrases by country (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bilingual-signs", help="bilingual signs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("simple-technical-glossary", help="simple technical glossary (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("school-real-test-script", help="school real-test script with evidence form (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("farm-real-test-script", help="farm real-test script with evidence form (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("shop-real-test-script", help="shop real-test script with evidence form (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("beach-real-test-script", help="beach real-test script with evidence form (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("feedback-return-pack", help="real-test return and feedback form pack (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("warehouse-ergonomics-labels", help="warehouse ergonomics labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("delivery-rider-safety", help="delivery rider safety (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("street-vendor-support", help="street vendor support (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("market-traders", help="market traders (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("artisan-cooperatives", help="artisan cooperatives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fisher-cooperatives", help="fisher cooperatives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("farmer-cooperatives", help="farmer cooperatives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("women-cooperatives", help="women cooperatives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("youth-cooperatives", help="youth cooperatives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("elder-cooperatives", help="elder cooperatives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("microcredit-education", help="microcredit education (no lending) (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("insurance-education", help="insurance education (no selling) (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tax-education", help="tax education (no filing) (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("legal-aid-intake", help="legal aid intake labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("consumer-rights-education", help="consumer rights education (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tenant-rights-education", help="tenant rights education (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("worker-rights-education", help="worker rights education (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("voter-education-nonpartisan", help="voter education (nonpartisan) (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("civic-services-navigation", help="civic services navigation (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("public-library-programs", help="public library programs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("museum-education", help="museum education (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("science-clubs", help="science clubs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("coding-clubs", help="coding clubs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("robotics-clubs", help="robotics clubs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("astronomy-clubs", help="astronomy clubs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("nature-clubs", help="nature clubs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sports-clubs", help="sports clubs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("music-schools", help="music schools (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("art-schools", help="art schools (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("dance-schools", help="dance schools (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("theatre-groups", help="theatre groups (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-radio", help="community radio (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-newspapers", help="community newspapers (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("local-history-archives", help="local history archives (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-top-100-recipes", help="deepen top 100 recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-health-recipes", help="deepen health recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-education-recipes", help="deepen education recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-elderly-recipes", help="deepen elderly recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-children-recipes", help="deepen children recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-farm-recipes", help="deepen farm recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-shop-recipes", help="deepen shop recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-home-recipes", help="deepen home recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-emergency-recipes", help="deepen emergency recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("deepen-accessibility-recipes", help="deepen accessibility recipes (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-example-packs-pt", help="recipe example packs pt (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-example-packs-en", help="recipe example packs en (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-example-packs-es", help="recipe example packs es (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-edge-case-library", help="recipe edge-case library (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-rollback-library", help="recipe rollback library (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-approval-stop-library", help="recipe approval-stop library (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-consent-library", help="recipe consent library (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-official-source-library", help="recipe official-source library (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-evidence-labels-audit", help="recipe evidence labels audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-duplication-audit", help="recipe duplication audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-naming-audit", help="recipe naming audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-cli-coverage-audit", help="recipe cli coverage audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-doc-coverage-audit", help="recipe doc coverage audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("recipe-test-coverage-audit", help="recipe test coverage audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("phrase-packs-top-50-languages", help="phrase packs top 50 languages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("phrase-packs-next-50-languages", help="phrase packs next 50 languages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("phrase-packs-remaining-languages", help="phrase packs remaining languages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("emergency-phrases-all-languages", help="emergency phrases all languages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("health-phrases-priority-languages", help="health phrases priority languages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("school-phrases-priority-languages", help="school phrases priority languages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sign-language-interpreter-packets-country", help="sign-language interpreter packets by country (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("code-audit-static-labels", help="code audit static labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("code-audit-dependency-labels", help="code audit dependency labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("break-tests-fuzz-labels", help="break tests fuzz labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("break-tests-redteam-labels", help="break tests red-team labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-search-filters", help="demo search filters (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-filter-accessibility-labels", help="demo filter accessibility labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("guides-plain-language-labels", help="guides plain language labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("guides-video-script-labels", help="guides video script labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("video-caption-labels", help="video caption labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("examples-100-plans-pack-a", help="examples 100 plans pack a (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("examples-100-plans-pack-b", help="examples 100 plans pack b (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("examples-100-plans-pack-c", help="examples 100 plans pack c (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("examples-100-plans-pack-d", help="examples 100 plans pack d (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("languages-phrase-audit-labels", help="languages phrase audit labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("languages-native-review-queue-labels", help="languages native review queue labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("security-permission-audit-labels", help="security permission audit labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("security-credential-leakage-labels", help="security secret leakage labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("accessibility-demo-audit-labels", help="accessibility demo audit labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("accessibility-voice-labels", help="accessibility voice labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("performance-load-labels", help="performance load labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("performance-offline-labels", help="performance offline labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("feedback-triage-labels", help="feedback triage labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("feedback-return-form-labels", help="feedback return form labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("code-audit-test-coverage-labels", help="code audit test coverage labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("break-tests-edge-case-labels", help="break tests edge-case labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-search-ranking-labels", help="demo search ranking labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("guides-sector-video-labels", help="guides sector video labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("examples-plan-gallery-labels", help="examples plan gallery labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("languages-dialect-labels", help="languages dialect labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("security-consent-audit-labels", help="security consent audit labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("accessibility-plain-language-labels", help="accessibility plain language labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("performance-memory-labels", help="performance memory labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("rural-transport", help="rural transport (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("island-logistics", help="island logistics (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("mountain-communities", help="mountain communities (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("desert-communities", help="desert communities (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("arctic-communities", help="arctic communities (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("coastal-communities", help="coastal communities (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("river-communities", help="river communities (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("forest-communities", help="forest communities (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fishing-villages", help="fishing villages (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("mining-towns-safety-labels", help="mining towns safety labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("factory-worker-wellbeing", help="factory worker wellbeing (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("dialect-notes-collection", help="dialect notes collection (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("pronunciation-labels", help="pronunciation labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("right-to-left-layout-checks", help="right-to-left layout checks (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("complex-script-layout-checks", help="complex script layout checks (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("low-resource-language-packets", help="low-resource language packets (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("indigenous-language-consent-packets", help="indigenous language consent packets (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("native-review-volunteer-onboarding", help="native review volunteer onboarding (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("native-review-quality-checklist", help="native review quality checklist (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("translation-dispute-process", help="translation dispute process (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("language-registry-freshness-audit", help="language registry freshness audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("redteam-dangerous-requests-expansion", help="red-team dangerous requests expansion (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("redteam-credential-leakage", help="red-team credential leakage (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("redteam-domain-mixing", help="red-team domain mixing (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("redteam-approval-bypass", help="red-team approval bypass (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("redteam-prompt-injection-labels", help="red-team prompt injection labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("permission-audit-all-systems", help="permission audit all systems (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("network-audit-all-systems", help="network audit all systems (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("dependency-audit-labels", help="dependency audit labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("log-privacy-audit", help="log privacy audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("data-minimization-audit", help="data minimization audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("consent-audit-labels", help="consent audit labels (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("child-safety-audit", help="child safety audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("elder-safety-audit", help="elder safety audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("medical-boundary-audit", help="medical boundary audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("vehicle-boundary-audit", help="vehicle boundary audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("industrial-boundary-audit", help="industrial boundary audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("emergency-boundary-audit", help="emergency boundary audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fuzz-all-cli-commands", help="fuzz all cli commands (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fuzz-all-catalogs", help="fuzz all catalogs (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fuzz-team-plans", help="fuzz team plans (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fuzz-safety-gates", help="fuzz safety gates (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fuzz-draft-plans", help="fuzz draft plans (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("supply-chain-sbom-refresh", help="supply-chain sbom refresh (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("release-signing-drill", help="release signing drill (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("badge-freshness-drill", help="badge freshness drill (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("incident-response-playbook", help="incident response playbook draft (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("guided-tours-all-audiences", help="guided tours all audiences (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-accessibility-audit", help="demo accessibility audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-offline-audit", help="demo offline audit (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("demo-language-parity", help="demo pt/en/es parity (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("simulator-all-robot-systems", help="simulator all robot systems (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("simulator-everyday-areas", help="simulator everyday areas (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("visual-builder-examples", help="visual builder examples (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-clinic-logistics", help="sector guide: clinic logistics (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-market", help="sector guide: market (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-shelter", help="sector guide: shelter (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-library", help="sector guide: library (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-school", help="sector guide: school (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-farm", help="sector guide: farm (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-shop", help="sector guide: shop (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-hospital-logistics", help="sector guide: hospital logistics (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-beach", help="sector guide: beach (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-workshop", help="sector guide: workshop (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-hotel", help="sector guide: hotel (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-gym", help="sector guide: gym (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-bakery", help="sector guide: bakery (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sector-guide-restaurant", help="sector guide: restaurant (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("manufacturer-adapter-checklist", help="manufacturer adapter checklist (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("manufacturer-shadow-pilot-guide", help="manufacturer shadow pilot guide (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("manufacturer-emergency-stop-guide", help="manufacturer emergency-stop guide (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("manufacturer-handover-guide", help="manufacturer handover guide (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tester-onboarding-guide", help="tester onboarding guide (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tester-feedback-triage-depth", help="tester feedback triage depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bug-report-templates", help="bug report templates (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("safety-report-templates", help="safety report templates (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("translation-feedback-templates", help="translation feedback templates (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("warehouse-robots-depth", help="warehouse robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("hospital-logistics-depth", help="hospital logistics depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("eldercare-depth", help="eldercare depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("farm-robots-depth", help="farm robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("ocean-cleanup-depth", help="ocean cleanup depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sewer-robots-depth", help="sewer robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("exploration-robots-depth", help="exploration robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("teaching-robots-depth", help="teaching robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("classroom-teacher-depth", help="classroom teacher robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("delivery-robots-depth", help="delivery robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("infrastructure-inspection-depth", help="infrastructure inspection depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("reforestation-robots-depth", help="reforestation robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("construction-robots-depth", help="construction robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("lifesaving-beach-depth", help="lifesaving beach robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("firefighter-robots-depth", help="firefighter robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("home-robots-depth", help="home robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("pet-care-robots-depth", help="pet care robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("retail-robots-depth", help="retail robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("hotel-robots-depth", help="hotel robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("library-robots-depth", help="library robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("museum-robots-depth", help="museum robots depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("airport-logistics-shadow", help="airport logistics shadow (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("port-logistics-shadow", help="port logistics shadow (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("rail-logistics-shadow", help="rail logistics shadow (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("metro-transit-shadow", help="metro transit shadow (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bus-depot-shadow", help="bus depot shadow (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("ferry-terminal-shadow", help="ferry terminal shadow (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("stadium-operations-depth", help="stadium operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("theatre-operations-depth", help="theatre operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("cinema-operations-depth", help="cinema operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("zoo-operations-depth", help="zoo operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("aquarium-operations-depth", help="aquarium operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("botanical-garden-depth", help="botanical garden depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("market-hall-depth", help="market hall depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("food-bank-depth", help="food bank depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-kitchen-depth", help="community kitchen depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("urban-garden-depth", help="urban garden depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("seed-library-depth", help="seed library depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tool-library-depth", help="tool library depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("repair-cafe-depth", help="repair cafe depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bike-kitchen-depth", help="bike kitchen depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("park-maintenance-depth", help="park maintenance depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("selective-collection-depth", help="selective collection depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("mobile-library-depth", help="mobile library depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("roof-inspection-depth", help="roof inspection depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("urban-river-cleanup-depth", help="urban river cleanup depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("condominium-operations-depth", help="condominium operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("street-market-depth", help="street market depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("community-venues-depth", help="community venues depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("municipal-market-depth", help="municipal market depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("memorial-care-depth", help="memorial care depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("school-operations-depth", help="school operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("university-operations-depth", help="university operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("clinic-reception-depth", help="clinic reception depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("pharmacy-logistics-depth", help="pharmacy logistics depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("veterinary-clinic-depth", help="veterinary clinic depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("animal-shelter-depth", help="animal shelter depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("greenhouse-operations-depth", help="greenhouse operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("orchard-operations-depth", help="orchard operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("dairy-farm-depth", help="dairy farm depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("poultry-farm-depth", help="poultry farm depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fish-market-depth", help="fish market depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("flour-mill-depth", help="flour mill depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("coffee-roastery-depth", help="coffee roastery depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("tea-house-depth", help="tea house depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("bookstore-operations-depth", help="bookstore operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("toy-library-depth", help="toy library depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("sports-facility-depth", help="sports facility depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("swimming-pool-depth", help="swimming pool operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("beach-operations-depth", help="beach operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("campsite-operations-depth", help="campsite operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("hostel-operations-depth", help="hostel operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("coworking-space-depth", help="coworking space depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("makerspace-operations-depth", help="makerspace operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("fablab-operations-depth", help="fablab operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("observatory-operations-depth", help="observatory operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("planetarium-operations-depth", help="planetarium operations depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("science-museum-depth", help="science museum depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("history-museum-depth", help="history museum depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("art-gallery-depth", help="art gallery depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("concert-hall-depth", help="concert hall depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("conference-centre-depth", help="conference centre depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("exhibition-centre-depth", help="exhibition centre depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("public-archive-depth", help="public archive depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("lighthouse-visitor-depth", help="lighthouse visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("heritage-windmill-depth", help="heritage windmill depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("railway-museum-depth", help="railway museum depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("aviation-museum-depth", help="aviation museum depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("maritime-museum-depth", help="maritime museum depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("textile-mill-heritage-depth", help="textile mill heritage depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("pottery-studio-depth", help="pottery studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("glass-studio-depth", help="glass studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("print-workshop-depth", help="print workshop depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("music-studio-depth", help="music studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("recording-studio-depth", help="recording studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("film-studio-depth", help="film studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("animation-studio-depth", help="animation studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("game-studio-depth", help="game studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("design-studio-depth", help="design studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("architecture-studio-depth", help="architecture studio depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("engineering-workshop-depth", help="engineering workshop depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("electronics-lab-depth", help="electronics lab depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("chemistry-teaching-lab-depth", help="chemistry teaching lab depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("physics-teaching-lab-depth", help="physics teaching lab depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("biology-teaching-lab-depth", help="biology teaching lab depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("earth-science-lab-depth", help="earth science lab depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("weather-station-depth", help="weather station depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("water-treatment-visitor-depth", help="water treatment visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("recycling-centre-depth", help="recycling centre depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("compost-facility-depth", help="compost facility depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("seed-bank-depth", help="seed bank depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("tree-nursery-depth", help="tree nursery depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("botanical-seed-exchange-depth", help="botanical seed exchange depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("community-darkroom-depth", help="community darkroom depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("amateur-radio-club-depth", help="amateur radio club depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")

    sub.add_parser("model-railway-club-depth", help="model railway club depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("astronomy-society-depth", help="astronomy society depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("chess-club-depth", help="chess club depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("board-game-cafe-depth", help="board game cafe depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("escape-room-venue-depth", help="escape room venue depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("climbing-gym-depth", help="climbing gym depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("skate-park-depth", help="skate park depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("archery-range-depth", help="archery range depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("rowing-club-depth", help="rowing club depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("sailing-school-depth", help="sailing school depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("surf-school-depth", help="surf school depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("dive-centre-depth", help="dive centre depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("horse-riding-school-depth", help="horse riding school depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("dog-training-school-depth", help="dog training school depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("falconry-centre-depth", help="falconry centre depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("butterfly-house-depth", help="butterfly house depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("reptile-house-depth", help="reptile house depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("wildlife-rehabilitation-depth", help="wildlife rehabilitation depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("marine-mammal-sanctuary-depth", help="marine mammal sanctuary depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("elephant-sanctuary-depth", help="elephant sanctuary depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("primate-sanctuary-depth", help="primate sanctuary depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("wolf-sanctuary-depth", help="wolf sanctuary depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("bear-sanctuary-depth", help="bear sanctuary depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("big-cat-sanctuary-depth", help="big cat sanctuary depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("penguin-colony-visitor-depth", help="penguin colony visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("seabird-colony-visitor-depth", help="seabird colony visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("turtle-nesting-beach-depth", help="turtle nesting beach depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("coral-reef-visitor-depth", help="coral reef visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("mangrove-boardwalk-depth", help="mangrove boardwalk depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("wetland-reserve-depth", help="wetland reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("peat-bog-reserve-depth", help="peat bog reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("sand-dune-reserve-depth", help="sand dune reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("salt-marsh-reserve-depth", help="salt marsh reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("estuary-visitor-depth", help="estuary visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("riverbank-restoration-depth", help="riverbank restoration depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("lake-shore-visitor-depth", help="lake shore visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("waterfall-visitor-depth", help="waterfall visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("canyon-visitor-depth", help="canyon visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("cave-visitor-depth", help="cave visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("glacier-visitor-depth", help="glacier visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("volcano-observatory-visitor-depth", help="volcano observatory visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("hot-spring-visitor-depth", help="hot spring visitor depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("forest-canopy-walk-depth", help="forest canopy walk depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("ancient-woodland-depth", help="ancient woodland depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("meadow-reserve-depth", help="meadow reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("heathland-reserve-depth", help="heathland reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("moorland-reserve-depth", help="moorland reserve depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("alpine-hut-depth", help="alpine hut depth (plan/simulation): plan/simulation only, named responsible person, red tasks professional/owner-only")
    sub.add_parser("area-batches", help="closing plan-template-only "
                   "areas batch A: family/children, office, "
                   "fishing/aquaculture, mental wellbeing "
                   "(plan/checklist only)")

    p = sub.add_parser("trust", help="tamper-evident audit chain, "
                       "readable owner policy simulator, seeded "
                       "fuzz campaign (check only, nothing executes)")
    p.add_argument("--fuzz-cases", type=int, default=500)
    p.add_argument("--seed", type=int, default=20261230)

    p = sub.add_parser("reminder", help='parse "call mom in 2 hours" (EN/PT/ES/FR/DE/IT)')
    p.add_argument("text")

    p = sub.add_parser("organize", help="plan file organization, move nothing")
    p.add_argument("paths", nargs="+")

    p = sub.add_parser("price", help="compare two prices you collected")
    p.add_argument("previous", type=float)
    p.add_argument("current", type=float)
    p.add_argument("--target", type=float, default=None)

    p = sub.add_parser("study", help="spread topics over days with review")
    p.add_argument("topics", nargs="+")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--minutes", type=int, default=60)

    p = sub.add_parser("actions", help="pull action items out of note lines")
    p.add_argument("lines", nargs="+")

    p = sub.add_parser("summarize", help="offline extractive summary")
    p.add_argument("text")
    p.add_argument("--sentences", type=int, default=3)

    p = sub.add_parser("app", help="open the one-button local app (localhost)")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)

    sub.add_parser("doctor", help="check version, recipes and safety lab")
    sub.add_parser("safety-lab", help="dedupe, rollback, audit, priority demo")
    p = sub.add_parser("sector", help="show one sector example")
    p.add_argument("name", nargs="?", default="home")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "start":
            limits = {}
            if args.max_actions is not None:
                if args.max_actions < 0:
                    raise ValueError("--max-actions must be >= 0")
                limits["max_actions"] = args.max_actions
            result = one_button_start(
                args.owner, args.purpose,
                responsible_on_call=True,
                language=args.language, country=args.country,
                limits=limits, schedule=args.schedule)
            _print_json(result)
            return 0 if result["ok"] else 2
        if args.command == "reminder":
            result = parse_reminder(args.text)
            _print_json({"what": result["what"],
                         "when": result["when"].isoformat(timespec="minutes")})
        elif args.command == "autonomy":
            import automation_autonomy
            chart = automation_autonomy.autonomy_map()
            _print_json({"families": chart["total"],
                         "levels": chart["counts"],
                         "meaning": chart["meaning"],
                         "simulated_shift":
                             automation_autonomy.simulate_shift()})
        elif args.command == "ros2-mqtt":
            import automation_ros2_mqtt_shadow as shadow
            _print_json({"catalog": shadow.ros2_mqtt_catalog(),
                         "conformance": shadow.ros2_mqtt_conformance()})
        elif args.command == "conformance-kit":
            import automation_conformance_kit as kit
            _print_json({
                "catalog": kit.conformance_catalog(),
                "fault_simulation": kit.run_fault_simulation(),
                "self_check": kit.run_all_tests()})
        elif args.command == "everyday-areas":
            import automation_everyday_areas as areas
            _print_json({"catalog": areas.everyday_areas_catalog(),
                         "self_check": areas.run_all_tests()})
        elif args.command == "construction-robots":
            import automation_construction_robots as builders
            _print_json({"catalog":
                         builders.construction_robots_catalog(),
                         "self_check": builders.run_all_tests()})
        elif args.command == "lifesaving-robots":
            import automation_lifesaving_robots as rescue
            _print_json({"catalog":
                         rescue.beach_lifesaving_catalog(),
                         "self_check": rescue.run_all_tests()})
        elif args.command == "firefighter-robots":
            import automation_lifesaving_robots as rescue
            _print_json({"catalog":
                         rescue.firefighter_robots_catalog(),
                         "self_check": rescue.run_all_tests()})
        elif args.command == "hospital-robots":
            import automation_care_robots as care
            _print_json({"catalog": care.hospital_robots_catalog(),
                         "self_check": care.run_all_tests()})
        elif args.command == "eldercare-robots":
            import automation_care_robots as care
            _print_json({"catalog": care.eldercare_robots_catalog(),
                         "self_check": care.run_all_tests()})
        elif args.command == "farm-robots":
            import automation_farm_robots as farm
            _print_json({"catalog": farm.farm_robots_catalog(),
                         "self_check": farm.run_all_tests()})
        elif args.command == "ocean-cleanup-robots":
            import automation_ocean_cleanup_robots as ocean
            _print_json({"catalog":
                         ocean.ocean_cleanup_robots_catalog(),
                         "self_check": ocean.run_all_tests()})
        elif args.command == "sewer-drain-robots":
            import automation_sewer_drain_robots as sewer
            _print_json({"catalog":
                         sewer.sewer_drain_robots_catalog(),
                         "self_check": sewer.run_all_tests()})
        elif args.command == "exploration-robots":
            import automation_exploration_robots as exploration
            _print_json({"catalog":
                         exploration.exploration_robots_catalog(),
                         "self_check": exploration.run_all_tests()})
        elif args.command == "teaching-library-robots":
            import automation_teaching_library_robots as tl
            _print_json({"catalog": tl.teaching_library_robots_catalog(),
                         "self_check": tl.run_all_tests()})
        elif args.command == "delivery-logistics-robots":
            import automation_delivery_logistics_robots as dl
            _print_json({"catalog": dl.delivery_logistics_robots_catalog(),
                         "self_check": dl.run_all_tests()})
        elif args.command == "classroom-teacher-robots":
            import automation_classroom_teacher_robots as ct
            _print_json({"catalog": ct.classroom_teacher_robots_catalog(),
                         "self_check": ct.run_all_tests()})
        elif args.command == "infrastructure-inspection-robots":
            import automation_infrastructure_inspection_robots as ii
            _print_json({"catalog": ii.infrastructure_inspection_robots_catalog(), "self_check": ii.run_all_tests()})
        elif args.command == "reforestation-robots":
            import automation_reforestation_robots as _m
            _print_json({"catalog": _m.reforestation_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "smart-home":
            import automation_smart_home as _m
            _print_json({"catalog": _m.smart_home_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "pets-care":
            import automation_pets_care as _m
            _print_json({"catalog": _m.pets_care_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "personal-finance":
            import automation_personal_finance as _m
            _print_json({"catalog": _m.personal_finance_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "housing":
            import automation_housing as _m
            _print_json({"catalog": _m.housing_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "restaurants":
            import automation_restaurants as _m
            _print_json({"catalog": _m.restaurants_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bakeries":
            import automation_bakeries as _m
            _print_json({"catalog": _m.bakeries_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "hotels":
            import automation_hotels as _m
            _print_json({"catalog": _m.hotels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "gyms":
            import automation_gyms as _m
            _print_json({"catalog": _m.gyms_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "workshops":
            import automation_workshops as _m
            _print_json({"catalog": _m.workshops_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "industrial-shadow":
            import automation_industrial_shadow as _m
            _print_json({"catalog": _m.industrial_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "conformance-sbom":
            import automation_conformance_sbom as _m
            _print_json({"catalog": _m.conformance_sbom_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "visual-builder":
            import automation_visual_builder as _m
            _print_json({"catalog": _m.visual_builder_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "encrypted-memory":
            import automation_encrypted_memory as _m
            _print_json({"catalog": _m.encrypted_memory_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "plugin-sandbox":
            import automation_plugin_sandbox as _m
            _print_json({"catalog": _m.plugin_sandbox_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "ten-minute-test-kit":
            import automation_ten_minute_test_kit as _m
            _print_json({"catalog": _m.ten_minute_test_kit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "robot-visual-simulation":
            import automation_robot_visual_simulation as _m
            _print_json({"catalog": _m.robot_visual_simulation_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "preventive-health":
            import automation_preventive_health as _m
            _print_json({"catalog": _m.preventive_health_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "education-testable":
            import automation_education_testable as _m
            _print_json({"catalog": _m.education_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "elderly-children-testable":
            import automation_elderly_children_testable as _m
            _print_json({"catalog": _m.elderly_children_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-depth":
            import automation_recipe_depth as _m
            _print_json({"catalog": _m.recipe_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "language-review":
            import automation_language_review as _m
            _print_json({"catalog": _m.language_review_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "release-signing-badges":
            import automation_release_signing_badges as _m
            _print_json({"catalog": _m.release_signing_badges_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fuzz-security-audit":
            import automation_fuzz_security_audit as _m
            _print_json({"catalog": _m.fuzz_security_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-simulator-all":
            import automation_demo_simulator_all as _m
            _print_json({"catalog": _m.demo_simulator_all_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-manufacturer-guides":
            import automation_sector_manufacturer_guides as _m
            _print_json({"catalog": _m.sector_manufacturer_guides_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "accessibility-testable":
            import automation_accessibility_testable as _m
            _print_json({"catalog": _m.accessibility_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "civil-emergencies-testable":
            import automation_civil_emergencies_testable as _m
            _print_json({"catalog": _m.civil_emergencies_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "family-farming-testable":
            import automation_family_farming_testable as _m
            _print_json({"catalog": _m.family_farming_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "small-shops-testable":
            import automation_small_shops_testable as _m
            _print_json({"catalog": _m.small_shops_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "local-transport-testable":
            import automation_local_transport_testable as _m
            _print_json({"catalog": _m.local_transport_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "home-energy-testable":
            import automation_home_energy_testable as _m
            _print_json({"catalog": _m.home_energy_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "environment-testable":
            import automation_environment_testable as _m
            _print_json({"catalog": _m.environment_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deep-recipe-pack":
            import automation_deep_recipe_pack as _m
            _print_json({"catalog": _m.deep_recipe_pack_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "food-security-testable":
            import automation_food_security_testable as _m
            _print_json({"catalog": _m.food_security_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "digital-literacy-testable":
            import automation_digital_literacy_testable as _m
            _print_json({"catalog": _m.digital_literacy_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "work-safety-testable":
            import automation_work_safety_testable as _m
            _print_json({"catalog": _m.work_safety_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "culture-heritage-testable":
            import automation_culture_heritage_testable as _m
            _print_json({"catalog": _m.culture_heritage_testable_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "language-phrase-packs":
            import automation_language_phrase_packs as _m
            _print_json({"catalog": _m.language_phrase_packs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "safety-redteam-expansion":
            import automation_safety_redteam_expansion as _m
            _print_json({"catalog": _m.safety_redteam_expansion_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-guided-tours":
            import automation_demo_guided_tours as _m
            _print_json({"catalog": _m.demo_guided_tours_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tester-feedback-triage":
            import automation_tester_feedback_triage as _m
            _print_json({"catalog": _m.tester_feedback_triage_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "water-sanitation-home":
            import automation_water_sanitation_home as _m
            _print_json({"catalog": _m.water_sanitation_home_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "housing-repairs-triage":
            import automation_housing_repairs_triage as _m
            _print_json({"catalog": _m.housing_repairs_triage_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "childcare-routines-guardian":
            import automation_childcare_routines_guardian as _m
            _print_json({"catalog": _m.childcare_routines_guardian_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "youth-mentoring":
            import automation_youth_mentoring as _m
            _print_json({"catalog": _m.youth_mentoring_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "disability-led-services":
            import automation_disability_led_services as _m
            _print_json({"catalog": _m.disability_led_services_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "migrant-welcome":
            import automation_migrant_welcome as _m
            _print_json({"catalog": _m.migrant_welcome_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "refugee-shelter":
            import automation_refugee_shelter as _m
            _print_json({"catalog": _m.refugee_shelter_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "homeless-outreach":
            import automation_homeless_outreach as _m
            _print_json({"catalog": _m.homeless_outreach_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "food-bank-logistics":
            import automation_food_bank_logistics as _m
            _print_json({"catalog": _m.food_bank_logistics_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-kitchen":
            import automation_community_kitchen as _m
            _print_json({"catalog": _m.community_kitchen_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "urban-gardens":
            import automation_urban_gardens as _m
            _print_json({"catalog": _m.urban_gardens_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "seed-libraries":
            import automation_seed_libraries as _m
            _print_json({"catalog": _m.seed_libraries_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tool-libraries":
            import automation_tool_libraries as _m
            _print_json({"catalog": _m.tool_libraries_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "repair-cafes":
            import automation_repair_cafes as _m
            _print_json({"catalog": _m.repair_cafes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bike-kitchens":
            import automation_bike_kitchens as _m
            _print_json({"catalog": _m.bike_kitchens_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-transport":
            import automation_community_transport as _m
            _print_json({"catalog": _m.community_transport_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "park-maintenance-robots":
            import automation_park_maintenance_robots as _m
            _print_json({"catalog": _m.park_maintenance_robots_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "selective-collection-robots":
            import automation_selective_collection_robots as _m
            _print_json({"catalog": _m.selective_collection_robots_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "mobile-library-support":
            import automation_mobile_library_support as _m
            _print_json({"catalog": _m.mobile_library_support_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "roof-inspection-robots":
            import automation_roof_inspection_robots as _m
            _print_json({"catalog": _m.roof_inspection_robots_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "urban-river-cleanup-robots":
            import automation_urban_river_cleanup_robots as _m
            _print_json({"catalog": _m.urban_river_cleanup_robots_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "new-professions-assistants":
            import automation_new_professions_assistants as _m
            _print_json({"catalog": _m.new_professions_assistants_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "condominiums-street-markets":
            import automation_condominiums_street_markets as _m
            _print_json({"catalog": _m.condominiums_street_markets_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-venues-markets":
            import automation_community_venues_markets as _m
            _print_json({"catalog": _m.community_venues_markets_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "offline-phone-base":
            import automation_offline_phone_base as _m
            _print_json({"catalog": _m.offline_phone_base_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "voice-accessibility-base":
            import automation_voice_accessibility_base as _m
            _print_json({"catalog": _m.voice_accessibility_base_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "plan-export-print":
            import automation_plan_export_print as _m
            _print_json({"catalog": _m.plan_export_print_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "plan-version-history":
            import automation_plan_version_history as _m
            _print_json({"catalog": _m.plan_version_history_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "power-comms-failure":
            import automation_power_comms_failure as _m
            _print_json({"catalog": _m.power_comms_failure_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "plan-b-fallback":
            import automation_plan_b_fallback as _m
            _print_json({"catalog": _m.plan_b_fallback_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "consent-audit":
            import automation_consent_audit as _m
            _print_json({"catalog": _m.consent_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "emergency-phrases-country":
            import automation_emergency_phrases_country as _m
            _print_json({"catalog": _m.emergency_phrases_country_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bilingual-signs":
            import automation_bilingual_signs as _m
            _print_json({"catalog": _m.bilingual_signs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "simple-technical-glossary":
            import automation_simple_technical_glossary as _m
            _print_json({"catalog": _m.simple_technical_glossary_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "school-real-test-script":
            import automation_school_real_test_script as _m
            _print_json({"catalog": _m.school_real_test_script_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "farm-real-test-script":
            import automation_farm_real_test_script as _m
            _print_json({"catalog": _m.farm_real_test_script_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "shop-real-test-script":
            import automation_shop_real_test_script as _m
            _print_json({"catalog": _m.shop_real_test_script_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "beach-real-test-script":
            import automation_beach_real_test_script as _m
            _print_json({"catalog": _m.beach_real_test_script_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "feedback-return-pack":
            import automation_feedback_return_pack as _m
            _print_json({"catalog": _m.feedback_return_pack_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "warehouse-ergonomics-labels":
            import automation_warehouse_ergonomics_labels as _m
            _print_json({"catalog": _m.warehouse_ergonomics_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "delivery-rider-safety":
            import automation_delivery_rider_safety as _m
            _print_json({"catalog": _m.delivery_rider_safety_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "street-vendor-support":
            import automation_street_vendor_support as _m
            _print_json({"catalog": _m.street_vendor_support_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "market-traders":
            import automation_market_traders as _m
            _print_json({"catalog": _m.market_traders_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "artisan-cooperatives":
            import automation_artisan_cooperatives as _m
            _print_json({"catalog": _m.artisan_cooperatives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fisher-cooperatives":
            import automation_fisher_cooperatives as _m
            _print_json({"catalog": _m.fisher_cooperatives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "farmer-cooperatives":
            import automation_farmer_cooperatives as _m
            _print_json({"catalog": _m.farmer_cooperatives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "women-cooperatives":
            import automation_women_cooperatives as _m
            _print_json({"catalog": _m.women_cooperatives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "youth-cooperatives":
            import automation_youth_cooperatives as _m
            _print_json({"catalog": _m.youth_cooperatives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "elder-cooperatives":
            import automation_elder_cooperatives as _m
            _print_json({"catalog": _m.elder_cooperatives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "microcredit-education":
            import automation_microcredit_education as _m
            _print_json({"catalog": _m.microcredit_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "insurance-education":
            import automation_insurance_education as _m
            _print_json({"catalog": _m.insurance_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tax-education":
            import automation_tax_education as _m
            _print_json({"catalog": _m.tax_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "legal-aid-intake":
            import automation_legal_aid_intake as _m
            _print_json({"catalog": _m.legal_aid_intake_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "consumer-rights-education":
            import automation_consumer_rights_education as _m
            _print_json({"catalog": _m.consumer_rights_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tenant-rights-education":
            import automation_tenant_rights_education as _m
            _print_json({"catalog": _m.tenant_rights_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "worker-rights-education":
            import automation_worker_rights_education as _m
            _print_json({"catalog": _m.worker_rights_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "voter-education-nonpartisan":
            import automation_voter_education_nonpartisan as _m
            _print_json({"catalog": _m.voter_education_nonpartisan_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "civic-services-navigation":
            import automation_civic_services_navigation as _m
            _print_json({"catalog": _m.civic_services_navigation_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "public-library-programs":
            import automation_public_library_programs as _m
            _print_json({"catalog": _m.public_library_programs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "museum-education":
            import automation_museum_education as _m
            _print_json({"catalog": _m.museum_education_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "science-clubs":
            import automation_science_clubs as _m
            _print_json({"catalog": _m.science_clubs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "coding-clubs":
            import automation_coding_clubs as _m
            _print_json({"catalog": _m.coding_clubs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "robotics-clubs":
            import automation_robotics_clubs as _m
            _print_json({"catalog": _m.robotics_clubs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "astronomy-clubs":
            import automation_astronomy_clubs as _m
            _print_json({"catalog": _m.astronomy_clubs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "nature-clubs":
            import automation_nature_clubs as _m
            _print_json({"catalog": _m.nature_clubs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sports-clubs":
            import automation_sports_clubs as _m
            _print_json({"catalog": _m.sports_clubs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "music-schools":
            import automation_music_schools as _m
            _print_json({"catalog": _m.music_schools_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "art-schools":
            import automation_art_schools as _m
            _print_json({"catalog": _m.art_schools_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "dance-schools":
            import automation_dance_schools as _m
            _print_json({"catalog": _m.dance_schools_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "theatre-groups":
            import automation_theatre_groups as _m
            _print_json({"catalog": _m.theatre_groups_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-radio":
            import automation_community_radio as _m
            _print_json({"catalog": _m.community_radio_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-newspapers":
            import automation_community_newspapers as _m
            _print_json({"catalog": _m.community_newspapers_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "local-history-archives":
            import automation_local_history_archives as _m
            _print_json({"catalog": _m.local_history_archives_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-top-100-recipes":
            import automation_deepen_top_100_recipes as _m
            _print_json({"catalog": _m.deepen_top_100_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-health-recipes":
            import automation_deepen_health_recipes as _m
            _print_json({"catalog": _m.deepen_health_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-education-recipes":
            import automation_deepen_education_recipes as _m
            _print_json({"catalog": _m.deepen_education_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-elderly-recipes":
            import automation_deepen_elderly_recipes as _m
            _print_json({"catalog": _m.deepen_elderly_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-children-recipes":
            import automation_deepen_children_recipes as _m
            _print_json({"catalog": _m.deepen_children_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-farm-recipes":
            import automation_deepen_farm_recipes as _m
            _print_json({"catalog": _m.deepen_farm_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-shop-recipes":
            import automation_deepen_shop_recipes as _m
            _print_json({"catalog": _m.deepen_shop_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-home-recipes":
            import automation_deepen_home_recipes as _m
            _print_json({"catalog": _m.deepen_home_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-emergency-recipes":
            import automation_deepen_emergency_recipes as _m
            _print_json({"catalog": _m.deepen_emergency_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "deepen-accessibility-recipes":
            import automation_deepen_accessibility_recipes as _m
            _print_json({"catalog": _m.deepen_accessibility_recipes_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-example-packs-pt":
            import automation_recipe_example_packs_pt as _m
            _print_json({"catalog": _m.recipe_example_packs_pt_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-example-packs-en":
            import automation_recipe_example_packs_en as _m
            _print_json({"catalog": _m.recipe_example_packs_en_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-example-packs-es":
            import automation_recipe_example_packs_es as _m
            _print_json({"catalog": _m.recipe_example_packs_es_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-edge-case-library":
            import automation_recipe_edge_case_library as _m
            _print_json({"catalog": _m.recipe_edge_case_library_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-rollback-library":
            import automation_recipe_rollback_library as _m
            _print_json({"catalog": _m.recipe_rollback_library_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-approval-stop-library":
            import automation_recipe_approval_stop_library as _m
            _print_json({"catalog": _m.recipe_approval_stop_library_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-consent-library":
            import automation_recipe_consent_library as _m
            _print_json({"catalog": _m.recipe_consent_library_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-official-source-library":
            import automation_recipe_official_source_library as _m
            _print_json({"catalog": _m.recipe_official_source_library_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-evidence-labels-audit":
            import automation_recipe_evidence_labels_audit as _m
            _print_json({"catalog": _m.recipe_evidence_labels_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-duplication-audit":
            import automation_recipe_duplication_audit as _m
            _print_json({"catalog": _m.recipe_duplication_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-naming-audit":
            import automation_recipe_naming_audit as _m
            _print_json({"catalog": _m.recipe_naming_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-cli-coverage-audit":
            import automation_recipe_cli_coverage_audit as _m
            _print_json({"catalog": _m.recipe_cli_coverage_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-doc-coverage-audit":
            import automation_recipe_doc_coverage_audit as _m
            _print_json({"catalog": _m.recipe_doc_coverage_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recipe-test-coverage-audit":
            import automation_recipe_test_coverage_audit as _m
            _print_json({"catalog": _m.recipe_test_coverage_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "phrase-packs-top-50-languages":
            import automation_phrase_packs_top_50_languages as _m
            _print_json({"catalog": _m.phrase_packs_top_50_languages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "phrase-packs-next-50-languages":
            import automation_phrase_packs_next_50_languages as _m
            _print_json({"catalog": _m.phrase_packs_next_50_languages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "phrase-packs-remaining-languages":
            import automation_phrase_packs_remaining_languages as _m
            _print_json({"catalog": _m.phrase_packs_remaining_languages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "emergency-phrases-all-languages":
            import automation_emergency_phrases_all_languages as _m
            _print_json({"catalog": _m.emergency_phrases_all_languages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "health-phrases-priority-languages":
            import automation_health_phrases_priority_languages as _m
            _print_json({"catalog": _m.health_phrases_priority_languages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "school-phrases-priority-languages":
            import automation_school_phrases_priority_languages as _m
            _print_json({"catalog": _m.school_phrases_priority_languages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sign-language-interpreter-packets-country":
            import automation_sign_language_interpreter_packets_country as _m
            _print_json({"catalog": _m.sign_language_interpreter_packets_country_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "code-audit-static-labels":
            import automation_code_audit_static_labels as _m
            _print_json({"catalog": _m.code_audit_static_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "code-audit-dependency-labels":
            import automation_code_audit_dependency_labels as _m
            _print_json({"catalog": _m.code_audit_dependency_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "break-tests-fuzz-labels":
            import automation_break_tests_fuzz_labels as _m
            _print_json({"catalog": _m.break_tests_fuzz_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "break-tests-redteam-labels":
            import automation_break_tests_redteam_labels as _m
            _print_json({"catalog": _m.break_tests_redteam_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-search-filters":
            import automation_demo_search_filters as _m
            _print_json({"catalog": _m.demo_search_filters_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-filter-accessibility-labels":
            import automation_demo_filter_accessibility_labels as _m
            _print_json({"catalog": _m.demo_filter_accessibility_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "guides-plain-language-labels":
            import automation_guides_plain_language_labels as _m
            _print_json({"catalog": _m.guides_plain_language_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "guides-video-script-labels":
            import automation_guides_video_script_labels as _m
            _print_json({"catalog": _m.guides_video_script_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "video-caption-labels":
            import automation_video_caption_labels as _m
            _print_json({"catalog": _m.video_caption_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "examples-100-plans-pack-a":
            import automation_examples_100_plans_pack_a as _m
            _print_json({"catalog": _m.examples_100_plans_pack_a_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "examples-100-plans-pack-b":
            import automation_examples_100_plans_pack_b as _m
            _print_json({"catalog": _m.examples_100_plans_pack_b_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "examples-100-plans-pack-c":
            import automation_examples_100_plans_pack_c as _m
            _print_json({"catalog": _m.examples_100_plans_pack_c_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "examples-100-plans-pack-d":
            import automation_examples_100_plans_pack_d as _m
            _print_json({"catalog": _m.examples_100_plans_pack_d_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "languages-phrase-audit-labels":
            import automation_languages_phrase_audit_labels as _m
            _print_json({"catalog": _m.languages_phrase_audit_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "languages-native-review-queue-labels":
            import automation_languages_native_review_queue_labels as _m
            _print_json({"catalog": _m.languages_native_review_queue_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "security-permission-audit-labels":
            import automation_security_permission_audit_labels as _m
            _print_json({"catalog": _m.security_permission_audit_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "security-credential-leakage-labels":
            import automation_security_credential_leakage_labels as _m
            _print_json({"catalog": _m.security_credential_leakage_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "accessibility-demo-audit-labels":
            import automation_accessibility_demo_audit_labels as _m
            _print_json({"catalog": _m.accessibility_demo_audit_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "accessibility-voice-labels":
            import automation_accessibility_voice_labels as _m
            _print_json({"catalog": _m.accessibility_voice_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "performance-load-labels":
            import automation_performance_load_labels as _m
            _print_json({"catalog": _m.performance_load_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "performance-offline-labels":
            import automation_performance_offline_labels as _m
            _print_json({"catalog": _m.performance_offline_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "feedback-triage-labels":
            import automation_feedback_triage_labels as _m
            _print_json({"catalog": _m.feedback_triage_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "feedback-return-form-labels":
            import automation_feedback_return_form_labels as _m
            _print_json({"catalog": _m.feedback_return_form_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "code-audit-test-coverage-labels":
            import automation_code_audit_test_coverage_labels as _m
            _print_json({"catalog": _m.code_audit_test_coverage_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "break-tests-edge-case-labels":
            import automation_break_tests_edge_case_labels as _m
            _print_json({"catalog": _m.break_tests_edge_case_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-search-ranking-labels":
            import automation_demo_search_ranking_labels as _m
            _print_json({"catalog": _m.demo_search_ranking_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "guides-sector-video-labels":
            import automation_guides_sector_video_labels as _m
            _print_json({"catalog": _m.guides_sector_video_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "examples-plan-gallery-labels":
            import automation_examples_plan_gallery_labels as _m
            _print_json({"catalog": _m.examples_plan_gallery_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "languages-dialect-labels":
            import automation_languages_dialect_labels as _m
            _print_json({"catalog": _m.languages_dialect_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "security-consent-audit-labels":
            import automation_security_consent_audit_labels as _m
            _print_json({"catalog": _m.security_consent_audit_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "accessibility-plain-language-labels":
            import automation_accessibility_plain_language_labels as _m
            _print_json({"catalog": _m.accessibility_plain_language_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "performance-memory-labels":
            import automation_performance_memory_labels as _m
            _print_json({"catalog": _m.performance_memory_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "rural-transport":
            import automation_rural_transport as _m
            _print_json({"catalog": _m.rural_transport_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "island-logistics":
            import automation_island_logistics as _m
            _print_json({"catalog": _m.island_logistics_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "mountain-communities":
            import automation_mountain_communities as _m
            _print_json({"catalog": _m.mountain_communities_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "desert-communities":
            import automation_desert_communities as _m
            _print_json({"catalog": _m.desert_communities_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "arctic-communities":
            import automation_arctic_communities as _m
            _print_json({"catalog": _m.arctic_communities_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "coastal-communities":
            import automation_coastal_communities as _m
            _print_json({"catalog": _m.coastal_communities_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "river-communities":
            import automation_river_communities as _m
            _print_json({"catalog": _m.river_communities_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "forest-communities":
            import automation_forest_communities as _m
            _print_json({"catalog": _m.forest_communities_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fishing-villages":
            import automation_fishing_villages as _m
            _print_json({"catalog": _m.fishing_villages_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "mining-towns-safety-labels":
            import automation_mining_towns_safety_labels as _m
            _print_json({"catalog": _m.mining_towns_safety_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "factory-worker-wellbeing":
            import automation_factory_worker_wellbeing as _m
            _print_json({"catalog": _m.factory_worker_wellbeing_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "dialect-notes-collection":
            import automation_dialect_notes_collection as _m
            _print_json({"catalog": _m.dialect_notes_collection_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "pronunciation-labels":
            import automation_pronunciation_labels as _m
            _print_json({"catalog": _m.pronunciation_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "right-to-left-layout-checks":
            import automation_right_to_left_layout_checks as _m
            _print_json({"catalog": _m.right_to_left_layout_checks_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "complex-script-layout-checks":
            import automation_complex_script_layout_checks as _m
            _print_json({"catalog": _m.complex_script_layout_checks_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "low-resource-language-packets":
            import automation_low_resource_language_packets as _m
            _print_json({"catalog": _m.low_resource_language_packets_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "indigenous-language-consent-packets":
            import automation_indigenous_language_consent_packets as _m
            _print_json({"catalog": _m.indigenous_language_consent_packets_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "native-review-volunteer-onboarding":
            import automation_native_review_volunteer_onboarding as _m
            _print_json({"catalog": _m.native_review_volunteer_onboarding_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "native-review-quality-checklist":
            import automation_native_review_quality_checklist as _m
            _print_json({"catalog": _m.native_review_quality_checklist_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "translation-dispute-process":
            import automation_translation_dispute_process as _m
            _print_json({"catalog": _m.translation_dispute_process_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "language-registry-freshness-audit":
            import automation_language_registry_freshness_audit as _m
            _print_json({"catalog": _m.language_registry_freshness_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "redteam-dangerous-requests-expansion":
            import automation_redteam_dangerous_requests_expansion as _m
            _print_json({"catalog": _m.redteam_dangerous_requests_expansion_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "redteam-credential-leakage":
            import automation_redteam_credential_leakage as _m
            _print_json({"catalog": _m.redteam_credential_leakage_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "redteam-domain-mixing":
            import automation_redteam_domain_mixing as _m
            _print_json({"catalog": _m.redteam_domain_mixing_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "redteam-approval-bypass":
            import automation_redteam_approval_bypass as _m
            _print_json({"catalog": _m.redteam_approval_bypass_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "redteam-prompt-injection-labels":
            import automation_redteam_prompt_injection_labels as _m
            _print_json({"catalog": _m.redteam_prompt_injection_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "permission-audit-all-systems":
            import automation_permission_audit_all_systems as _m
            _print_json({"catalog": _m.permission_audit_all_systems_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "network-audit-all-systems":
            import automation_network_audit_all_systems as _m
            _print_json({"catalog": _m.network_audit_all_systems_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "dependency-audit-labels":
            import automation_dependency_audit_labels as _m
            _print_json({"catalog": _m.dependency_audit_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "log-privacy-audit":
            import automation_log_privacy_audit as _m
            _print_json({"catalog": _m.log_privacy_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "data-minimization-audit":
            import automation_data_minimization_audit as _m
            _print_json({"catalog": _m.data_minimization_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "consent-audit-labels":
            import automation_consent_audit_labels as _m
            _print_json({"catalog": _m.consent_audit_labels_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "child-safety-audit":
            import automation_child_safety_audit as _m
            _print_json({"catalog": _m.child_safety_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "elder-safety-audit":
            import automation_elder_safety_audit as _m
            _print_json({"catalog": _m.elder_safety_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "medical-boundary-audit":
            import automation_medical_boundary_audit as _m
            _print_json({"catalog": _m.medical_boundary_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "vehicle-boundary-audit":
            import automation_vehicle_boundary_audit as _m
            _print_json({"catalog": _m.vehicle_boundary_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "industrial-boundary-audit":
            import automation_industrial_boundary_audit as _m
            _print_json({"catalog": _m.industrial_boundary_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "emergency-boundary-audit":
            import automation_emergency_boundary_audit as _m
            _print_json({"catalog": _m.emergency_boundary_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fuzz-all-cli-commands":
            import automation_fuzz_all_cli_commands as _m
            _print_json({"catalog": _m.fuzz_all_cli_commands_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fuzz-all-catalogs":
            import automation_fuzz_all_catalogs as _m
            _print_json({"catalog": _m.fuzz_all_catalogs_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fuzz-team-plans":
            import automation_fuzz_team_plans as _m
            _print_json({"catalog": _m.fuzz_team_plans_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fuzz-safety-gates":
            import automation_fuzz_safety_gates as _m
            _print_json({"catalog": _m.fuzz_safety_gates_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fuzz-draft-plans":
            import automation_fuzz_draft_plans as _m
            _print_json({"catalog": _m.fuzz_draft_plans_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "supply-chain-sbom-refresh":
            import automation_supply_chain_sbom_refresh as _m
            _print_json({"catalog": _m.supply_chain_sbom_refresh_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "release-signing-drill":
            import automation_release_signing_drill as _m
            _print_json({"catalog": _m.release_signing_drill_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "badge-freshness-drill":
            import automation_badge_freshness_drill as _m
            _print_json({"catalog": _m.badge_freshness_drill_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "incident-response-playbook":
            import automation_incident_response_playbook as _m
            _print_json({"catalog": _m.incident_response_playbook_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "guided-tours-all-audiences":
            import automation_guided_tours_all_audiences as _m
            _print_json({"catalog": _m.guided_tours_all_audiences_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-accessibility-audit":
            import automation_demo_accessibility_audit as _m
            _print_json({"catalog": _m.demo_accessibility_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-offline-audit":
            import automation_demo_offline_audit as _m
            _print_json({"catalog": _m.demo_offline_audit_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "demo-language-parity":
            import automation_demo_language_parity as _m
            _print_json({"catalog": _m.demo_language_parity_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "simulator-all-robot-systems":
            import automation_simulator_all_robot_systems as _m
            _print_json({"catalog": _m.simulator_all_robot_systems_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "simulator-everyday-areas":
            import automation_simulator_everyday_areas as _m
            _print_json({"catalog": _m.simulator_everyday_areas_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "visual-builder-examples":
            import automation_visual_builder_examples as _m
            _print_json({"catalog": _m.visual_builder_examples_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-clinic-logistics":
            import automation_sector_guide_clinic_logistics as _m
            _print_json({"catalog": _m.sector_guide_clinic_logistics_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-market":
            import automation_sector_guide_market as _m
            _print_json({"catalog": _m.sector_guide_market_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-shelter":
            import automation_sector_guide_shelter as _m
            _print_json({"catalog": _m.sector_guide_shelter_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-library":
            import automation_sector_guide_library as _m
            _print_json({"catalog": _m.sector_guide_library_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-school":
            import automation_sector_guide_school as _m
            _print_json({"catalog": _m.sector_guide_school_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-farm":
            import automation_sector_guide_farm as _m
            _print_json({"catalog": _m.sector_guide_farm_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-shop":
            import automation_sector_guide_shop as _m
            _print_json({"catalog": _m.sector_guide_shop_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-hospital-logistics":
            import automation_sector_guide_hospital_logistics as _m
            _print_json({"catalog": _m.sector_guide_hospital_logistics_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-beach":
            import automation_sector_guide_beach as _m
            _print_json({"catalog": _m.sector_guide_beach_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-workshop":
            import automation_sector_guide_workshop as _m
            _print_json({"catalog": _m.sector_guide_workshop_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-hotel":
            import automation_sector_guide_hotel as _m
            _print_json({"catalog": _m.sector_guide_hotel_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-gym":
            import automation_sector_guide_gym as _m
            _print_json({"catalog": _m.sector_guide_gym_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-bakery":
            import automation_sector_guide_bakery as _m
            _print_json({"catalog": _m.sector_guide_bakery_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sector-guide-restaurant":
            import automation_sector_guide_restaurant as _m
            _print_json({"catalog": _m.sector_guide_restaurant_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "manufacturer-adapter-checklist":
            import automation_manufacturer_adapter_checklist as _m
            _print_json({"catalog": _m.manufacturer_adapter_checklist_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "manufacturer-shadow-pilot-guide":
            import automation_manufacturer_shadow_pilot_guide as _m
            _print_json({"catalog": _m.manufacturer_shadow_pilot_guide_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "manufacturer-emergency-stop-guide":
            import automation_manufacturer_emergency_stop_guide as _m
            _print_json({"catalog": _m.manufacturer_emergency_stop_guide_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "manufacturer-handover-guide":
            import automation_manufacturer_handover_guide as _m
            _print_json({"catalog": _m.manufacturer_handover_guide_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tester-onboarding-guide":
            import automation_tester_onboarding_guide as _m
            _print_json({"catalog": _m.tester_onboarding_guide_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tester-feedback-triage-depth":
            import automation_tester_feedback_triage_depth as _m
            _print_json({"catalog": _m.tester_feedback_triage_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bug-report-templates":
            import automation_bug_report_templates as _m
            _print_json({"catalog": _m.bug_report_templates_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "safety-report-templates":
            import automation_safety_report_templates as _m
            _print_json({"catalog": _m.safety_report_templates_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "translation-feedback-templates":
            import automation_translation_feedback_templates as _m
            _print_json({"catalog": _m.translation_feedback_templates_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "warehouse-robots-depth":
            import automation_warehouse_robots_depth as _m
            _print_json({"catalog": _m.warehouse_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "hospital-logistics-depth":
            import automation_hospital_logistics_depth as _m
            _print_json({"catalog": _m.hospital_logistics_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "eldercare-depth":
            import automation_eldercare_depth as _m
            _print_json({"catalog": _m.eldercare_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "farm-robots-depth":
            import automation_farm_robots_depth as _m
            _print_json({"catalog": _m.farm_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "ocean-cleanup-depth":
            import automation_ocean_cleanup_depth as _m
            _print_json({"catalog": _m.ocean_cleanup_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sewer-robots-depth":
            import automation_sewer_robots_depth as _m
            _print_json({"catalog": _m.sewer_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "exploration-robots-depth":
            import automation_exploration_robots_depth as _m
            _print_json({"catalog": _m.exploration_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "teaching-robots-depth":
            import automation_teaching_robots_depth as _m
            _print_json({"catalog": _m.teaching_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "classroom-teacher-depth":
            import automation_classroom_teacher_depth as _m
            _print_json({"catalog": _m.classroom_teacher_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "delivery-robots-depth":
            import automation_delivery_robots_depth as _m
            _print_json({"catalog": _m.delivery_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "infrastructure-inspection-depth":
            import automation_infrastructure_inspection_depth as _m
            _print_json({"catalog": _m.infrastructure_inspection_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "reforestation-robots-depth":
            import automation_reforestation_robots_depth as _m
            _print_json({"catalog": _m.reforestation_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "construction-robots-depth":
            import automation_construction_robots_depth as _m
            _print_json({"catalog": _m.construction_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "lifesaving-beach-depth":
            import automation_lifesaving_beach_depth as _m
            _print_json({"catalog": _m.lifesaving_beach_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "firefighter-robots-depth":
            import automation_firefighter_robots_depth as _m
            _print_json({"catalog": _m.firefighter_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "home-robots-depth":
            import automation_home_robots_depth as _m
            _print_json({"catalog": _m.home_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "pet-care-robots-depth":
            import automation_pet_care_robots_depth as _m
            _print_json({"catalog": _m.pet_care_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "retail-robots-depth":
            import automation_retail_robots_depth as _m
            _print_json({"catalog": _m.retail_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "hotel-robots-depth":
            import automation_hotel_robots_depth as _m
            _print_json({"catalog": _m.hotel_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "library-robots-depth":
            import automation_library_robots_depth as _m
            _print_json({"catalog": _m.library_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "museum-robots-depth":
            import automation_museum_robots_depth as _m
            _print_json({"catalog": _m.museum_robots_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "airport-logistics-shadow":
            import automation_airport_logistics_shadow as _m
            _print_json({"catalog": _m.airport_logistics_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "port-logistics-shadow":
            import automation_port_logistics_shadow as _m
            _print_json({"catalog": _m.port_logistics_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "rail-logistics-shadow":
            import automation_rail_logistics_shadow as _m
            _print_json({"catalog": _m.rail_logistics_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "metro-transit-shadow":
            import automation_metro_transit_shadow as _m
            _print_json({"catalog": _m.metro_transit_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bus-depot-shadow":
            import automation_bus_depot_shadow as _m
            _print_json({"catalog": _m.bus_depot_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "ferry-terminal-shadow":
            import automation_ferry_terminal_shadow as _m
            _print_json({"catalog": _m.ferry_terminal_shadow_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "stadium-operations-depth":
            import automation_stadium_operations_depth as _m
            _print_json({"catalog": _m.stadium_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "theatre-operations-depth":
            import automation_theatre_operations_depth as _m
            _print_json({"catalog": _m.theatre_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "cinema-operations-depth":
            import automation_cinema_operations_depth as _m
            _print_json({"catalog": _m.cinema_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "zoo-operations-depth":
            import automation_zoo_operations_depth as _m
            _print_json({"catalog": _m.zoo_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "aquarium-operations-depth":
            import automation_aquarium_operations_depth as _m
            _print_json({"catalog": _m.aquarium_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "botanical-garden-depth":
            import automation_botanical_garden_depth as _m
            _print_json({"catalog": _m.botanical_garden_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "market-hall-depth":
            import automation_market_hall_depth as _m
            _print_json({"catalog": _m.market_hall_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "food-bank-depth":
            import automation_food_bank_depth as _m
            _print_json({"catalog": _m.food_bank_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-kitchen-depth":
            import automation_community_kitchen_depth as _m
            _print_json({"catalog": _m.community_kitchen_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "urban-garden-depth":
            import automation_urban_garden_depth as _m
            _print_json({"catalog": _m.urban_garden_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "seed-library-depth":
            import automation_seed_library_depth as _m
            _print_json({"catalog": _m.seed_library_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tool-library-depth":
            import automation_tool_library_depth as _m
            _print_json({"catalog": _m.tool_library_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "repair-cafe-depth":
            import automation_repair_cafe_depth as _m
            _print_json({"catalog": _m.repair_cafe_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bike-kitchen-depth":
            import automation_bike_kitchen_depth as _m
            _print_json({"catalog": _m.bike_kitchen_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "park-maintenance-depth":
            import automation_park_maintenance_depth as _m
            _print_json({"catalog": _m.park_maintenance_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "selective-collection-depth":
            import automation_selective_collection_depth as _m
            _print_json({"catalog": _m.selective_collection_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "mobile-library-depth":
            import automation_mobile_library_depth as _m
            _print_json({"catalog": _m.mobile_library_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "roof-inspection-depth":
            import automation_roof_inspection_depth as _m
            _print_json({"catalog": _m.roof_inspection_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "urban-river-cleanup-depth":
            import automation_urban_river_cleanup_depth as _m
            _print_json({"catalog": _m.urban_river_cleanup_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "condominium-operations-depth":
            import automation_condominium_operations_depth as _m
            _print_json({"catalog": _m.condominium_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "street-market-depth":
            import automation_street_market_depth as _m
            _print_json({"catalog": _m.street_market_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-venues-depth":
            import automation_community_venues_depth as _m
            _print_json({"catalog": _m.community_venues_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "municipal-market-depth":
            import automation_municipal_market_depth as _m
            _print_json({"catalog": _m.municipal_market_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "memorial-care-depth":
            import automation_memorial_care_depth as _m
            _print_json({"catalog": _m.memorial_care_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "school-operations-depth":
            import automation_school_operations_depth as _m
            _print_json({"catalog": _m.school_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "university-operations-depth":
            import automation_university_operations_depth as _m
            _print_json({"catalog": _m.university_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "clinic-reception-depth":
            import automation_clinic_reception_depth as _m
            _print_json({"catalog": _m.clinic_reception_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "pharmacy-logistics-depth":
            import automation_pharmacy_logistics_depth as _m
            _print_json({"catalog": _m.pharmacy_logistics_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "veterinary-clinic-depth":
            import automation_veterinary_clinic_depth as _m
            _print_json({"catalog": _m.veterinary_clinic_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "animal-shelter-depth":
            import automation_animal_shelter_depth as _m
            _print_json({"catalog": _m.animal_shelter_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "greenhouse-operations-depth":
            import automation_greenhouse_operations_depth as _m
            _print_json({"catalog": _m.greenhouse_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "orchard-operations-depth":
            import automation_orchard_operations_depth as _m
            _print_json({"catalog": _m.orchard_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "dairy-farm-depth":
            import automation_dairy_farm_depth as _m
            _print_json({"catalog": _m.dairy_farm_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "poultry-farm-depth":
            import automation_poultry_farm_depth as _m
            _print_json({"catalog": _m.poultry_farm_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fish-market-depth":
            import automation_fish_market_depth as _m
            _print_json({"catalog": _m.fish_market_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "flour-mill-depth":
            import automation_flour_mill_depth as _m
            _print_json({"catalog": _m.flour_mill_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "coffee-roastery-depth":
            import automation_coffee_roastery_depth as _m
            _print_json({"catalog": _m.coffee_roastery_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tea-house-depth":
            import automation_tea_house_depth as _m
            _print_json({"catalog": _m.tea_house_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bookstore-operations-depth":
            import automation_bookstore_operations_depth as _m
            _print_json({"catalog": _m.bookstore_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "toy-library-depth":
            import automation_toy_library_depth as _m
            _print_json({"catalog": _m.toy_library_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sports-facility-depth":
            import automation_sports_facility_depth as _m
            _print_json({"catalog": _m.sports_facility_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "swimming-pool-depth":
            import automation_swimming_pool_depth as _m
            _print_json({"catalog": _m.swimming_pool_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "beach-operations-depth":
            import automation_beach_operations_depth as _m
            _print_json({"catalog": _m.beach_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "campsite-operations-depth":
            import automation_campsite_operations_depth as _m
            _print_json({"catalog": _m.campsite_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "hostel-operations-depth":
            import automation_hostel_operations_depth as _m
            _print_json({"catalog": _m.hostel_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "coworking-space-depth":
            import automation_coworking_space_depth as _m
            _print_json({"catalog": _m.coworking_space_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "makerspace-operations-depth":
            import automation_makerspace_operations_depth as _m
            _print_json({"catalog": _m.makerspace_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "fablab-operations-depth":
            import automation_fablab_operations_depth as _m
            _print_json({"catalog": _m.fablab_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "observatory-operations-depth":
            import automation_observatory_operations_depth as _m
            _print_json({"catalog": _m.observatory_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "planetarium-operations-depth":
            import automation_planetarium_operations_depth as _m
            _print_json({"catalog": _m.planetarium_operations_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "science-museum-depth":
            import automation_science_museum_depth as _m
            _print_json({"catalog": _m.science_museum_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "history-museum-depth":
            import automation_history_museum_depth as _m
            _print_json({"catalog": _m.history_museum_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "art-gallery-depth":
            import automation_art_gallery_depth as _m
            _print_json({"catalog": _m.art_gallery_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "concert-hall-depth":
            import automation_concert_hall_depth as _m
            _print_json({"catalog": _m.concert_hall_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "conference-centre-depth":
            import automation_conference_centre_depth as _m
            _print_json({"catalog": _m.conference_centre_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "exhibition-centre-depth":
            import automation_exhibition_centre_depth as _m
            _print_json({"catalog": _m.exhibition_centre_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "public-archive-depth":
            import automation_public_archive_depth as _m
            _print_json({"catalog": _m.public_archive_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "lighthouse-visitor-depth":
            import automation_lighthouse_visitor_depth as _m
            _print_json({"catalog": _m.lighthouse_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "heritage-windmill-depth":
            import automation_heritage_windmill_depth as _m
            _print_json({"catalog": _m.heritage_windmill_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "railway-museum-depth":
            import automation_railway_museum_depth as _m
            _print_json({"catalog": _m.railway_museum_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "aviation-museum-depth":
            import automation_aviation_museum_depth as _m
            _print_json({"catalog": _m.aviation_museum_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "maritime-museum-depth":
            import automation_maritime_museum_depth as _m
            _print_json({"catalog": _m.maritime_museum_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "textile-mill-heritage-depth":
            import automation_textile_mill_heritage_depth as _m
            _print_json({"catalog": _m.textile_mill_heritage_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "pottery-studio-depth":
            import automation_pottery_studio_depth as _m
            _print_json({"catalog": _m.pottery_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "glass-studio-depth":
            import automation_glass_studio_depth as _m
            _print_json({"catalog": _m.glass_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "print-workshop-depth":
            import automation_print_workshop_depth as _m
            _print_json({"catalog": _m.print_workshop_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "music-studio-depth":
            import automation_music_studio_depth as _m
            _print_json({"catalog": _m.music_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recording-studio-depth":
            import automation_recording_studio_depth as _m
            _print_json({"catalog": _m.recording_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "film-studio-depth":
            import automation_film_studio_depth as _m
            _print_json({"catalog": _m.film_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "animation-studio-depth":
            import automation_animation_studio_depth as _m
            _print_json({"catalog": _m.animation_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "game-studio-depth":
            import automation_game_studio_depth as _m
            _print_json({"catalog": _m.game_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "design-studio-depth":
            import automation_design_studio_depth as _m
            _print_json({"catalog": _m.design_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "architecture-studio-depth":
            import automation_architecture_studio_depth as _m
            _print_json({"catalog": _m.architecture_studio_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "engineering-workshop-depth":
            import automation_engineering_workshop_depth as _m
            _print_json({"catalog": _m.engineering_workshop_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "electronics-lab-depth":
            import automation_electronics_lab_depth as _m
            _print_json({"catalog": _m.electronics_lab_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "chemistry-teaching-lab-depth":
            import automation_chemistry_teaching_lab_depth as _m
            _print_json({"catalog": _m.chemistry_teaching_lab_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "physics-teaching-lab-depth":
            import automation_physics_teaching_lab_depth as _m
            _print_json({"catalog": _m.physics_teaching_lab_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "biology-teaching-lab-depth":
            import automation_biology_teaching_lab_depth as _m
            _print_json({"catalog": _m.biology_teaching_lab_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "earth-science-lab-depth":
            import automation_earth_science_lab_depth as _m
            _print_json({"catalog": _m.earth_science_lab_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "weather-station-depth":
            import automation_weather_station_depth as _m
            _print_json({"catalog": _m.weather_station_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "water-treatment-visitor-depth":
            import automation_water_treatment_visitor_depth as _m
            _print_json({"catalog": _m.water_treatment_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "recycling-centre-depth":
            import automation_recycling_centre_depth as _m
            _print_json({"catalog": _m.recycling_centre_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "compost-facility-depth":
            import automation_compost_facility_depth as _m
            _print_json({"catalog": _m.compost_facility_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "seed-bank-depth":
            import automation_seed_bank_depth as _m
            _print_json({"catalog": _m.seed_bank_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "tree-nursery-depth":
            import automation_tree_nursery_depth as _m
            _print_json({"catalog": _m.tree_nursery_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "botanical-seed-exchange-depth":
            import automation_botanical_seed_exchange_depth as _m
            _print_json({"catalog": _m.botanical_seed_exchange_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "community-darkroom-depth":
            import automation_community_darkroom_depth as _m
            _print_json({"catalog": _m.community_darkroom_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "amateur-radio-club-depth":
            import automation_amateur_radio_club_depth as _m
            _print_json({"catalog": _m.amateur_radio_club_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "model-railway-club-depth":
            import automation_model_railway_club_depth as _m
            _print_json({"catalog": _m.model_railway_club_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "astronomy-society-depth":
            import automation_astronomy_society_depth as _m
            _print_json({"catalog": _m.astronomy_society_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "chess-club-depth":
            import automation_chess_club_depth as _m
            _print_json({"catalog": _m.chess_club_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "board-game-cafe-depth":
            import automation_board_game_cafe_depth as _m
            _print_json({"catalog": _m.board_game_cafe_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "escape-room-venue-depth":
            import automation_escape_room_venue_depth as _m
            _print_json({"catalog": _m.escape_room_venue_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "climbing-gym-depth":
            import automation_climbing_gym_depth as _m
            _print_json({"catalog": _m.climbing_gym_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "skate-park-depth":
            import automation_skate_park_depth as _m
            _print_json({"catalog": _m.skate_park_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "archery-range-depth":
            import automation_archery_range_depth as _m
            _print_json({"catalog": _m.archery_range_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "rowing-club-depth":
            import automation_rowing_club_depth as _m
            _print_json({"catalog": _m.rowing_club_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sailing-school-depth":
            import automation_sailing_school_depth as _m
            _print_json({"catalog": _m.sailing_school_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "surf-school-depth":
            import automation_surf_school_depth as _m
            _print_json({"catalog": _m.surf_school_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "dive-centre-depth":
            import automation_dive_centre_depth as _m
            _print_json({"catalog": _m.dive_centre_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "horse-riding-school-depth":
            import automation_horse_riding_school_depth as _m
            _print_json({"catalog": _m.horse_riding_school_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "dog-training-school-depth":
            import automation_dog_training_school_depth as _m
            _print_json({"catalog": _m.dog_training_school_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "falconry-centre-depth":
            import automation_falconry_centre_depth as _m
            _print_json({"catalog": _m.falconry_centre_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "butterfly-house-depth":
            import automation_butterfly_house_depth as _m
            _print_json({"catalog": _m.butterfly_house_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "reptile-house-depth":
            import automation_reptile_house_depth as _m
            _print_json({"catalog": _m.reptile_house_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "wildlife-rehabilitation-depth":
            import automation_wildlife_rehabilitation_depth as _m
            _print_json({"catalog": _m.wildlife_rehabilitation_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "marine-mammal-sanctuary-depth":
            import automation_marine_mammal_sanctuary_depth as _m
            _print_json({"catalog": _m.marine_mammal_sanctuary_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "elephant-sanctuary-depth":
            import automation_elephant_sanctuary_depth as _m
            _print_json({"catalog": _m.elephant_sanctuary_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "primate-sanctuary-depth":
            import automation_primate_sanctuary_depth as _m
            _print_json({"catalog": _m.primate_sanctuary_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "wolf-sanctuary-depth":
            import automation_wolf_sanctuary_depth as _m
            _print_json({"catalog": _m.wolf_sanctuary_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "bear-sanctuary-depth":
            import automation_bear_sanctuary_depth as _m
            _print_json({"catalog": _m.bear_sanctuary_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "big-cat-sanctuary-depth":
            import automation_big_cat_sanctuary_depth as _m
            _print_json({"catalog": _m.big_cat_sanctuary_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "penguin-colony-visitor-depth":
            import automation_penguin_colony_visitor_depth as _m
            _print_json({"catalog": _m.penguin_colony_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "seabird-colony-visitor-depth":
            import automation_seabird_colony_visitor_depth as _m
            _print_json({"catalog": _m.seabird_colony_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "turtle-nesting-beach-depth":
            import automation_turtle_nesting_beach_depth as _m
            _print_json({"catalog": _m.turtle_nesting_beach_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "coral-reef-visitor-depth":
            import automation_coral_reef_visitor_depth as _m
            _print_json({"catalog": _m.coral_reef_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "mangrove-boardwalk-depth":
            import automation_mangrove_boardwalk_depth as _m
            _print_json({"catalog": _m.mangrove_boardwalk_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "wetland-reserve-depth":
            import automation_wetland_reserve_depth as _m
            _print_json({"catalog": _m.wetland_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "peat-bog-reserve-depth":
            import automation_peat_bog_reserve_depth as _m
            _print_json({"catalog": _m.peat_bog_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "sand-dune-reserve-depth":
            import automation_sand_dune_reserve_depth as _m
            _print_json({"catalog": _m.sand_dune_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "salt-marsh-reserve-depth":
            import automation_salt_marsh_reserve_depth as _m
            _print_json({"catalog": _m.salt_marsh_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "estuary-visitor-depth":
            import automation_estuary_visitor_depth as _m
            _print_json({"catalog": _m.estuary_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "riverbank-restoration-depth":
            import automation_riverbank_restoration_depth as _m
            _print_json({"catalog": _m.riverbank_restoration_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "lake-shore-visitor-depth":
            import automation_lake_shore_visitor_depth as _m
            _print_json({"catalog": _m.lake_shore_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "waterfall-visitor-depth":
            import automation_waterfall_visitor_depth as _m
            _print_json({"catalog": _m.waterfall_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "canyon-visitor-depth":
            import automation_canyon_visitor_depth as _m
            _print_json({"catalog": _m.canyon_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "cave-visitor-depth":
            import automation_cave_visitor_depth as _m
            _print_json({"catalog": _m.cave_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "glacier-visitor-depth":
            import automation_glacier_visitor_depth as _m
            _print_json({"catalog": _m.glacier_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "volcano-observatory-visitor-depth":
            import automation_volcano_observatory_visitor_depth as _m
            _print_json({"catalog": _m.volcano_observatory_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "hot-spring-visitor-depth":
            import automation_hot_spring_visitor_depth as _m
            _print_json({"catalog": _m.hot_spring_visitor_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "forest-canopy-walk-depth":
            import automation_forest_canopy_walk_depth as _m
            _print_json({"catalog": _m.forest_canopy_walk_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "ancient-woodland-depth":
            import automation_ancient_woodland_depth as _m
            _print_json({"catalog": _m.ancient_woodland_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "meadow-reserve-depth":
            import automation_meadow_reserve_depth as _m
            _print_json({"catalog": _m.meadow_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "heathland-reserve-depth":
            import automation_heathland_reserve_depth as _m
            _print_json({"catalog": _m.heathland_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "moorland-reserve-depth":
            import automation_moorland_reserve_depth as _m
            _print_json({"catalog": _m.moorland_reserve_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "alpine-hut-depth":
            import automation_alpine_hut_depth as _m
            _print_json({"catalog": _m.alpine_hut_depth_catalog(), "self_check": _m.run_all_tests()})
        elif args.command == "area-batches":
            import automation_area_batches as batches
            _print_json({"catalog": batches.area_batches_catalog(),
                         "self_check": batches.run_all_tests()})
        elif args.command == "trust":
            import automation_audit_policy_fuzz as trust
            _print_json({"catalog": trust.trust_catalog(),
                         "self_check": trust.run_all_tests(),
                         "fuzz": trust.run_fuzz_campaign(
                             seed=args.seed, cases=args.fuzz_cases)})
        elif args.command == "organize":
            _print_json(organize_files_plan(args.paths))
        elif args.command == "price":
            _print_json(price_watch(args.previous, args.current, args.target))
        elif args.command == "study":
            _print_json(study_plan(args.topics, days=args.days,
                                   minutes_per_day=args.minutes))
        elif args.command == "actions":
            _print_json(extract_action_items("\n".join(args.lines)))
        elif args.command == "summarize":
            print(summarize_text(args.text, max_sentences=args.sentences))
        elif args.command in ("app", "doctor", "safety-lab", "sector"):
            import automation_app
            if args.command == "app":
                automation_app.serve(args.host, args.port)
            elif args.command == "doctor":
                _print_json(automation_app.status())
            elif args.command == "safety-lab":
                _print_json(automation_app.safety_lab())
            else:
                _print_json(automation_app.handle("sector", {"sector": args.name}))
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
