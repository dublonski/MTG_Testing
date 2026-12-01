"""Rule-based archetype labels for Pauper decklists.

MTGO doesn't publish archetype names, so each deck is scored against the
signature cards below. A deck gets the archetype with the highest score, as
long as that score reaches ``min_score``; otherwise it's labelled "Other".

The signature lists were derived by clustering ~950 MTGO decks from Sep-Nov
2026. The meta moves, so edit, rename or add archetypes freely; then re-run
``python3 -m pauper_meta load --skip-fetch`` to relabel everything.

Weights: 3 = defines the deck, 2 = strong signal, 1 = supporting card.
"""

from __future__ import annotations

ARCHETYPES: list[dict] = [
    {"name": "Red Madness", "min_score": 6, "cards": {
        "Sneaky Snacker": 3, "Fiery Temper": 3, "Guttersnipe": 2, "Highway Robbery": 2,
        "Grab the Prize": 2, "Kessig Flamebreather": 2, "Lava Dart": 1, "Fireblast": 1,
        "Faithless Looting": 1, "Voldaren Epicure": 1}},
    {"name": "Rakdos Madness", "min_score": 6, "cards": {
        "Alms of the Vein": 3, "Kitchen Imp": 3, "Vampire's Kiss": 2, "Fiery Temper": 1,
        "Faithless Looting": 1, "Grab the Prize": 1}},
    {"name": "Terror", "min_score": 5, "cards": {
        "Tolarian Terror": 3, "Cryptic Serpent": 2, "Murmuring Mystic": 2, "Mental Note": 1,
        "Thought Scour": 1, "Sleep of the Dead": 1, "Lórien Revealed": 1}},
    {"name": "Faeries", "min_score": 6, "cards": {
        "Spellstutter Sprite": 3, "Faerie Seer": 2, "Faerie Miscreant": 2, "Ninja of the Deep Hours": 2,
        "Moon-Circuit Hacker": 2, "Of One Mind": 2, "Brinebarrow Intruder": 1, "Sewer-veillance Cam": 1}},
    {"name": "Dimir Control", "min_score": 5, "cards": {
        "Snuff Out": 2, "Thorn of the Black Rose": 2, "Baleful Strix": 2, "Cast Down": 1, "Cut Down": 1,
        "Counterspell": 1, "Suffocating Fumes": 1, "Augur of Bolas": 1}},
    {"name": "Tron", "min_score": 6, "cards": {
        "Urza's Tower": 2, "Urza's Mine": 2, "Urza's Power Plant": 2, "Expedition Map": 1,
        "Crop Rotation": 1, "Conduit Pylons": 1}},
    {"name": "Affinity", "min_score": 6, "cards": {
        "Thoughtcast": 2, "Myr Enforcer": 2, "Seat of the Synod": 1, "Vault of Whispers": 1,
        "Great Furnace": 1, "Ancient Den": 1, "Reckoner's Bargain": 2, "Galvanic Blast": 1,
        "Refurbished Familiar": 1, "Utrom Monitor": 1, "Makeshift Munitions": 1, "Krark-Clan Shaman": 1,
        "Drossforge Bridge": 1, "Mistvault Bridge": 1, "Razortide Bridge": 1, "Silverbluff Bridge": 1}},
    {"name": "Jund Wildfire", "min_score": 5, "cards": {
        "Cleansing Wildfire": 3, "Twisted Landscape": 1, "Writhing Chrysalis": 1, "Lembas": 1,
        "Eviscerator's Insight": 1, "Ichor Wellspring": 1, "Nihil Spellbomb": 1}},
    {"name": "Troll Sacrifice", "min_score": 5, "cards": {
        "Troll of Khazad-dûm": 3, "Khalni Garden": 2, "Fanatical Offering": 2, "Campfire": 1,
        "Tithing Blade": 1, "Haunted Mire": 1}},
    {"name": "Spy Combo", "min_score": 5, "cards": {
        "Balustrade Spy": 3, "Dread Return": 3, "Lotleth Giant": 2, "Generous Ent": 1, "Land Grant": 1}},
    {"name": "Elves", "min_score": 6, "cards": {
        "Priest of Titania": 3, "Timberwatch Elf": 2, "Llanowar Elves": 1, "Elvish Mystic": 1,
        "Fyndhorn Elves": 1, "Nyxborn Hydra": 1, "Quirion Ranger": 1}},
    {"name": "Bogles", "min_score": 6, "cards": {
        "Slippery Bogle": 3, "Gladecover Scout": 3, "Silhana Ledgewalker": 2, "Ethereal Armor": 2,
        "Ancestral Mask": 2, "Armadillo Cloak": 1, "Rancor": 1}},
    {"name": "Green Ramp", "min_score": 6, "cards": {
        "Avenging Hunter": 2, "Annoyed Altisaur": 2, "Eldrazi Repurposer": 2, "Wild Growth": 1,
        "Utopia Sprawl": 1, "Arbor Elf": 1, "Boarding Party": 1, "Writhing Chrysalis": 1,
        "Mwonvuli Acid-Moss": 1}},
    {"name": "Kuldotha Aggro", "min_score": 6, "cards": {
        "Kuldotha Rebirth": 3, "Clockwork Percussionist": 3, "Goblin Tomb Raider": 2, "Goblin Bushwhacker": 2,
        "Burning-Tree Emissary": 2, "Rally at the Hornburg": 2, "Chain Lightning": 1}},
    {"name": "White Weenie", "min_score": 6, "cards": {
        "Ramosian Rally": 3, "Salt Road Packbeast": 2, "Search Party Captain": 2,
        "Martyr's Soul": 2, "Halo Hopper": 2, "Leonardo, Big Brother": 1, "Ornithopter": 1}},
    {"name": "Battle Screech", "min_score": 5, "cards": {
        "Battle Screech": 3, "Kor Skyfisher": 1, "Prismatic Strands": 2, "Lunarch Veteran": 1,
        "Raffine's Informant": 1, "Thraben Charm": 1}},
    {"name": "Familiars", "min_score": 6, "cards": {
        "Sunscape Familiar": 3, "God-Pharaoh's Faithful": 3, "Ghostly Flicker": 2, "Archaeomancer": 1,
        "Snap": 1, "Mnemonic Wall": 1}},
    {"name": "Flicker", "min_score": 5, "cards": {
        "Archaeomancer": 2, "Ephemerate": 2, "Ghostly Flicker": 2, "Mulldrifter": 1, "Mnemonic Wall": 1}},
    {"name": "Gates", "min_score": 5, "cards": {
        "Basilisk Gate": 3, "Cliffgate": 1, "Manor Gate": 1, "Sacred Cat": 1, "Outlaw Medic": 1}},
    {"name": "Broodscale Combo", "min_score": 6, "cards": {
        "Basking Broodscale": 3, "Sadistic Glee": 2, "Shambling Ghast": 1, "Tamiyo's Safekeeping": 2,
        "Nadier's Nightblade": 2, "Deadly Dispute": 1, "Khalni Garden": 1}},
    {"name": "Walls", "min_score": 6, "cards": {
        "Axebane Guardian": 2, "Overgrown Battlement": 2, "Saruli Caretaker": 2, "Wall of Roots": 1,
        "Tuktuk Rubblefort": 2, "Valakut Invoker": 2, "Weather the Storm": 1}},
    {"name": "Sacrifice", "min_score": 6, "cards": {
        "Carrion Feeder": 2, "Nested Shambler": 2, "Bloodthrone Vampire": 2, "Village Rites": 1,
        "Mortician Beetle": 2, "Infestation Sage": 1}},
    {"name": "Storm", "min_score": 5, "cards": {
        "Seize the Storm": 3, "Glimpse the Impossible": 2, "Manamorphose": 1, "First Day of Class": 1,
        "Reckless Impulse": 1, "Wrenn's Resolve": 1}},
]

