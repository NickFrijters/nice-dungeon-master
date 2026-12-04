#!/usr/bin/env python3
"""
character_builder.py — the data and the arithmetic behind the browser's
character creation screen (Manage characters → Create a character).

The screen gathers choices; this module turns them into a legal level-N sheet
and writes it in the same Markdown shape as templates/character-sheet.md, so
party.py, the sidebar and the Dungeon Master all read it like any other sheet.
All the math reuses character.py (racial bonuses, background increases,
Armor Class, proficiency, hit dice); nothing is computed twice.

What it does NOT decide: subclass and higher-level features, spells for a
player who left them open, and Dragonborn ancestry details beyond the colour.
Those are listed under "## Still to choose with the DM" on the sheet, and the
display queues a `[Menu]: character-created` line so Claude finishes them.

    python3 character_builder.py options [--ruleset 2014|2024]
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character as ch  # noqa: E402

STATS = ch.STATS
STANDARD_ARRAY = (15, 14, 13, 12, 10, 8)
POINT_BUY_COST = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}
POINT_BUY_BUDGET = 27
ABILITY_NAMES = {"STR": "Strength", "DEX": "Dexterity", "CON": "Constitution",
                 "INT": "Intelligence", "WIS": "Wisdom", "CHA": "Charisma"}
ABILITY_HELP = {
    "STR": "lifting, climbing, hitting hard with heavy weapons",
    "DEX": "quick reflexes, sneaking, bows and light blades, dodging",
    "CON": "toughness: more hit points, resisting poison and fatigue",
    "INT": "knowledge, memory, solving puzzles; wizards cast with it",
    "WIS": "noticing things, gut feeling, willpower; clerics and druids cast with it",
    "CHA": "talking, charm, leadership; bards, sorcerers, warlocks and paladins cast with it",
}

# ─── Classes (SRD 5.1 level-1 data) ──────────────────────────────────────────
# priority: the order the standard array is handed out in for "Recommended".
# kit: weapons (SRD index, count), armor (SRD index or none), shield, gear.
# cantrips/spells: how many a level-1 character picks; "prepared" means the
# number is the casting modifier + level (minimum 1) and the list is the whole
# class list. 0/0 means no spells at level 1.
CLASSES = {
    "barbarian": dict(
        blurb="A fierce warrior who flies into a rage. Lots of hit points, hits very hard. Simple to play.",
        new=True, priority=["STR", "CON", "DEX", "WIS", "CHA", "INT"],
        skills=(2, ["Animal Handling", "Athletics", "Intimidation", "Nature", "Perception", "Survival"]),
        rec_skills=["Athletics", "Perception"],
        armor_prof="light and medium armor, shields; simple and martial weapons",
        weapons=[("greataxe", 1), ("handaxe", 2), ("javelin", 4)], armor="none", shield=False,
        gear=["Explorer's pack"],
        features=["Rage (2 per long rest, +2 damage, resistance to bludgeoning/piercing/slashing)",
                  "Unarmored Defense (AC 10 + DEX + CON without armor)"],
        caster=None, cantrips=0, spells=0),
    "bard": dict(
        blurb="A musician and storyteller whose words carry magic. Helps friends, talks their way through.",
        new=False, priority=["CHA", "DEX", "CON", "WIS", "INT", "STR"],
        skills=(3, sorted(ch.SKILLS)), rec_skills=["Persuasion", "Deception", "Performance"],
        armor_prof="light armor; simple weapons, hand crossbows, longswords, rapiers, shortswords",
        weapons=[("rapier", 1), ("dagger", 1)], armor="leather-armor", shield=False,
        gear=["Diplomat's pack", "Lute"],
        features=["Spellcasting (CHA)", "Bardic Inspiration (d6, CHA-modifier times per long rest)"],
        caster="CHA", cantrips=2, spells=4),
    "cleric": dict(
        blurb="A priest with divine magic. Heals friends, wears armor, good in a fight too.",
        new=True, priority=["WIS", "CON", "STR", "DEX", "CHA", "INT"],
        skills=(2, ["History", "Insight", "Medicine", "Persuasion", "Religion"]),
        rec_skills=["Insight", "Medicine"],
        armor_prof="light and medium armor, shields; simple weapons",
        weapons=[("mace", 1), ("crossbow-light", 1)], armor="scale-mail", shield=True,
        gear=["Priest's pack", "Holy symbol", "20 crossbow bolts"],
        features=["Spellcasting (WIS, prepared)", "Divine Domain (Life Domain in the SRD)"],
        caster="WIS", cantrips=3, spells="prepared"),
    "druid": dict(
        blurb="A guardian of nature with plant and animal magic. Later turns into animals.",
        new=False, priority=["WIS", "CON", "DEX", "INT", "CHA", "STR"],
        skills=(2, ["Arcana", "Animal Handling", "Insight", "Medicine", "Nature", "Perception", "Religion", "Survival"]),
        rec_skills=["Nature", "Perception"],
        armor_prof="light and medium armor and shields (not metal); clubs, daggers, darts, javelins, maces, "
                   "quarterstaffs, scimitars, sickles, slings, spears",
        weapons=[("scimitar", 1)], armor="leather-armor", shield=True,
        gear=["Explorer's pack", "Druidic focus"],
        features=["Druidic (secret language)", "Spellcasting (WIS, prepared)"],
        caster="WIS", cantrips=2, spells="prepared"),
    "fighter": dict(
        blurb="A trained soldier, good with every weapon and armor. The easiest class to start with.",
        new=True, priority=["STR", "CON", "DEX", "WIS", "CHA", "INT"],
        skills=(2, ["Acrobatics", "Animal Handling", "Athletics", "History", "Insight", "Intimidation",
                    "Perception", "Survival"]),
        rec_skills=["Athletics", "Perception"],
        armor_prof="all armor, shields; simple and martial weapons",
        weapons=[("longsword", 1), ("crossbow-light", 1)], armor="chain-mail", shield=True,
        gear=["Dungeoneer's pack", "20 crossbow bolts"],
        features=["Fighting Style", "Second Wind (bonus action: regain 1d10 + level HP, once per short rest)"],
        caster=None, cantrips=0, spells=0, style=True),
    "monk": dict(
        blurb="A martial artist who fights with fists and speed. Quick, nimble, hard to pin down.",
        new=False, priority=["DEX", "WIS", "CON", "STR", "INT", "CHA"],
        skills=(2, ["Acrobatics", "Athletics", "History", "Insight", "Religion", "Stealth"]),
        rec_skills=["Acrobatics", "Stealth"],
        armor_prof="no armor; simple weapons, shortswords",
        weapons=[("shortsword", 1), ("dart", 10)], armor="none", shield=False,
        gear=["Dungeoneer's pack"],
        features=["Unarmored Defense (AC 10 + DEX + WIS without armor or shield)",
                  "Martial Arts (d4 unarmed strikes, DEX for monk weapons, bonus-action strike)"],
        caster=None, cantrips=0, spells=0),
    "paladin": dict(
        blurb="A holy knight bound by an oath. Heavy armor, strong attacks, some healing.",
        new=True, priority=["STR", "CHA", "CON", "WIS", "DEX", "INT"],
        skills=(2, ["Athletics", "Insight", "Intimidation", "Medicine", "Persuasion", "Religion"]),
        rec_skills=["Athletics", "Persuasion"],
        armor_prof="all armor, shields; simple and martial weapons",
        weapons=[("longsword", 1), ("javelin", 5)], armor="chain-mail", shield=True,
        gear=["Priest's pack", "Holy symbol"],
        features=["Divine Sense (1 + CHA-modifier times per long rest)", "Lay on Hands (pool of 5 x level HP)"],
        caster=None, cantrips=0, spells=0),
    "ranger": dict(
        blurb="A hunter and tracker of the wilds. Great with a bow, knows the land.",
        new=True, priority=["DEX", "WIS", "CON", "STR", "INT", "CHA"],
        skills=(3, ["Animal Handling", "Athletics", "Insight", "Investigation", "Nature", "Perception",
                    "Stealth", "Survival"]),
        rec_skills=["Perception", "Stealth", "Survival"],
        armor_prof="light and medium armor, shields; simple and martial weapons",
        weapons=[("longbow", 1), ("shortsword", 2)], armor="scale-mail", shield=False,
        gear=["Explorer's pack", "Quiver with 20 arrows"],
        features=["Favored Enemy (choose with the DM)", "Natural Explorer (choose a terrain with the DM)"],
        caster=None, cantrips=0, spells=0),
    "rogue": dict(
        blurb="A sneaky expert: locks, traps, stealth and a nasty surprise attack.",
        new=True, priority=["DEX", "CON", "WIS", "CHA", "INT", "STR"],
        skills=(4, ["Acrobatics", "Athletics", "Deception", "Insight", "Intimidation", "Investigation",
                    "Perception", "Performance", "Persuasion", "Sleight of Hand", "Stealth"]),
        rec_skills=["Stealth", "Perception", "Acrobatics", "Investigation"],
        armor_prof="light armor; simple weapons, hand crossbows, longswords, rapiers, shortswords; thieves' tools",
        weapons=[("rapier", 1), ("shortbow", 1), ("dagger", 2)], armor="leather-armor", shield=False,
        gear=["Burglar's pack", "Thieves' tools", "Quiver with 20 arrows"],
        features=["Expertise (double proficiency in two skills: choose with the DM)", "Sneak Attack (1d6)",
                  "Thieves' Cant"],
        caster=None, cantrips=0, spells=0),
    "sorcerer": dict(
        blurb="Born with magic in the blood. Few spells, but cast them in powerful, flexible ways.",
        new=False, priority=["CHA", "CON", "DEX", "WIS", "INT", "STR"],
        skills=(2, ["Arcana", "Deception", "Insight", "Intimidation", "Persuasion", "Religion"]),
        rec_skills=["Arcana", "Persuasion"],
        armor_prof="no armor; daggers, darts, slings, quarterstaffs, light crossbows",
        weapons=[("crossbow-light", 1), ("dagger", 2)], armor="none", shield=False,
        gear=["Dungeoneer's pack", "Component pouch", "20 crossbow bolts"],
        features=["Spellcasting (CHA)", "Sorcerous Origin (Draconic Bloodline in the SRD)"],
        caster="CHA", cantrips=4, spells=2),
    "warlock": dict(
        blurb="Made a pact with a powerful being in exchange for magic. Mysterious, with a strong magic blast.",
        new=False, priority=["CHA", "CON", "DEX", "WIS", "INT", "STR"],
        skills=(2, ["Arcana", "Deception", "History", "Intimidation", "Investigation", "Nature", "Religion"]),
        rec_skills=["Arcana", "Deception"],
        armor_prof="light armor; simple weapons",
        weapons=[("crossbow-light", 1), ("dagger", 2)], armor="leather-armor", shield=False,
        gear=["Scholar's pack", "Component pouch", "20 crossbow bolts"],
        features=["Otherworldly Patron (the Fiend in the SRD)", "Pact Magic (CHA, slots return on a short rest)"],
        caster="CHA", cantrips=2, spells=2),
    "wizard": dict(
        blurb="A scholar of magic with a spellbook. The most spells, but fragile in a fight.",
        new=False, priority=["INT", "CON", "DEX", "WIS", "CHA", "STR"],
        skills=(2, ["Arcana", "History", "Insight", "Investigation", "Medicine", "Religion"]),
        rec_skills=["Arcana", "Investigation"],
        armor_prof="no armor; daggers, darts, slings, quarterstaffs, light crossbows",
        weapons=[("quarterstaff", 1), ("dagger", 1)], armor="none", shield=False,
        gear=["Scholar's pack", "Spellbook", "Component pouch"],
        features=["Spellcasting (INT, prepared from the spellbook)", "Arcane Recovery"],
        caster="INT", cantrips=3, spells="prepared"),
}

# Level-1 spell slots, by class (SRD 5.1). Pact Magic is one slot.
SLOTS_L1 = {"bard": 2, "cleric": 2, "druid": 2, "sorcerer": 2, "warlock": 1, "wizard": 2}

# ─── Races (2014) and species (2024) ─────────────────────────────────────────
RACE_BLURBS = {
    "dwarf": "Short, sturdy and stubborn. Tough, sees in the dark, resists poison.",
    "elf": "Graceful and long-lived. Quick, sharp senses, sees in the dark.",
    "halfling": "Small and cheerful. Lucky, brave and good at staying out of sight.",
    "human": "Adaptable and ambitious. A little better at everything.",
    "dragonborn": "Proud dragon-folk. Breathes a blast of fire, ice or lightning.",
    "gnome": "Small, curious inventors and tinkerers. Clever and hard to fool with magic.",
    "half-elf": "Between two worlds. Charming, versatile, sees in the dark.",
    "half-orc": "Strong and fierce. Hard to knock down, hits hard.",
    "tiefling": "Touched by fiendish blood: horns and a tail. Resists fire, knows a little magic.",
    "goliath": "Huge mountain-folk. Very strong, can grow even larger for a moment.",
    "orc": "Powerful and relentless. Keeps going when others would fall.",
}
RACES_2014 = ["human", "dwarf", "elf", "halfling", "half-orc", "half-elf", "dragonborn", "gnome", "tiefling"]
SPECIES_2024 = ["human", "dwarf", "elf", "halfling", "orc", "goliath", "dragonborn", "gnome", "tiefling"]
SPEED = {"dwarf": 25, "halfling": 25, "gnome": 25, "goliath": 35}
DRAGON_COLOURS = ["Black (acid)", "Blue (lightning)", "Brass (fire)", "Bronze (lightning)", "Copper (acid)",
                  "Gold (fire)", "Green (poison)", "Red (fire)", "Silver (cold)", "White (cold)"]
RACE_TRAITS_FALLBACK = {
    "human": ["Extra language of your choice"],
    "dragonborn": ["Draconic Ancestry", "Breath Weapon", "Damage Resistance"],
    "goliath": ["Giant Ancestry", "Large Form (from level 5)", "Powerful Build"],
    "orc": ["Adrenaline Rush", "Darkvision", "Relentless Endurance"],
}

# ─── Backgrounds ─────────────────────────────────────────────────────────────
BACKGROUNDS_2014 = {
    "acolyte": (["Insight", "Religion"], "Raised in a temple, serving a god."),
    "charlatan": (["Deception", "Sleight of Hand"], "A smooth-talking con artist."),
    "criminal": (["Deception", "Stealth"], "Lived on the wrong side of the law."),
    "entertainer": (["Acrobatics", "Performance"], "Performs for crowds: music, dance, juggling."),
    "folk-hero": (["Animal Handling", "Survival"], "A common person who once stood up to danger."),
    "guild-artisan": (["Insight", "Persuasion"], "A skilled crafter, member of a guild."),
    "hermit": (["Medicine", "Religion"], "Lived alone, far from everyone, for years."),
    "noble": (["History", "Persuasion"], "Born into a rich and powerful family."),
    "outlander": (["Athletics", "Survival"], "Grew up in the wild, far from towns."),
    "sage": (["Arcana", "History"], "Spent years studying old books and lore."),
    "sailor": (["Athletics", "Perception"], "Worked on ships at sea."),
    "soldier": (["Athletics", "Intimidation"], "Served in an army."),
    "urchin": (["Sleight of Hand", "Stealth"], "Grew up poor and alone on city streets."),
}
BACKGROUNDS_2024 = {
    "acolyte": (["Insight", "Religion"], "Raised in a temple, serving a god.", "Magic Initiate (Cleric)"),
    "criminal": (["Sleight of Hand", "Stealth"], "Lived on the wrong side of the law.", "Alert"),
    "sage": (["Arcana", "History"], "Spent years studying old books and lore.", "Magic Initiate (Wizard)"),
    "soldier": (["Athletics", "Intimidation"], "Served in an army.", "Savage Attacker"),
}
ALIGNMENTS = ["Lawful Good", "Neutral Good", "Chaotic Good", "Lawful Neutral", "True Neutral",
              "Chaotic Neutral", "Lawful Evil", "Neutral Evil", "Chaotic Evil"]

NAME_RE = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ' .-]{0,39}$")


def _srd() -> dict:
    from paths import data_dir
    return json.loads((data_dir() / "dnd5e_srd.json").read_text(encoding="utf-8"))


def title(key: str) -> str:
    return " ".join(w.capitalize() for w in key.replace("-", " ").split())


def _race_record(srd: dict, race: str) -> dict:
    return next((r for r in srd.get("races", []) if r["index"] == race), {})


def _subrace_of(srd: dict, race: str) -> str:
    """The SRD has one subrace per race at most; a character of that race gets it."""
    sub = next((s for s in srd.get("subraces", []) if ch._race_key(s.get("race", "")) == race), None)
    return sub["index"] if sub else ""


def options(ruleset: str = "2014") -> dict:
    """Everything the creation screen needs to draw its choices."""
    srd = _srd()
    ruleset = "2024" if str(ruleset) == "2024" else "2014"
    races = []
    for key in (SPECIES_2024 if ruleset == "2024" else RACES_2014):
        rec = _race_record(srd, key)
        sub = _subrace_of(srd, key) if ruleset == "2014" else ""
        raw = dict(ch.RACE_BONUSES.get(key, {}))
        for s, n in ch.SUBRACE_BONUSES.get(sub, {}).items():
            raw[s] = raw.get(s, 0) + n
        bonus = {s: raw[s] for s in STATS if s in raw}           # STR..CHA order for the screen
        races.append({"key": key, "name": rec.get("name") or title(key), "blurb": RACE_BLURBS.get(key, ""),
                      "subrace": title(sub) if sub else "",
                      "bonus": bonus if ruleset == "2014" else {},
                      "choose_two": ruleset == "2014" and key == "half-elf",
                      "speed": rec.get("speed") or SPEED.get(key, 30),
                      "traits": rec.get("traits") or RACE_TRAITS_FALLBACK.get(key, []),
                      "dragon": key == "dragonborn"})
    classes = []
    for key, c in CLASSES.items():
        classes.append({"key": key, "name": title(key), "blurb": c["blurb"], "new": c["new"],
                        "hit_die": ch.HIT_DICE[key], "saves": ch.SAVE_PROFS[key],
                        "priority": c["priority"], "skill_count": c["skills"][0], "skill_list": c["skills"][1],
                        "rec_skills": c["rec_skills"], "armor_prof": c["armor_prof"],
                        "features": c["features"], "caster": c["caster"], "cantrips": c["cantrips"],
                        "spells": c["spells"], "style": bool(c.get("style"))})
    if ruleset == "2024":
        backgrounds = [{"key": k, "name": title(k), "skills": v[0], "blurb": v[1], "feat": v[2],
                        "abilities": list(ch.BACKGROUND_ABILITIES[k])} for k, v in BACKGROUNDS_2024.items()]
    else:
        backgrounds = [{"key": k, "name": title(k), "skills": v[0], "blurb": v[1]}
                       for k, v in BACKGROUNDS_2014.items()]
    styles = sorted({(o["class"].lower(), o["name"]) for o in srd.get("class_options", [])
                     if o.get("kind") == "fighting_style"})
    spells = {}
    for key, c in CLASSES.items():
        if c["caster"]:
            name = title(key)
            spells[key] = [{"name": s["name"], "level": s["level"],
                            "about": (s.get("description") or "").split("\n")[0][:220]}
                           for s in srd.get("spells", []) if name in s.get("classes", []) and s["level"] <= 1]
    return {"ruleset": ruleset, "races": races, "classes": classes, "backgrounds": backgrounds,
            "alignments": ALIGNMENTS, "dragon_colours": DRAGON_COLOURS,
            "fighting_styles": {cls: [n for c2, n in styles if c2 == cls] for cls in ("fighter",)},
            "spells": spells, "skills": ch.SKILLS, "abilities": ABILITY_NAMES, "ability_help": ABILITY_HELP,
            "standard_array": list(STANDARD_ARRAY), "point_buy": {"budget": POINT_BUY_BUDGET,
                                                                  "cost": POINT_BUY_COST}}


def recommended_scores(cls: str) -> dict:
    """The standard array handed out in the class's priority order."""
    order = CLASSES[cls]["priority"]
    return {stat: STANDARD_ARRAY[i] for i, stat in enumerate(order)}


