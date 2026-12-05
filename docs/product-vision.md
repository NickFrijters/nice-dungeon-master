# Nice Dungeon Master: how we want to use it

Notes from the owner interview (2026-11-15). This is the plan for what the fork should become.

## Who and where
- Played in person: the owner plus a few friends, and sometimes their son, who is learning English.
- Runs on one Windows PC, with a TV or second screen for the table.
- Only the owner types. Everyone else talks and the owner relays it.
- A session lasts about an hour.
- Pain points: starting is too complicated, and display and sound can be flaky.

## Front door: a web app Main Menu
You start the web app through Claude (for example with `/dm:dnd`). From that moment on, the web app has all the controls; you don't go back to the Claude chat during play. The Main Menu offers:
- Start a new campaign or load an existing one
- Manage characters
- Manage settings

Claude keeps running as the DM behind the app. The app sends your choices and actions to Claude, and Claude sends back narration and state. The existing autorun mode already works this way: the display collects player input in a queue and Claude waits for it between turns. That is the starting point for the new design.

## Settings (from day one)
| Setting | Options | Effect |
|---|---|---|
| Flavour and detail | low / medium / high | Caps each DM step at 100 / 250 / 500 words |
| Combat | none / low / medium / high | How many combat encounters and situations occur. Low is very little, high is murder-hobo with almost no roleplay. A published adventure sits at medium |
| Explain in Dutch | on / off | Adds a short, simple Dutch summary under the full English text. English is never shortened or replaced |
| Ruleset | 2014 / 2024 | Per campaign |
| Narration audio | on / off | Spoken narration |

## Characters
Each character has an **Experience** option:
- **New**: simple choices and clear explanations
- **Experienced**: full character options and summarized explanations

## Two screen states
A running adventure is either **Roleplay** or **Combat**. The screen switches automatically when Claude starts or ends combat.

### Roleplay layout
- **Left:** summary info panels
  - Characters: name, race, class, HP, XP
  - All NPCs in the current setting
  - All factions
  - All quests
- **Center:** the narration text
- **Right:** always-visible images of the current situation (scene, setting, active monsters or characters)
- Always visible: party strip, current location and time, active quest or goal
- NPC dialogue is shown as a portrait with a speech bubble

### Combat layout
- **Dominant:** the battle map
  - Published maps are used when an adventure provides them. Otherwise Claude generates a simple, hand-drawn-looking grid from the scene description.
  - The grid has numbered columns and rows, so players can say exactly where to move.
  - Tokens can be moved by dragging on screen or by telling Claude.
- **Around the map:** initiative order bar, party and enemy HP, narration of the action, and the dice roll display

## Open questions
- Menu actions (load campaign, change settings, manage characters) must reach Claude through the input queue. We need to decide which of these the app handles itself and which it passes to Claude.
- Exact visual design of the two layouts (colors, sizes, how the left panels collapse).
- Whether Experience is set per character only, or can also apply to the whole session.

## Manual additions done by Nick in this .md file, read this as "next things" or the backlog.
## -- if I make changes here, always automatically include in the next commit.
## -- remove items from this list once they are built
- INTERFACE: Screenshot all interfaces and look for graphical inconsistencies or things that don't look nice - fix them (interview me where you think that's necessary).
- ADDITION: In-adventure time of day tracking, this should also actually influence the adventure
- IMAGES: These should all be replaced with self-made icons (made by you, Claude) instead of the current png's
- IMAGES: A portrait for every player character too (NPC portraits are built).

Found in the playtest of 5 December 2026 (version 2.64.0):
- SETUP: Pulling the latest code does not update the installed plugin that `/dm:dnd` runs, so you can end up playing an old version. Make updating part of the sync, or have the start screen warn "this is an older version".
- SETUP: Starting `/dm:dnd` with a newer version left the old screen running next to the new one, and the old one kept answering. The launcher must stop every old screen and check the version afterwards.
- COMBAT: After loading a game saved mid-fight, the screen opens on combat with no buttons and no explanation. Always show whose turn it is ("Kobold 1's turn, the DM is playing it").
- COMBAT: After loading, the DM gave a recap and then waited for the player, although it was an enemy's turn. Enemy turns should play without the player having to type something.
- COMBAT: When several NPCs have their turn after each other, the DM prepares all of those turns in advance, so every click on "Continue" plays the next one instantly. (This also fixes most of the slow 11 to 17 second waits per enemy turn.)
- COMBAT: A dying character (0 hit points) gets a "Death save" button on their turn.
- COMBAT: The turn order saved from the last session was wrong (Kobold 3 had already attacked, the screen still showed round 1, Kobold 1, and the DM had to "correct" it). The battle log also stayed empty although attacks happened.
- COMBAT: An NPC fighting on your side (Linan) was on the map and got attacked, but was never in the turn order or in the allies list.
- COMBAT: A character's sheet listed "unconscious" twice, and still said unconscious after he died.
- COMBAT: A level 1 character alone against three kobolds is very deadly. For solo play the DM should tone fights down, or let allies actually help.
- SAVING: After the game was already saved, the next wait handed the DM the same "save & exit" request again, marked as never answered. Once a request is handled it must not come back.

## Status
- **v1 (done):** `/dm:dnd menu` starts the display. The Main Menu lists your campaigns, and clicking Load hands the request to Claude, who loads it and switches the browser to the play screen. "Manage characters" and "Settings" are placeholders.
- **Next:** the settings from the table above, then the Roleplay layout, then Combat.