COLOR_ORDER = "WUBRG"
COLOR_NAMES = {
    "": "Colorless", "W": "Mono-White", "U": "Mono-Blue", "B": "Mono-Black", "R": "Mono-Red",
    "G": "Mono-Green", "WU": "Azorius", "UB": "Dimir", "BR": "Rakdos", "RG": "Gruul", "WG": "Selesnya",
    "WB": "Orzhov", "UR": "Izzet", "BG": "Golgari", "WR": "Boros", "UG": "Simic", "WUB": "Esper",
    "UBR": "Grixis", "BRG": "Jund", "WRG": "Naya", "WUG": "Bant", "WBG": "Abzan", "WUR": "Jeskai",
    "UBG": "Sultai", "WBR": "Mardu", "URG": "Temur",
}


def classify(mainboard: dict[str, int]) -> str:
    best_name, best_score = "Other", 0
    for arch in ARCHETYPES:
        score = sum(w for card, w in arch["cards"].items() if card in mainboard)
        if score >= arch["min_score"] and score > best_score:
            best_name, best_score = arch["name"], score
    return best_name


def deck_colors(mainboard: dict[str, int], card_colors: dict[str, list[str]],
                card_is_land: dict[str, bool]) -> str:
    """WUBRG string of the colors of nonland mainboard cards (e.g. 'UB')."""
    found: set[str] = set()
    for card in mainboard:
        if not card_is_land.get(card, False):
            found.update(card_colors.get(card, []))
    return "".join(c for c in COLOR_ORDER if c in found)