def _check_scores(scores: dict, method: str) -> None:
    if set(scores) != set(STATS):
        raise ValueError("Give all six ability scores.")
    vals = [scores[s] for s in STATS]
    if method == "standard":
        if sorted(vals, reverse=True) != list(STANDARD_ARRAY):
            raise ValueError("The standard array is 15, 14, 13, 12, 10, 8: use each number once.")
    elif method == "pointbuy":
        if any(v not in POINT_BUY_COST for v in vals):
            raise ValueError("With point buy every score is between 8 and 15.")
        spent = sum(POINT_BUY_COST[v] for v in vals)
        if spent > POINT_BUY_BUDGET:
            raise ValueError(f"That costs {spent} points; you have {POINT_BUY_BUDGET}.")
    elif method == "roll":
        if any(not 3 <= v <= 18 for v in vals):
            raise ValueError("Rolled scores are between 3 and 18.")
    else:
        raise ValueError("Pick how to make the scores: standard array, point buy or roll.")


def _weapon_row(rec: dict, scores: dict, prof: int, style: str) -> dict:
    props = [p for p in (rec.get("properties") or []) if p != "Monk"]   # "Monk" is a dataset tag, not a property
    ranged = "Ammunition" in props or not str(rec.get("range", "")).startswith("5/")
    if "Finesse" in props:
        ability = "DEX" if ch.mod(scores["DEX"]) >= ch.mod(scores["STR"]) else "STR"
    else:
        ability = "DEX" if ranged else "STR"
    m = ch.mod(scores[ability])
    to_hit = m + prof + (2 if ranged and ch._race_key(style) == "archery" else 0)
    dmg_bonus = m + (2 if not ranged and ch._race_key(style) == "dueling" and "Two-Handed" not in props else 0)
    dice, _, dtype = (rec.get("damage") or "").partition(" ")
    notes = ", ".join(props)
    if rec.get("range") and not str(rec["range"]).startswith("5/"):
        notes = (notes + ", " if notes else "") + rec["range"]
    return {"name": rec["name"], "to_hit": ch.fmt(to_hit),
            "damage": f"{dice}{ch.fmt(dmg_bonus) if dmg_bonus else ''}", "type": dtype, "notes": notes}


def build(choices: dict, ruleset: str = "2014") -> dict:
    """Validate the screen's choices and compute the whole sheet. Raises ValueError with a plain message."""
    srd = _srd()
    ruleset = "2024" if str(ruleset) == "2024" else "2014"
    name = " ".join(str(choices.get("name", "")).split())
    if not NAME_RE.match(name):
        raise ValueError("Give the character a name (letters, spaces, ' . -; up to 40).")
    cls = str(choices.get("class", "")).lower()
    if cls not in CLASSES:
        raise ValueError("Pick a class.")
    c = CLASSES[cls]
    race = str(choices.get("race", "")).lower()
    if race not in (SPECIES_2024 if ruleset == "2024" else RACES_2014):
        raise ValueError("Pick a " + ("species." if ruleset == "2024" else "race."))
    bg = str(choices.get("background", "")).lower()
    bgs = BACKGROUNDS_2024 if ruleset == "2024" else BACKGROUNDS_2014
    if bg not in bgs:
        raise ValueError("Pick a background.")
    try:
        level = int(choices.get("level") or 1)
    except (TypeError, ValueError):
        raise ValueError("Level must be a number.")
    if not 1 <= level <= 20:
        raise ValueError("Level must be between 1 and 20.")
    method = str(choices.get("method", "standard"))
    try:
        base = {s: int((choices.get("scores") or {}).get(s)) for s in STATS}
    except (TypeError, ValueError):
        raise ValueError("Give all six ability scores.")
    _check_scores(base, method)

    notes: list = []
    sub = _subrace_of(srd, race) if ruleset == "2014" else ""
    if ruleset == "2014":
        scores, applied, _ = ch.apply_racial_bonuses(base, race, sub)
        if race == "half-elf":
            extra = [str(x).upper() for x in (choices.get("half_elf") or [])]
            if len(set(extra)) != 2 or not set(extra) <= set(STATS) - {"CHA"}:
                raise ValueError("A half-elf adds +1 to two different abilities other than Charisma: pick two.")
            for s in extra:
                scores[s] += 1
                applied[s] = applied.get(s, 0) + 1
        source = title(sub or race) + " racial bonus"
    else:
        spec = str(choices.get("bg_asi", "")).strip()
        if not spec:
            raise ValueError("Pick which abilities your background raises.")
        applied = ch.parse_background_asi(spec, bg)
        scores = dict(base)
        for s, n in applied.items():
            scores[s] += n
        source = title(bg) + " background increase"
    if any(v > 20 for v in scores.values()):
        raise ValueError("A score cannot go above 20.")

    bg_skills = bgs[bg][0]
    picked = [str(s) for s in (choices.get("skills") or [])]
    count, allowed = c["skills"]
    picked = [s for s in picked if s not in bg_skills]
    if len(set(picked)) != count or not set(picked) <= set(allowed):
        raise ValueError(f"Pick {count} different {title(cls)} skills (not ones your background already gives).")
    skills = sorted(set(picked) | set(bg_skills))

    style = ""
    if c.get("style"):
        style = str(choices.get("fighting_style") or "Defense")
        if style not in options(ruleset)["fighting_styles"]["fighter"]:
            raise ValueError("Pick a fighting style.")

    prof = ch.PROF_BONUS[level]
    hd = ch.HIT_DICE[cls]
    con = ch.mod(scores["CON"])
    hp = max(1, hd + con) + sum(max(1, hd // 2 + 1 + con) for _ in range(level - 1))
    if race == "dwarf":
        hp += level           # Dwarven Toughness (Hill Dwarf in 2014, every Dwarf in 2024)
    ac, ac_breakdown, ac_notes = ch.armor_class(scores, cls, c["armor"], c["shield"], style)
    notes += ac_notes

    equipment = {e["index"]: e for e in srd.get("equipment", [])}
    attacks, weapon_lines = [], []
    for idx, n in c["weapons"]:
        rec = equipment.get(idx)
        if not rec:
            continue
        weapon_lines.append(rec["name"] + (f" (x{n})" if n > 1 else ""))
        attacks.append(_weapon_row(rec, scores, prof, style))
    if cls == "monk":
        attacks.append({"name": "Unarmed strike", "to_hit": ch.fmt(ch.mod(max(scores["DEX"], scores["STR"])) + prof),
                        "damage": f"1d4{ch.fmt(ch.mod(max(scores['DEX'], scores['STR'])))}", "type": "Bludgeoning",
                        "notes": "Martial Arts"})

    cantrips, spells = [], []
    to_choose: list = []
    if c["caster"]:
        allowed_spells = {s["name"]: s["level"] for s in options(ruleset)["spells"].get(cls, [])}
        want_c = c["cantrips"]
        want_s = max(1, ch.mod(scores[c["caster"]]) + level) if c["spells"] == "prepared" else c["spells"]
        for s in (choices.get("spells") or []):
            if allowed_spells.get(s) == 0 and s not in cantrips:
                cantrips.append(s)
            elif allowed_spells.get(s) == 1 and s not in spells:
                spells.append(s)
        if len(cantrips) > want_c or len(spells) > want_s:
            raise ValueError(f"A level-1 {title(cls)} picks {want_c} cantrips and {want_s} spells.")
        if level > 1 or len(cantrips) < want_c or len(spells) < want_s:
            to_choose.append("Spells: the DM helps pick the rest" if (cantrips or spells)
                             else "Spells: the DM picks them with you")
    if level > 1:
        to_choose.append(f"Level {level}: subclass and the features, choices and spells of levels 2 to {level}")
    if cls == "ranger":
        to_choose.append("Favored Enemy and Natural Explorer")
    if cls == "rogue":
        to_choose.append("Expertise: two skills")
    if race == "human" and ruleset == "2014":
        to_choose.append("One extra language")
    if ruleset == "2024":
        to_choose.append("2024 rules: Weapon Mastery and other 2024 class details")
    dragon = ""
    if race == "dragonborn":
        dragon = str(choices.get("dragon") or "")
        if dragon not in DRAGON_COLOURS:
            raise ValueError("Pick your dragon ancestry.")
    alignment = str(choices.get("alignment") or "")
    if alignment and alignment not in ALIGNMENTS:
        raise ValueError("Pick an alignment from the list.")
    experience = "New" if str(choices.get("experience")) == "New" else "Experienced"

    rrec = _race_record(srd, race)
    traits = list(rrec.get("traits") or RACE_TRAITS_FALLBACK.get(race, []))
    if sub:
        traits += next((s.get("traits", []) for s in srd["subraces"] if s["index"] == sub), [])
    if dragon:
        traits = [f"Draconic Ancestry: {dragon}"] + [t for t in traits if t != "Draconic Ancestry"]

    saves = {s: ch.mod(scores[s]) + (prof if s in ch.SAVE_PROFS[cls] else 0) for s in STATS}
    skill_bonus = {k: ch.mod(scores[a]) + (prof if k in skills else 0) for k, a in ch.SKILLS.items()}
    slots = SLOTS_L1.get(cls, 0) if level == 1 else 0
    return {
        "name": name, "player": " ".join(str(choices.get("player", "")).split())[:40],
        "class": cls, "race": race, "subrace": sub, "background": bg, "level": level, "ruleset": ruleset,
        "experience": experience, "alignment": alignment, "method": method,
        "base": base, "bonus": applied, "bonus_source": source, "scores": scores,
        "mods": {s: ch.mod(v) for s, v in scores.items()},
        "prof": prof, "hp": hp, "hit_die": hd, "ac": ac, "ac_breakdown": ac_breakdown,
        "initiative": ch.mod(scores["DEX"]),
        "speed": (rrec.get("speed") or SPEED.get(race, 30)), "saves": saves, "save_profs": ch.SAVE_PROFS[cls],
        "skills": skills, "skill_bonus": skill_bonus, "attacks": attacks, "weapons": weapon_lines,
        "armor": (equipment.get(c["armor"], {}).get("name") if c["armor"] != "none" else ""),
        "shield": c["shield"], "gear": c["gear"], "features": c["features"], "style": style,
        "traits": traits, "feat": BACKGROUNDS_2024[bg][2] if ruleset == "2024" else "",
        "cantrips": cantrips, "spells": spells, "slots": slots, "caster": c["caster"],
        "spell_dc": 8 + prof + ch.mod(scores[c["caster"]]) if c["caster"] else None,
        "spell_attack": prof + ch.mod(scores[c["caster"]]) if c["caster"] else None,
        "to_choose": to_choose, "notes": notes, "dragon": dragon,
        "about": " ".join(str(choices.get("about", "")).split())[:400],
        "looks": " ".join(str(choices.get("looks", "")).split())[:300],
        "xp_next": ch.XP_THRESHOLDS.get(level + 1, "MAX"), "xp": ch.XP_THRESHOLDS.get(level, 0),
    }


def file_name(name: str) -> str:
    """The sheet's file name: the name with spaces as hyphens, only safe characters."""
    import unicodedata
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    stem = re.sub(r"[^A-Za-z0-9'-]+", "-", plain).replace("'", "").strip("-")
    return (stem or "character")[:40] + ".md"


def render(b: dict, campaign: str = "", date: str = "") -> str:
    """The sheet as Markdown, in the shape of templates/character-sheet.md."""
    f = ch.fmt
    base_txt = ", ".join("%s %s" % (s, b["base"][s]) for s in STATS)
    bonus_txt = ", ".join("%s %s" % (s, f(n)) for s, n in b["bonus"].items())
    race = title(b["subrace"] or b["race"])
    L = [f"# {b['name']}",
         f"**Player:** {b['player'] or '—'}  **Campaign:** {campaign or '—'}  **Last Updated:** {date}",
         "", "## Identity",
         f"- **Race:** {race} | **Class:** {title(b['class'])} | **Level:** {b['level']} | "
         f"**Background:** {title(b['background'])}",
         f"- **Alignment:** {b['alignment'] or '—'} | **XP:** {b['xp']} / {b['xp_next']}",
         f"- **Experience:** {b['experience']} | **Ruleset:** {b['ruleset']}",
         "", "## Character Pillar"]
    if b["about"]:
        L += [f"- **Player's sentence:** *\"{b['about']}\"*",
              "- **Derived pillar:** (the DM derives it from the sentence)", "- **Active hooks:** —"]
    else:
        L += ["*(Left blank: the player skipped it.)*"]
    L += ["", "## Campaign History", f"- **Origin campaign:** {campaign or '—'}", "- **Previous campaigns:** —",
          "", "## Ability Scores", "| STR | DEX | CON | INT | WIS | CHA |", "|-----|-----|-----|-----|-----|-----|",
          "| " + " | ".join(f"{b['scores'][s]} ({f(b['mods'][s])})" for s in STATS) + " |", "",
          f"*Base scores via {dict(standard='the standard array', pointbuy='point buy', roll='rolling 4d6').get(b['method'])}"
          f" ({base_txt}). {b['bonus_source']} applied: {bonus_txt or 'none'}.*",
          "", "## Combat Stats", f"- **HP:** {b['hp']} / {b['hp']} | **Temp HP:** 0",
          f"- **AC:** {b['ac']} | **Initiative:** {f(b['initiative'])} | **Speed:** {b['speed']} ft",
          f"- **Hit Dice:** {b['level']}d{b['hit_die']} (remaining: {b['level']})",
          "- **Death Saves:** Successes: 0 | Failures: 0", "",
          f"*AC: {b['ac_breakdown']}.*" + ("".join(f" {n}." for n in b["notes"])),
          "", "## Saving Throws", "| STR | DEX | CON | INT | WIS | CHA |", "|-----|-----|-----|-----|-----|-----|",
          "| " + " | ".join(f(b["saves"][s]) + ("*" if s in b["save_profs"] else "") for s in STATS) + " |", "",
          f"*\\* = proficient (proficiency bonus {f(b['prof'])})*", "", "## Skills",
          "| Skill | Ability | Bonus | Proficient |", "|-------|---------|-------|-----------|"]
    for k in sorted(ch.SKILLS):
        L.append(f"| {k} | {ch.SKILLS[k]} | {f(b['skill_bonus'][k])} | {'✓' if k in b['skills'] else '—'} |")
    L += ["", "## Attacks", "| Name | Attack Bonus | Damage | Type | Notes |", "|------|-------------|--------|------|-------|"]
    for a in b["attacks"]:
        L.append(f"| {a['name']} | {a['to_hit']} | {a['damage']} | {a['type']} | {a['notes']} |")
    if b["caster"]:
        L += ["", "## Spell Slots (if applicable)", "| Level | Total | Used |", "|-------|-------|------|",
              f"| 1st | {b['slots'] or '—'} | 0 |", "",
              f"*Spellcasting ability {b['caster']}: save DC {b['spell_dc']}, spell attack {f(b['spell_attack'])}.*",
              "", "## Known Spells / Cantrips",
              f"- **Cantrips:** {', '.join(b['cantrips']) or '(to choose with the DM)'}",
              f"- **1st level:** {', '.join(b['spells']) or '(to choose with the DM)'}"]
    L += ["", "## Features & Traits", "", f"### {title(b['class'])}"]
    L += [f"- {x}" for x in b["features"]]
    if b["style"]:
        L.append(f"- Fighting Style: {b['style']}")
    L += ["", f"### {race} {'Species' if b['ruleset'] == '2024' else 'Racial'}"]
    L += [f"- {t}" for t in b["traits"]] or ["-"]
    L += ["", f"### {title(b['background'])} Background",
          f"- Skill proficiencies: {', '.join((BACKGROUNDS_2024 if b['ruleset'] == '2024' else BACKGROUNDS_2014)[b['background']][0])}"]
    if b["feat"]:
        L.append(f"- Origin feat: {b['feat']}")
    L += ["", "## Equipment & Inventory", "**Weapons:**"] + [f"- {w}" for w in b["weapons"]] + [
          "", "**Armour:**"] + ([f"- {b['armor']}"] if b["armor"] else []) + (["- Shield"] if b["shield"] else []) + (
          [] if b["armor"] or b["shield"] else ["- none"]) + [
          "", "**Adventuring Gear:**"] + [f"- {g}" for g in b["gear"]] + ["", "**Currency:** 10gp 0sp 0cp", ""]
    if b["to_choose"]:
        L += ["## Still to choose with the DM"] + [f"- {x}" for x in b["to_choose"]] + [""]
    L += ["## Backstory & Notes"]
    if b["looks"]:
        L.append(f"- **Looks:** {b['looks']}")
    L.append("- Made with the character creation screen.")
    return "\n".join(L) + "\n"


def main(argv: list) -> int:
    if argv[:1] == ["options"]:
        rs = argv[argv.index("--ruleset") + 1] if "--ruleset" in argv else "2014"
        print(json.dumps(options(rs), indent=1))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
