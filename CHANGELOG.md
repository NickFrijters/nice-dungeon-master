# Changelog

All notable changes to the D&D 5e DM skill are documented here. The skill follows [semantic versioning](https://semver.org/) — `MAJOR.MINOR.PATCH` where MAJOR breaks an existing campaign or workflow, MINOR adds significant new capability, and PATCH fixes bugs without changing behavior.

The current installed version is recorded in the `VERSION` file at the repo root. Run `/dm:dnd update --check` to compare your local copy against `origin/main`.

Versions before **1.6.0** are reconstructed retroactively from git history; the dates reflect the commit each version is anchored on. Going forward, every release lands in the same commit as a `VERSION` bump and a CHANGELOG entry.

---

## [Unreleased]

## [2.69.0] — 2026-12-05 — combat state after the playtest

### Fixed
- **A loaded fight goes on where it stopped:** loading a game saved mid-fight no longer jumps back to round 1 with the first creature to act and an empty fight log (playtest: Kobold 3 had already attacked, the screen said round 1, Kobold 1). The display's own copy of the fight (round, whose turn, HP, board, fight log) now wins over a board the DM rebuilds from the campaign notes, both when the campaign was still open and after loading another one first. A different fight, or a cleared board, is still taken as pushed; an ally the rebuild adds joins the remembered fight. The DM no longer rebuilds the board on load when the display has it, and a save writes the round, whose turn it is and everyone's HP into `## Active Combat`.
- **The fight log keeps every blow:** `turn.py --next-turn` now moves the turn on only after all HP changes of the same call (`--hp-delta`, `--enemy-hp`, the narration's `--stat-hp`), so a hit is credited to the creature that made it, not the next one. A fight that had lost its log no longer drops the first blow after that.
- **Allies take part:** a friendly NPC on the battle map (Linan) is now always in the Allies list and in the turn order (added at the end of the round when the DM left it out). `--enemy-hp "Linan Swift:8:11"` gives an ally HP (it used to change only enemies), `--hp-delta` works on allies, and a hit on an ally with unknown HP tells the DM so instead of vanishing.
- **Dead is dead:** a character's conditions are listed once whatever their capitals ("unconscious" and "Unconscious" were shown twice), and a dead character is no longer listed as unconscious, dying, stable or prone. A third failed death save (`tracker.py saves ... failure`) marks the character dead on the sheet card, and the tracker waits long enough for the display on Windows.

## [2.68.0] — 2026-12-05 — Our own icons

### Changed
- **Every icon is drawn for this project:** the 33 painted PNG icons inherited from upstream (class marks, dice-roll icons, block badges, sheet section headers, sidebar HP/XP marks, turn-order marks) are replaced by one hand-drawn SVG set in the app's own style: a dark ink body with a gold outline, so each reads as gold line art on the dark theme and as a clear silhouette on the light parchment theme, and stays sharp at any size. Only red is used as an accent (potion, heart, glowing eyes).
- The glow around icons is warm gold instead of the old purple and green, to match.
- The sidebar's HP mark is now a heart instead of a skull.

### Technical
- `scripts/make_icons.py` draws the set (pure standard library) and writes `skills/dnd/display/icons/*.svg`; the d20 logo, app icons and favicon still come from `scripts/make_brand_icons.py`.
- `/icons/*.svg` is served as `image/svg+xml` explicitly, because a Windows registry can map `.svg` to a type a browser will not draw.
- `tests/test_own_icons.py`: only our icons and brand files ship, the SVGs match the generator, every icon the screens name exists, every class has an icon.

## [2.67.0] — 2026-12-05 — startup always runs the newest version

### Fixed
- **Startup always runs the newest version.** Found in the 5 December playtest: an old display kept running next to the new one and kept answering, and pulling new code did not update the game `/dm:dnd` actually runs.
  - The launcher now stops **every** running display before it starts (the last one it started, every display process, also on Windows where Git Bash could not see them, and whatever still listens on port 5001), waits until the port is free, and afterwards asks the display that answers which version it is. If an older one still answers it stops everything and starts again; if that fails it says so plainly. New `display/stop-displays.sh`, also used by `scripts/dev-restart.sh`.
  - A display refuses to start when another one already answers on its port, instead of running beside it.
  - The Main Menu warns **"This is an older version (2.64.0); version 2.67.0 is available"** when a newer version has been published, with what to do, and the version chip turns red. Checked in the background at most every 30 minutes; offline means no warning. `DND_UPDATE_CHECK=off` turns it off.
  - New `scripts/sync.sh` for a computer that plays from a clone: pulls the latest code **and** updates the installed plugin (`claude plugin marketplace update` + `claude plugin update dm@nice-dungeon-master`), then says whether the installed version matches.

## [2.66.0] — 2026-12-05 — Fights a solo character can survive

### Added
- **The DM sizes fights to the party that is really there:** before a planned fight, `xp.py plan` checks it against the player characters, the NPC allies fighting with them and the campaign's difficulty dial, and says OK or TOO HARD with how many of that monster fit (and how many with one more ally). One or two characters count every extra monster turn more heavily (the 5e rule for small parties), and a lone character at levels 1 to 4 gets a fight one step easier than the dial. A lone level 1 character against three kobolds now reads "TOO HARD: up to 1 kobold, 2 with an ally" before the fight starts. The DM trims the fight in the story (fewer foes, the rest hang back, flee or arrive later), never by fudging dice.
- **Monsters play to the dial:** on easy and standard, enemies facing a lone character spread their attacks, run or give up when half of them fall, and at 0 HP turn away, take a captive or loot instead of finishing them off. Only on deadly do they fight to the end.
- **Allies fight for real:** a friendly NPC present at a fight is a combatant: in the turn order and the Allies list, taking a real turn with their own stat block and dice (attack, Help for advantage, shield or drag a fallen character out of reach), and they can be hit and drop. Before a dangerous stretch in solo play the DM offers a fitting NPC companion; the player decides.

## [2.65.1] — 2026-12-05 — Save & exit is asked only once

### Fixed
- **Save & exit no longer comes back:** after the DM had already saved, its next wait handed it the same "save & exit" request again, marked as never answered, so it saved a second time (playtest 5 December). Save & exit and Quit are answered by saving, not by anything on screen, so the wait now checks whether the campaign was saved since (its `state.md`, session log or summary changed) and then treats the request as handled. A request the DM really never saw (a wait that ran in the background) is still handed over once more.

## [2.65.0] — 2026-12-05 — Four options whenever the party decides

### Added
- **Four options whenever the party decides:** every time the scene goes back to the players, the DM offers four short, flavourful actions (three obvious, one less obvious, in a random order). Every screen shows them in the Party Input under **What do you do?**; each character row has buttons **1** to **4** that fill in that row (tap again to take it back), and **5 your own** is still typing your own action. Tapping an option in the list fills it in for every character that has nothing yet. GO still sends the whole party's choices at once, so the DM waits for everybody as before. New narration or GO clears the options; a screen that opens while the party decides shows them too.
- `turn.py --choice "..."` (four times) shows the options; it shuffles them and prints a `TIP:` when it waited for the party without any. New `POST /choices` endpoint. SKILL.md hard rule: four options whenever the party decides.

## [2.64.0] — 2026-12-04 — combat at a glance

### Added
- **Who acts now and who is next:** the initiative bar shows a disc per creature (green party, red enemies), a gold **Now** tag on whoever's turn it is and a **Next** tag on who follows (defeated enemies skipped). Defeated enemies show a skull and **Defeated**; a party member at 0 HP pulses red with **Dying**. HP bars turn amber (party) or dark red (enemies) once someone is bloodied (half HP or less).
- **Turn banner:** when the turn passes, a banner sweeps across the battle map with the name of who acts and what to do ("drag your token, pick an attack or spell, then press GO"; "The DM moves Goblin Boss" on an enemy turn). A new round says **Round 3**; the start of a fight says **Battle!**. Not shown again when a screen is reloaded, and calm with reduced motion.
- **Aiming on the map:** after picking a weapon or spell, a line runs from the attacker to the creature under the pointer with the distance and a verdict: **in range** (green), **long range: disadvantage** or **enemy next to you: disadvantage** (amber), **out of range / out of reach** (red); cover is shown too. Every creature is ringed green, amber or faded before you click. An out-of-range click is refused with a short note ("Drag your token closer first.") instead of sending an impossible attack. Ranges come from the sheet's own note (e.g. `80/320`) or the SRD (bows, thrown weapons, reach weapons, every spell's range, touch = 5 ft); unknown attacks are never blocked. Measured from where the token will stand after a planned move.
- **Area spells:** Fireball, Shatter, Sleep, Web, Hypnotic Pattern and about 40 more show their area under the pointer (a glowing circle for spheres, cones and lines from the caster, Thunderwave's cube next to the caster, Spirit Guardians around them). Creatures caught are ringed (foes red, friends dashed gold, with "2 foes, 1 friend!"), a spot beyond the range is greyed out and refused. Clicking places it: `Casts Fireball at K4 (20-ft radius): catches Goblin 1, Goblin Boss and Dagna (a friend!).`
- **Fight log:** the line under the battle map shows the last hits, heals and who fell, newest first (`Joris → Goblin Boss −12`, `Dagna fells Goblin 3`). The display keeps it from the HP the DM pushes and credits it to whoever's turn it was; saved with the campaign.
- **Victory screen:** when the fight ends, every screen shows **Victory!** (or **Defeat** / **The fight is over** when the party fled or talked their way out) with the rounds, foes defeated, minutes at the table and a card per hero: damage dealt, foes felled, healing, damage taken, and a **Hero of the fight**. Closes with a button, a click outside, or after 30 seconds.

## [2.63.0] — 2026-12-04 — Create a character

### Added
- **Create a character:** a step-by-step screen in the app (Manage characters → **Create a character**, or **+ New character** next to a party): who (name, player, New or Experienced, which party, level), race or species, class, background, ability scores, skills, personality, and a review of the finished sheet. **New** players get short explanations, classes marked "easy start", scores already placed where the class needs them ("Recommended") and skills picked for them; **Experienced** players also get the standard array, point buy and 4d6 rolls, the full class details, and can pick their own spells. The campaign's ruleset decides the rules: 2014 race bonuses, or 2024 species with the background's +2/+1 (or +1/+1/+1) and origin feat.
- The display writes a legal sheet itself (`scripts/character_builder.py`, on top of `character.py`): racial or background increases, HP (average above level 1, Dwarven Toughness), AC from the class's starting armor, saving throws, skills, attacks with the starting weapons, spell save DC, starting kit. It goes to the party and the roster, the Experience setting is saved, and an open game shows the character in the sidebar at once. A `[Menu]: character-created` line tells the DM to finish only what is still open (spells left to the DM, subclass above level 1, Expertise, the Character Pillar).
- **Describe it, the DM builds it:** instead of the steps, type who the character is in a sentence or two; a `[Menu]: character-describe` line asks the DM to build a legal sheet from it.

## [2.62.0] — 2026-12-04 — The voice starts after the first sentence, instant answers on every turn

### Added
- **The voice starts after the first sentence:** with spoken narration on, the text waits for its voice so both start together, and the voice used to be made for the whole block first (a long description kept the table waiting for many seconds after the DM had answered). The display now voices a block in pieces: a short first one that is ready in a second or two, then the rest while it plays. The text keeps pace with the voice as more of it arrives. Stored clips still play at once.
- **Instant answer, details after, on every turn:** when an answer will be longer than about 60 words, the DM first sends one short line that reacts to what the players did (`turn.py ... --more`) and writes the rest while the table reads it; every screen shows "the DM continues..." under that line until the rest arrives. Before, only the start of a fight worked this way. An answer of more than 60 words sent in one go prints a reminder (`TIP:`) for the DM.
- **The DM thinks a little shorter per turn:** the skill asks Claude Code for medium effort (`effort: medium`) while it runs a session, so each answer starts sooner.

## [2.61.0] — 2026-12-04 — ambient sound

### Added
- **Ambient sound that matches the place:** the play screen plays a soft room tone for the scene on screen, made in the browser (no sound files). New sounds: distant bells in temples and towns, a magic shimmer in arcane places, gulls at sea and on the beach, creaking timbers on a ship, an owl at night in the forest, and a slow heartbeat under a fight (chatter, birds, gulls and bells stop in combat). Birds and gulls sing by day, crickets and the owl at dusk and night.
- Rain and thunder are muffled and softer when the party is indoors (inn, dungeon, cave, crypt, castle, temple, sewer).
- The ambient sound drops back while the narrator speaks.
- **Settings → Ambient sound:** Off, Soft, Normal or Loud, the same on every screen. The ♫ button (bottom left) silences only its own screen; when the setting is Off it opens Settings.

### Fixed
- The inn was never heard or named: the display starts on "inn" as a default, so a story that really began in an inn never counted as a scene change. The inn now counts once the narration clearly describes it, and until then no place name ("The Inn") is shown.
- The ambient sound did not start if sound was off at the first click and switched on later (only a reload helped).
- The fire's crackle made a fresh three seconds of noise several times a second; the noise is now made once and reused (less CPU on the TV).

## [2.60.0] — 2026-12-04 — read-along text

### Added
- **Read-along:** while the narrator reads aloud, the part being read lights up. New **Read-along** setting (Settings > Language and sound, every screen): **Sentence by sentence** (default: the whole passage is on screen when the voice starts, a little dimmed, and the sentence being read lights up; read sentences return to full colour), **Word by word** (the same per word), **Typewriter + sentence** (the text types in the voice's tempo as before, and the sentence being read lights up) or **Off**. Works for live narration and for a block replayed with ▶. The position is worked out from the length of the voice clip (letters plus the pauses at full stops and commas), so sentences stay in step; single words can be a fraction early or late. The text keeps following the voice down the page unless a reader scrolled away. Drawn with the browser's highlight feature, so the story text itself is never changed; a browser without it shows the text as before.

### Fixed
- Finishing a block no longer drops its last line when the text did not end with a newline (the cursor line was removed instead of only losing its cursor).

## [2.59.0] — 2026-12-04 — end-of-session summary

### Added
- **End-of-session summary page:** at the end of an evening (`/dm:dnd end`, or Save & exit in the browser) the DM writes a page for the table: what happened, moments to remember, loose ends and a teaser for next time. Who got XP (and for what) comes from the award ledger and the party's level and XP from the sheets, so those are never guessed. One self-contained page per session in the campaign's `summaries/` folder (`scripts/session_summary.py`). The Main Menu shows a **Last session** button on each campaign that has one, and the page is at `/summary/<campaign>` for every device on the network, with **Share link**, **Save as file** (one HTML file to send to the friends) and **Print / PDF**.

## [2.58.0] — 2026-12-04 — NPC portraits, the display keeps the numbers, prepared fights

### Added
- **NPC portraits:** every NPC in the "Here now" panel and in a speech block has a portrait: the DM's picture when the NPC has an `image` (library id or file in the campaign images folder), otherwise initials on a colour made from the name, with a ring for how they feel about the party (green friendly, red hostile, gold neutral). Click a portrait to see it large, for an important conversation.
- **The display keeps the numbers:** `turn.py --hp-delta "Kobold 1:-3"` changes HP by an amount for PCs and enemies (stops at 0 and at the maximum, prints `HP Kobold 1 4/7`), and `turn.py --next-turn` moves to the next creature in the order (round + 1 on a wrap, defeated enemies skipped, prints `TURN Goblin 2 (round 2)`). The DM no longer does initiative or HP arithmetic in combat.
- **Prepared fights:** `turn.py --stage-combat '<board JSON>'` prepares the next fight's board while the party is still in the story (nothing shows); `turn.py --start-combat "Dagna,Goblin 1,Milo"` shows it with the initiative order in one call, instead of drawing the board when the first blow lands.

## [2.57.0] — 2026-11-24 — start screen, status line, 3D dice, effects, night map

### Added
- **Start screen:** a status strip at the top of the Main Menu with a self-check in plain words (Dungeon Master connected or not, with what to do; voice ready, off or not working; version), and one big **Start evening / Continue** button for the active (or latest) campaign. The old duplicate "No Dungeon Master" notice is gone.
- **One "what is happening now" line** on the play screen, the same everywhere: "The DM is thinking... 6 s", "Waiting for Milo's roll", "Press Continue: next, Kobold 1 attacks", "Turn: Dagna" in combat. After 25 s of waiting it offers **Nudge the DM**, which wakes the DM's wait with a `[Table]` line, or says honestly that the DM is not listening and what to do in the DM window.
- **3D dice:** every roll on screen makes a die tumble across the screen with wooden clacks and land on the natural number (gold glow on a 20, red on a 1, "total" under it when it differs). Not shown when the tab is hidden or the system asks for reduced motion; the clacks follow the sound-effects setting.
- **Combat effects:** a token that is hit shakes and flashes, and tokens glide to their new square instead of jumping (damage numbers already floated up).
- **Day and night on the battle map:** the DM's time of day (night, dusk, dawn) darkens the map, and fires light a warm ring around themselves.

## [2.56.1] — 2026-11-24 — battle map floors

### Fixed
- The battle map looked as if it had no floor: the town ground was big grey dots on a dark base (a pegboard), the default dungeon ground was a flat dark gradient, and the yellow movement-range tint covered everything in beige. The town is now cobblestone paving, the dungeon default is flagstones, and the range tint is much lighter, so the ground stays visible.

## [2.56.0] — 2026-11-23 — one-click combat actions, allies

### Added
- One-click actions in combat: the active player's attacks and spells (cantrips dashed) are buttons at the top of the right column ("Dagna's turn: pick an action"). Click one, then click the target on the map or in the list; the sentence (with cover) lands in that player's Party Input as before. The sheet route still works.
- Allies: friendly NPCs in a fight (Linan Swift next to Milo) now show in the initiative bar and in an **Allies** list with HP. The DM gives them in `--combat` as `allies`, and any friendly token that is not a player shows up even without it. The side list scrollbar is visible when the list is longer than the window.

## [2.55.4] — 2026-11-23 — End fight button, typing watchdog

### Added / Fixed
- A combat screen could linger after the story had moved on (the DM forgot to clear it). Players now have an **End fight** button on the combat screen (two clicks, so it cannot happen by accident); it clears the board and tells the DM with a `[Table]: ...` line. For the DM, `turn.py --end-combat` clears the board in the same call as the last beat, and the rules say to do so.
- Text that stopped half way through a word: if the typewriter stalls for 6 seconds for no reason (not paused for a page, a voice or a hidden tab), the rest of the text now appears at once, so text is never left half written.

## [2.55.3] — 2026-11-23 — one chip per condition

### Fixed
- A condition could show twice on a party card ("Unconscious" twice), when it was added again in a different spelling. One chip per condition now, on the card and when a condition is added.

## [2.55.2] — 2026-11-23 — menu vs story state, lost rolls

### Fixed (found by the user's own test, with real leftover state)
- Opening the address bar, or pressing Continue, put you in a play screen nobody was answering while the DM was waiting at the Main Menu. The story log is kept on disk, so a display that was restarted with the menu (or sent back to it with Save & exit) still counted last session's story as "the DM is in the story". The story only counts as live once the DM has put text on screen in this run since the last visit to the menu; until then `/` shows the menu and Continue sends a normal Load to the DM.
- A roll the DM had stopped waiting for (its wait for the death save timed out after 120 s) was lost, so the DM never answered. Such a roll now reaches the DM as an input line `[Roll]: <name> rolls ...`, and the DM rules say to treat it as the answer.

## [2.55.1] — 2026-11-23 — third playtest fixes

### Fixed (third live playtest)
- The header no longer shows "The Inn" as a place before the DM names one.
- Party cards show the speed unit ("30 ft" / "9 m"); a bare "30" never said which.
- In combat the Continue button sits beside the story strip instead of on the map's bottom row.
- "DM answered in N s" after a roll now adds the DM's time before the dice request (it showed 0.0 s), and asking for a roll counts as the DM's first answer.
- Loading from the Main Menu: the display already restores party, place, time, NPCs, quests, factions and the board, so the DM rules now say to skip those pushes and only send the recap (a playtest spent 21 s on them).

## [2.55.0] — 2026-11-23 — readable screens, board patch

### Added
- Board changes without resending the board: `turn.py --enemy-hp "Kobold 1:3:5" --move "Sylvar Bladfluisteraar:D7" --remove-token "Kobold 2"`. The DM rules now say the board must match the words (a playtest showed "hits Kobold 1 for 2" with Kobold 1 still at 5/5 and Sylvar still in place), and that the opening line of a fight goes out before the board is built (that wait was 16 to 19 s on a blank screen).

### Fixed / easier to read (visual playtest with a real DM and a browser)
- What the table just sent stays visible under the story while the DM works, and after Continue the same progress indicator shows (before, only faint dots).
- The top fade dimmed the first lines of the story although nothing had scrolled; the fade is now short.
- Party cards, quests and factions were 7 to 10 px at 35 to 60% brightness; bigger and brighter. The hover text on a square is bigger. The corner clock in combat is readable.
- The "Kokoro TTS ready / Retry" row under every block is hidden while idle.
- The character sheet showed speed as "9 M FT".
- In combat the story strip no longer asks for Continue after one line while Party Input is open (it keeps room for three lines), and the corner clock is readable.

## [2.54.4] — 2026-11-23 — one-call combat turns, resistance

### Added
- `turn.py --combat '{...}' --turn-order '{...}'` push the battle board in the same call as the turn (one call per combat turn instead of two), and `--resist half|double` applies resistance or vulnerability to rolled damage (swarms).

## [2.54.3] — 2026-11-23 — live playtest fixes

### Fixed (live playtest with a real DM session and a browser)
- A turn order sent as `{name, init}` objects showed `[object Object]` in the initiative bar. Names and objects both work now.
- Under the battle map a long recap stopped after a few letters ("press Continue") and only its last line was visible, because most of the strip was reserved space. The pause now counts the text on the page, the strip keeps the newest line above an open Party Input, and Party Input folds away after GO in combat.
- "DM answered in N s" counted the time a player spent on the dice panel; it now restarts when the roll comes in.
- Loading a campaign in the middle of a fight cost about 26 s (the DM ran `--help` twice to learn the flags). The load procedure now spells out the exact turn-order and board formats and says to push them in one call.

## [2.54.2] — 2026-11-23 — header place, punctuation, latency badge

### Fixed
- The header names the real place (the party map's label, or the battle map's title) instead of a keyword guess like "The Inn".
- Players can type `! ( ) ; & { }` again; only `[ ]` (could fake system lines like `[Continue]:`) and `$ \` \\ | < >` are still removed.
- "DM answered in N s" disappears when a new action is sent and returns with the new time.

## [2.54.1] — 2026-11-23 — playtest fixes

### Fixed (found by playtesting in a real browser)
- DM text sent without a trailing newline (`turn.py --narrate "..."`, `printf | send.py`) never appeared on screen. `send.py` now always ends a block with a newline.
- On a tall screen the text paused after its first line ("press Continue") although nothing had scrolled yet.
- `--turn-current` / `--turn-round` wiped the saved turn order, so reloading the page mid-fight showed the roleplay screen instead of the battle map. The pointer now moves inside the saved order.
- Enemy tokens read "K11" / "K22"; now "K1" / "K2".
- The beat-by-beat Continue and the text-page Continue no longer show at the same time; the text page goes first.

## [2.54.0] — 2026-11-23 — beat by beat

### Added
- Beat by beat: when several things happen at once (an encounter starting, a round of monster attacks, a fall), the DM now shows one step, then a pulsing **Continue** button (or Enter) appears. The next step only comes after you press it. `turn.py --pause "Next: ..."` shows the button; pressing it queues a `[Continue]` line for the DM. The turn tracker says "press Continue to see what happens next". This also keeps each DM answer short, which helps the 5-second goal.

## [2.53.5] — 2026-11-22 — roll notice closes when the DM moves on

### Fixed
- A "Waiting on <character>" roll notice no longer stays on screen after the DM has moved on. When the DM narrates more than a few seconds after asking for a roll, that roll has been dealt with (rolled on screen, typed in, or rolled by the DM), so its notice closes. A request sent together with the narration stays open.

## [2.53.4] — 2026-11-22 — dice panel works again

### Fixed
- Rolling on the screen was impossible: the dice pad lived in a drawer of the old Editorial look, which has been hidden for good since only Vellum remains. When the DM asked a player for a roll, the game waited forever with nothing to roll with. A DM-requested roll now opens the dice pad as a panel in the middle of the screen, set up for that character and roll; it closes by itself after the roll was sent. A Dice button in Party Input opens it by hand, and it has a close button.
- While the DM waits for a roll, the progress line says so ("the DM is waiting for Milo Hearthglow's roll, use the dice panel") instead of "waiting for the DM", and the "Waiting on" notice no longer covers the open panel. A new request also clears a leftover "request cancelled" line.

## [2.53.3] — 2026-11-22 — menu follows the DM into the story

### Fixed
- Main Menu could stay on screen after the DM had loaded the campaign. The story page sent every visit back to the menu until a Load went through the menu itself, so when the DM opened the campaign another way (a re-sent load, or a load typed in the DM's window) the browser kept bouncing back. Once the DM has opened the active campaign and its story is on screen, the story page now stays, Continue goes straight to it, and the menu shows "The Dungeon Master has opened <campaign>. The story is waiting." with a Go to the story button.
- The campaign list is redrawn only when it changed. Rebuilding every button every 2.5 seconds could swallow a click that landed just as the old button was replaced.

## [2.53.2] — 2026-11-22 — menu progress at the top

### Changed
- Main Menu: the progress line and pills (opening a campaign, creating one, saving) are at the top of the page, right under the title, instead of at the very bottom where they were easy to miss.

## [2.53.1] — 2026-11-22 — opening no longer erased on load

### Fixed
- Loading a campaign could leave "Waiting for the Dungeon Master" on screen for good although the DM had answered. The DM clears the screen and then sends its opening; the page wiped the screen 370 ms after a clear (after a fade-out), and since the DM became faster its opening arrived within that time and was erased. The screen is now wiped at once and only fades back in.

### Changed
- The location is shown once, at the top of the right pane; the map card no longer repeats it underneath (only the zoomed / whole map hint stays when there is one).

## [2.53.0] — 2026-11-22 — campaign pane left, now pane right

### Changed
- Play screen layout: the left pane is the campaign (characters, factions, quests; the turn order in combat), the right pane is "now": date, day, time of day, season and weather, where the party is, the party map, the NPCs here and the scene pictures. The small clock in the top-right corner moved into the pane (it stays in the corner on narrow screens, where the pane is hidden). The Interface text size covers the right pane too.
- NPCs read better: the name and how they feel about the party on the first line, who they are ("Mother, shield and broken spear") on the line below.

## [2.52.0] — 2026-11-22 — interface text size; story pauses and follows properly

### Added
- Settings: Interface text size, separate from the story's Text size. It makes the character list on the left, Party Input and the combat side lists bigger or smaller (80% to 180%), the same on every screen, and the story moves aside as the list grows.

### Fixed
- The story no longer pauses after a line and a half in a short window. The pause counted the room kept free for Party Input and the progress bar as used up, leaving a "page" of about 60 pixels; it now pauses only when unread text would really scroll out of sight at the top. While paused, the progress line says "press Continue or Enter to read on".
- The story keeps following the typing: its own smooth scrolling used to count as the reader scrolling up, so the text went on typing below the visible area. Only a wheel, touch or key press counts as the reader now, and the follow is instant so the last lines no longer end up behind Party Input.

## [2.51.1] — 2026-11-22 — no lost loads, no blank screens

### Fixed
- A Main Menu Load (or a players' turn) could be lost when the DM's wait ran in the background: the wait took the request and nobody read it, so the story screen stayed empty. Input the wait hands over is now remembered until the DM answers on screen; if it was never answered, the next wait hands it over once more, marked as such. The DM instructions also say never to run the wait in the background.
- An empty party pushed for a campaign that has character files (the DM going by memory, e.g. after an aborted character creation) now shows the characters from the files instead, so a character added in Manage characters is not wiped off the sidebar. The DM instructions say to read the party from disk on every load.

### Added
- The story screen is never blank without a reason: while it is empty it says "Waiting for the Dungeon Master", or, for a campaign without characters, how to start ("type in the Everybody row who you want to play and press GO"). The DM instructions say never to wait silently on an empty screen when a campaign has no characters.

## [2.51.0] — 2026-11-22 — manage characters screen

### Added
- Main Menu: a Manage characters screen. It shows the party of every campaign and the roster (the latest copy of every character), each with race, class, level, HP and AC. View sheet opens the full character sheet in the card. Add to campaign copies a roster character into a campaign's party. Delete asks first and moves the character to "Recently deleted" (a `character-trash` folder), from where it can be restored (to the roster if its campaign is gone, as `-restored` if the name is taken) or deleted for good. Deleting a character from the open campaign also takes it off the sidebar. Changes are only possible from the PC running the display.

## [2.50.0] — 2026-11-22 — delete and restore campaigns

### Added
- Main Menu: delete a campaign. Each campaign has a Delete button that asks first, inside the card. A deleted campaign goes to "Recently deleted" (a `campaign-trash` folder next to `campaigns`), where it can be restored (as `name-restored` if the name is taken again) or deleted for good, which also asks first. Deleting the open campaign closes it. Only campaigns and trash entries that exist can be touched, and only from the PC running the display.

## [2.49.0] — 2026-11-22 — one-call DM turns

### Added
- `turn.py` rolls and resolves in the same call: the DM writes the hit and the miss narration, the script rolls (or, under roll_mode players, asks the player and waits for their roll on the display), decides, rolls damage on a hit (natural 20 doubles the dice, natural 1 misses), sends the dice line and the right narration, and can lower a PC's HP on a hit. An ordinary turn is now one DM tool call instead of two or more; measured end to end in a long session: 10.5 s with two calls, 6.7 s with one.
- A player's roll for a DM request now comes back to the DM with the number (in the request status and as `ROLL Name: 17 (natural 12)` from `send.py --wait`), so no extra step is needed to find it.

## [2.48.0] — 2026-11-22 — faster DM turns

### Fixed
- The DM's scripts now reach the display at 127.0.0.1 instead of "localhost". On Windows "localhost" first tries IPv6 and waited about 2 seconds per request: a narration with stat changes took 4.4 s to send and moving the turn pointer 2.2 s. Now 0.27 s and 0.21 s. A combat turn lost about 9 seconds to this.
- The autorun hand-off no longer gives the DM an empty turn when it catches the queue while the display is still writing it (Windows cannot rename an open file); it tries again. It also checks every 0.1 s instead of 0.3 s and tells the display directly instead of starting an extra Python process, so a GO reaches the DM in about 0.2 to 0.4 s.

### Added
- `turn.py`: one ordinary DM turn in one call and one process: the player's line, dice lines, narration with its stat changes, NPC lines, the micro-save, the turn pointer and optionally the wait for the next input. About 0.4 s for all of it.
- The display times every turn, from the players' GO to the DM's first block and to its narration, shows it in the corner ("DM answered in 4.2 s", green within 5 s), and writes it to `latency.jsonl`; `scripts/latency.py` reports the median and the share within the 5-second target.
- DM instructions: a fast-turn rule aiming for 5 seconds: at most two tool calls per turn (dice, then `turn.py`), no file reads in a normal turn, outcome decided and written straight away.

## [2.47.0] — 2026-11-22 — swarms, webs and grates

### Added
- Swarms (`"swarm": true` on a token) may share a square with another creature, as in 5e, and are drawn smaller in the corner so both stay visible. They still cannot stand in a wall.
- Two terrain kinds found in a live run of the test campaign's Old Tunnel: `web` (difficult terrain, lightly obscured, burns) and `grate` (a locked grate or portcullis: blocks movement, but you can see and shoot through it), each with its own look and hover text.

### Checked
- A live DM turn on a copy of the test campaign, following only the written rules: the Old Tunnel board was built from the campaign notes and the published chapter (single-file stone tunnel, cellar door, webs, the rats' nest, the locked grate), a swarm attack was rolled and narrated in one short line, and a move the DM pushed into the tunnel wall was held in the tunnel. The grid was checked on all 14 settings and on the published maps.

## [2.46.0] — 2026-11-22 — hover info and cover from the map

### Added
- Hovering a square of the battle map says what is there and what it does: "Tree: blocks movement; gives three-quarters cover (+5 AC)", "Mud: difficult terrain", "Fire: it burns...", "Open ground", or who stands there with HP and conditions. A bridge square only talks about the bridge, not the river under it.
- Cover works mechanically: what lies between attacker and target (terrain, or a creature in between) gives half (+2 AC), three-quarters (+5 AC) or total cover. While picking a target the hover shows the cover from the attacker (from their planned square if they move first), and the attack text sent to the DM includes it, e.g. "Attacks Goblin 1 with Longsword, Goblin 1 has three-quarters cover: +5 AC." The DM instructions say to apply it, and to give monsters the same benefits from the map.

## [2.45.0] — 2026-11-22 — monster moves follow the map

### Changed
- Monster moves follow the map: a creature that was already on the board cannot have walked through a wall or more than twice its speed (a Dash) in one push, counting difficult ground double; it stops at the nearest square it could have reached. `fly: true` creatures only stop at walls, and `teleport: true` on a push allows one Misty Step or portal.
- On a published picture, squares the picture does not cover are off-limits: nobody can stand or plan a move there. The DM instructions also say to mark what the picture shows as obstacles (tents, rocks, sky, chasms) as terrain.

## [2.44.0] — 2026-11-22 — battle maps always look like a place

### Added
- A battle map the DM leaves (almost) bare is furnished to fit its setting, so it always looks like a place: trees, bushes and a log in a forest, rock walls, boulders and rubble in a cave, walls, tables, barrels and a hearth in a tavern, buildings, crates and a wagon in a town, a channel with a bridge in a sewer, and so on for all 14 settings. The layout stays the same from push to push, never covers a token, and never walls anyone in (checked on 1500 random maps).
- The setting can also come from where the party's map pin says they are, when the map title says nothing.

### Changed
- Walls look like what they are made of: rough rock in a cave, timber in a tavern or on a ship, tiled roofs in a town.

## [2.43.0] — 2026-11-22 — battle map looks like the place

### Added
- Battle map looks like the place: a setting (`map.biome`) gives the whole mat its ground: stone dungeon, cave, forest grass, grassland, dirt road, swamp, snow, desert, beach, tavern planks, town cobbles, ship deck, temple tiles or sewer. Without one it is guessed from the map title and then from what stands on the map.
- Many more terrain kinds, each with its own look and a movement rule that matches it: blocking (wall, pillar, table, tree, boulder, crate, barrel, statue, cliff, pit, altar, bed, shelf, wagon, tent), difficult (water, deep water, rubble, bush, brush, mud, ice, sand, snowdrift, log) and plain ground (door, stairs, fire, road, rug, bridge; a bridge, door or road over water or a wall makes that square plain). Common names (rock, trees, undergrowth, river, column...) are understood.

### Changed
- Monsters and heroes can never stand inside an obstacle or on another token: such a token is moved to the nearest free square, and a planned move onto one is refused. Walking range and drag distances use the same rules as the pictures.
- The grid is drawn over the ground and all terrain, as a faint dark line with a light edge, so the squares stay visible on snow, in a dark cave and on published maps. The square labels have a dark outline so they read on light ground.
- DM instructions: the battle map must be built from where the party is (a published map when there is one, otherwise the right setting and 6 to 20 terrain pieces from the narration), monsters placed where they could really stand and moved around obstacles, and narration and map must agree.

## [2.42.0] — 2026-11-22 — build your combat turn on the table

### Added
- Combat: build your turn on the table. Dragging a token now PLANS the move: the token stays put (faded), a see-through copy waits on the new square and a moving dashed arrow with the distance joins them on every screen. Nothing reaches the DM until GO; then the tokens move.
- Each planned move becomes fixed text at the start of that character's Party Input row ("Moves from C4 to F5, 15 ft."), which cannot be edited by hand, only taken back with its x. The player types anything extra after it. Dropping the token back on its own square cancels the move.
- Combat: click a weapon or spell on your character sheet, then click the target on the map (or in the HP list): "Attacks Goblin 1 with Longsword." or "Casts Cure Wounds on Joris." is added the same way. A "No target" button, Cancel and Escape are there too. Clicking a feature or an item adds "Uses …" straight away. Picked actions are shared with every screen and go with GO.

## [2.41.1] — 2026-11-16 — roll badge cleans up

### Fixed
- The "Waiting on…" roll badge cleans up after itself. A new roll request for the same character replaces the older unanswered one (no more stacked duplicates), the next turn or the end of combat clears last turn's requests, loading a campaign clears them, and anything left unanswered for ten minutes expires. In combat the badge sits beside the story strip instead of in the middle of the battle map.

## [2.41.0] — 2026-11-16 — combat replaces roleplay; short fast combat narration

### Changed
- Combat now replaces the roleplay screen completely: the story history, picture column, party map, quest strip and the roleplay panels are gone. The tabletop gets the screen, the party cards stay on the left, and only the newest lines of narration sit in a short strip under the map. Ending combat brings the roleplay screen back.
- Combat narration is short and fast: the DM instructions now require 10 to 40 words per turn, narration sent as soon as the dice are rolled, bookkeeping batched, and no recaps or extras. On the screen the text types almost instantly during combat.

### Fixed
- Loading a campaign whose notes say there is no active combat no longer opens the combat screen from a fight the display merely remembered (a combat that was never cleared). The load instructions also say to keep the recap short when a fight is on, so play starts within seconds.

## [2.40.0] — 2026-11-16 — party map with a red pin

### Added
- Roleplay screen: a party map. The DM pins where the party is on a map picture of the area (`push_stats.py --place`), and the right-hand column shows it with a red pin and a label. The pin drops in when the party arrives on a map and slides when it moves on the same map. Big maps can be zoomed in on the party (`view`); tapping the card toggles the whole map. The pin is saved with the campaign, shared with every screen, and hidden during combat. `{}` clears it.

## [2.39.0] — 2026-11-16 — big published maps under the combat grid

### Added
- Combat view: big published maps (a whole dungeon or building on one picture) now work under the grid. The DM gives an `area` (the part of the picture the fight is in, as fractions) and a grid sized to the room; the grid starts on the printed line that fits that area.

### Fixed
- Combat view: the printed-grid measuring was tried on real adventure maps and rebuilt around what they showed. It now measures the whole picture instead of only the area (real grids are faint), does not depend on the DM counting squares exactly, picks the real square size rather than a multiple of it, and tunes the size finely so 30 squares in a row still line up. Painted maps without a printed grid are left alone (the area covers the grid) instead of getting a wrong fit.
- Combat view: a measured fit is only reused for the same picture, area and grid size, so a different fight on the same map is measured again.

## [2.38.1] — 2026-11-16 — map pictures line up by themselves

### Changed
- Combat view: a map picture under the grid now lines itself up. The screen measures the picture's printed grid (square size and margins) the first time it appears and places it, so nobody has to align anything. The Align map button is gone. A picture without a printed grid simply covers the grid, and the DM can still give an exact placement when it knows better.

## [2.38.0] — 2026-11-16 — map pictures under the combat grid

### Added
- Combat view: a published adventure map can now be shown under the battle grid. Give the map an `image` (a library id, alias or file name) and the picture is stretched over the grid, with the grid lines drawn on top and the drawn terrain hidden (it still blocks and slows movement).
- "Align map" button under the mat: drag the picture, nudge it, make it wider, taller, bigger or smaller until its own squares sit on ours. Shift makes the steps bigger. The alignment is saved, shared with every screen, and kept when the DM pushes the board again with the same picture. Reset puts it back to fitting the grid.
- `push_stats.py --combat` finds the picture in the campaign, or copies it in from the shared image library; `image_library.campaign_image()` does the lookup. DM instructions explain how to size the grid to the picture.

## [2.37.1] — 2026-11-16 — combat view playtest fixes

### Fixed
- Combat view: the battle mat now refits the table whenever the window changes size. It used to stay tiny after first load, or spill over the table edge after shrinking.
- Combat view: with many combatants the side lists tighten until everyone fits, so nobody is hidden below the fold.
- Combat view: big monsters (2x2, 3x3) land centred under the pointer when dragged, and need every square they would cover to be free of walls and other tokens.

## [2.37.0] — 2026-11-16 — Tabletop combat screen

### Changed — the Combat screen is now a tabletop

A wooden table with a stone battle mat, drawn terrain (walls, doors, water, rough ground, pillars, tables, fire, pits, stairs), round tokens with an HP bar, conditions and a glowing ring for whoever's turn it is (big monsters take 2 or 3 squares), and initiative cards with HP that grow for the active combatant. The walking range of the active token is shaded (walls block, water and rough ground cost double), dragging shows the distance in feet and whether it is over the speed, damage and healing float up from the token, and hovering a token shows its HP, speed and conditions. Also works in a narrow window.

## [2.36.0] — 2026-11-16 — Phone screen removed

### Removed — the phone screen

The phone controller view is gone from the page, the server and the docs: the Phone button, the character picker, the phone tabs and settings pop-over, and the per-character phone connection. All screens are the same; dice requests and Party Input work on every screen. About 1,400 lines of phone-only code were deleted.

## [2.35.0] — 2026-11-15 — Pages, saved turns, styled pop-ups

### Added — long narration waits for a Continue

When no voice is reading the text and the unread part fills the visible area, typing pauses and a Continue button appears (Enter or Space also work). Pressing it on any screen moves every screen on. With instant typing the text is drawn in slices and stops at each page too.

### Added — the game is saved after every turn (and the question answered)

The display now keeps a per-campaign `display_state.json` (party live values, NPCs, combat board, quests, factions, time, turn order, staged input, queued indicator), written atomically and restored on restart and on campaign load, with no bleed between campaigns. The input queue is appended instead of overwritten, so two quick submits no longer lose one. `scripts/micro_save.py` plus a "Save after every turn" rule give the DM a cheap save after each turn and each player submit. Audit table: `docs/research/persistence-state-audit.md`.

### Changed — DM Help and Save & exit look like the rest of the interface

The DM Help hint block, tracker and toast share the sheet's gold parchment look, and Save & exit uses a styled dialog instead of the browser's own confirm box.

## [2.34.1] — 2026-11-15 — Voice label shows the real engine

### Fixed — the voice label under each narration block

It always said "Pocket TTS", even when Kokoro was speaking. It now names the engine in use.

## [2.34.0] — 2026-11-15 — Kokoro narrator voice

### Changed — a more realistic English narrator voice (Kokoro)

Kokoro-82M (int8) is the default narrator voice when it is installed (`am_adam`); Pocket stays as the fallback. On the test machine it starts in about 1.8 s instead of 5.3 s and uses less memory. Settings has a Narrator voice picker (Adam, Fenrir, Onyx, George) with play buttons. Research and sample clips are in `docs/research/tts-english-voices.md`.

## [2.33.0] — 2026-11-15 — Combat screen

### Added — the Combat screen

While a turn order is running, the screen switches to combat: an initiative bar on top, a lettered and numbered battle map in the middle with tokens you can drag (the DM is told `[Map]: Dagna moved from C4 to E4`), party and enemy HP bars on the right, and the story underneath. The DM pushes the board with `push_stats.py --combat`. Map drawing by Claude from the scene description is a simple grid; published map images are not placed on the grid yet.

## [2.32.0] — 2026-11-15 — Roleplay screen

### Added — the Roleplay screen

A "Here now" panel with the NPCs in the current scene (`push_stats.py --npcs`), a picture column on the right with the newest three scene images (click to enlarge), and the active quest shown in a strip at the top. The party, factions and quests panels were already on the left.

## [2.31.0] — 2026-11-15 — Editorial style removed

### Removed — the Editorial style

Vellum is the only look. About 340 lines of Editorial-only styling, its fonts, the Style choice in Settings and the Editorial option are gone.

## [2.30.0] — 2026-11-15 — Feedback while creating a campaign

### Changed — feedback while a new campaign is being created

After Create campaign (or Import) the menu shows a step tracker (Sent, Creating or Reading, Ready) with a running seconds counter.

## [2.29.0] — 2026-11-15 — A clearer character sheet

### Changed — a clearer character sheet

The sheet pop-up is now a card: boxed HP/AC/Init/Speed tiles, rounded ability-score tiles, much larger text, pill-shaped tabs, and long feature text folded to three lines until you click it.

## [2.28.0] — 2026-11-15 — Recap when opening a campaign from the menu

### Changed — opening a campaign from the Main Menu starts with a recap

The screen no longer replays the old exchanges; the DM opens with a short recap (where the party is, what is at stake, what was happening).

## [2.27.0] — 2026-11-15 — New campaign from the menu, image library, neutral branding

### Added — start a new campaign from the Main Menu

A "New campaign" card lets you create one with Claude or import a published adventure (PDF). The menu hands the request to Claude as `[Menu]: new` / `[Menu]: import`, handled in the `/dm:dnd menu` procedure.

### Added — a persistent image library

`scripts/image_library.py` keeps every campaign image and every downloaded image, so they can be reused in any future campaign or on request.

### Changed — neutral branding

Upstream branding, icons and the design-mockups folder are removed; `NOTICE.md` credits the original project and the licence is kept.

## [2.26.0] — 2026-11-15 — Consequence ledger and drift check

### Added — a consequence ledger, so the world remembers (continuity and persistent memory)

Analysis in `docs/research/persistence-continuity.md`: no store anywhere held "what the party did at this place or to this person", so the inn door broken in session 3 was gone from the DM's context by session 5. New `scripts/consequences.py` keeps a durable, queryable ledger (`consequences.md` in the campaign) of lasting consequences keyed to every place, NPC or faction that should remember them, with the session and the character who caused them. The DM records an entry the moment something lasting happens (micro-save), sweeps for missed ones at every save, and runs `consequences.py scene --place ... --present ...` on entering a place or meeting a named NPC and at load. Commands: `add`, `scene`, `list`, `search`, `stats`; `campaign_search.py` and the autosave checkpoint know the new file.

### Added — a drift check and setting anchors ("aim toward, don't bind")

Analysis in `docs/research/campaign-drift.md`. New `scripts/arc_drift.py` and a `## Setting Anchors` block in `world.md` (tone, themes, places that must feel present, people who matter, "the pull"), written at campaign creation and import and re-read at every load. At every save the DM compares the session with the current chapter or beat and records a verdict (`on-course`, `detour`, `drifting`, `off-arc`) with one steering move; the status level (0 nothing, 1 telegraph, 2 pressure, 3 decide) is read at load. SKILL.md gains "Aim, don't bind": honour a tangent, tie it to the beat, let the world press on, offer the thread, and never force it.

### Changed — the turn tracker also shows "DM has your move"

A new step between Sent and DM is writing, driven by the display noticing that Claude picked the move up off the queue.

## [2.25.0] — 2026-11-15 — Stepped trackers

### Changed — every wait has a stepped tracker

- The turn bar under the story now shows the parts of a turn as chips (**Sent to the DM, DM is writing, Preparing the voice, Narrating**, or three parts without voice), marks finished ones with a tick, and says "step 2 of 4" with the seconds waited. It all turns green when the turn is done.
- **DM Help** shows its own tracker (Reading the scene, Asking the Dungeon Master, Writing the hint) until the hint arrives, fails or times out.
- The **Main Menu** shows steps while a campaign is being opened (Asking the Dungeon Master, Opening the campaign, Loading the party) and while Save & exit is saving.

## [2.24.0] — 2026-11-15 — Compact Party Input

### Changed — a vertically compact Party Input

Slimmer rows (about 25 px instead of 38), tighter spacing and a smaller GO and hint line: the open panel is about a third shorter (208 px instead of 312 px for a party of four plus Everybody), so it covers less of the story.

## [2.23.0] — 2026-11-15 — DM Help and locked sound

### Fixed — DM Help did nothing

On Windows the real file is `claude.CMD`, which Python cannot start by the bare name `claude`, so the hint never began and the button quietly reset. `dm_help.py` now finds the real file, sends the question on stdin and the instructions in a file (a `.CMD` launcher mangles quotes and symbols on the command line), and **always answers on screen**: a hint, "Nothing to add right now", or the reason it failed, with a trace in `dm_help.log` in the runtime folder. A lock left by a killed helper heals after three minutes, a helper that cannot start no longer leaks its lock, and the button says so if no hint arrives instead of resetting silently. `send.py`, `push_stats.py` and `autorun_wait.py` follow `DND_DISPLAY_PORT` for testing.

### Fixed — narration waiting on sound the browser had locked

Browsers keep audio locked until a page has had one click, and the click that used to unlock it lived in the old settings column. A screen nobody had clicked could hold the story text for 25 seconds waiting for audio that never started. Now the voice gives up waiting after 0.6 seconds, releases the text at once, shows "Sound is off until you click once anywhere on this screen", and plays the waiting narration after that click.

## [2.22.0] — 2026-11-15 — Party Input rows, equal screens

### Changed — Party Input is one row per character, and every screen is the same

- **Party Input:** opening the panel shows a text field per character, **Everybody** first. A row with text is marked (green edge and dot), the header badge counts the filled rows, and **GO** sends every filled row to the DM in one batch (`POST /party-input`; Ctrl+Enter in a field is GO too). There are no Stage or Edit buttons any more. Empty rows are ignored; a refused send keeps your text. The DM's input gate and the new-device approval still apply (a gated row is hidden, and GO is refused as a whole rather than half sent). The old stage controls remain for the phone view only.
- **The rows stay in sync between screens:** what is typed on one screen appears in the same rows on the others (the last one to type wins), a screen that has just opened asks the others for what is already typed, and GO on one screen clears all of them.
- **No TV/PC mode.** The TV | PC switch, the one-PC rule and the TV-only layout are gone: every screen looks and works the same, with the cog and Save & exit on all of them. Because every screen can now send and receive, relay messages carry the sending screen's id (a screen ignores its own), and sheets, spell and rule pop-ups, images and sheet tabs mirror both ways without echoing.
- **Every screen speaks:** narration starts by itself on every screen that has Narration audio on, and Play or Stop pressed on one screen is mirrored to the others.

## [2.21.0] — 2026-11-15 — Save and exit

### Added — Save & exit, in the bottom-left menu

- A **Save & exit** button next to the cog and the TV | PC switch (PC only). It asks Claude to save and sends every screen, the TV included, back to the Main Menu. The display keeps running (Quit is what stops it) and the campaign stays the active one, so **Continue** picks it up again.
- Claude handles `[Menu]: save-exit` by running the save procedure and the non-interactive parts of `/dm:dnd end`, with conservative defaults where those would ask a question (the player is in the browser), then returns to the menu wait. The menu shows **Saving…** until Claude's next wait begins, and disables loading meanwhile. Without a connected Dungeon Master, nothing is queued and the screens still go back to the menu.

### Changed — a smoother narration fade at the top

The fade at the top of the story area is now an eased ramp in `vh` instead of one short pixel gradient, so it looks the same and covers a proportional part of the screen on a TV as on a laptop.

## [2.20.0] — 2026-11-15 — Party loads from the campaign

### Fixed — loading a campaign showed only a placeholder "Aldric"

Two things combined. (1) The display's saved party had been overwritten by test data: an upstream test posts a fake "Aldric" to a display it starts, and nothing stopped it from using the real runtime folder. (2) Picking a campaign in the Main Menu relied on Claude to push the characters, and when no Claude session was listening the stale party stayed on screen.

- **The display now loads the party itself.** `/menu/load` reads the campaign's character files (`scripts/party.py`) and puts all its characters, with HP, AC, XP and hit dice, on screen at once; Claude's fuller load merges over them by name. 'Continue' on a campaign that is already open leaves live HP alone, and a campaign without characters no longer keeps the previous party.
- **The menu says when nobody is listening.** `autorun_wait.py` writes a heartbeat (`.dm-heartbeat`) while Claude waits; the Main Menu shows "No Dungeon Master is connected" when it is missing or older than five minutes.
- **Tests can no longer touch real data.** `scripts/run-tests.sh` runs the suite against a throwaway campaign root, runtime folder and voice cache, and a tripwire test fails any plain run that would use the real folder while real campaigns exist.

## [2.19.0] — 2026-11-15 — English voice at 100%

### Changed — English-only voice at normal speed

- The narrator speaks at **100%** again (the 80% stretch stays available through `DND_TTS_SPEED`). Because the clip identity is back to the original, clips stored before the 80% change play again instead of being regenerated.
- **Only English is spoken for now** (`tts.SUPPORTED_LANGUAGES`). Whatever language is asked for maps to English, the voice warm-up loads only the English model, and the Dutch summary block is text only: it no longer has a Play button. The voice server and the cache can still do Dutch; adding "nl" to `SUPPORTED_LANGUAGES` and the button back switches it on.

## [2.18.0] — 2026-11-15 — Dutch is an addition

### Fixed — a campaign with `language: nl` turned the whole game Dutch

The per-campaign language mode (a `language:` flag, a `## Glossary`, and a "hybrid language" style note) made the Dungeon Master narrate everything in Dutch, which clashed with the Settings menu's **Explain in Dutch**. Dutch is now only ever an addition to English:

- All play is English: narration, NPC speech, rules answers, the recap. The "Language?" question at `/dm:dnd new` is gone, and `/dm:dnd load` step 2b now cleans up an old campaign (drops `language:`, replaces a Dutch style note with an English-plus-summary one, ignores the Glossary) instead of switching the session to its language. SKILL.md states the rule and says it wins over anything older in a campaign file.
- Spell, rule and condition pop-ups show the English text, and with Explain in Dutch on a Dutch explanation **underneath** it (when one exists). They used to be replaced by Dutch whenever the campaign said `language: nl`.

## [2.17.0] — 2026-11-15 — TV/PC switch

### Changed — one TV | PC switch, next to the cog

- The TV View / PC View text button is now a **TV | PC switch** beside the settings cog (bottom-left). TV is the default.
- **Only one screen can be the PC.** When a screen switches to PC, every other screen drops to TV by itself (relay message `pc-claim`); a PC screen that reloads claims the role again, so the latest one wins.
- **The TV mirrors typing as it happens**: what is typed in Party Input on the PC (and for which character) appears live on the TV, and clears when it is sent. Only sent while a TV is connected.

## [2.16.0] — 2026-11-15 — Settings menu everywhere

### Changed — all settings live in the Settings menu, reachable from the game

- A small **cog** (bottom-left of the play screen, and the Settings button of the editorial rail) opens the Settings menu over the game; **Done**, the x or Esc closes it. The play screen's own settings column is gone.
- Moved into Settings, under **Display (every screen)**: theme, style, text size, typing speed, sound effects and roll on screen. Narration length is now the Flavour setting, and Auto Narrate is the Narration audio setting.
- **Display settings are global**: stored on the server, seeded into every page, and pushed live to every open screen when changed, so the TV follows the PC at once. They used to be remembered separately by each browser.
- `scripts/dev-restart.sh` runs the display from the working copy on port 5001 (LAN, Main Menu first), replacing whatever display is running.

## [2.15.0] — 2026-11-15 — LAN mode always on

### Changed — LAN mode is always on

- `start-display.sh` now runs in LAN mode by default (`--local` keeps it on this computer; `--lan` is still accepted). It finds the network address with Python, so it works on Windows (it used to find none there), and prints the address to open on the TV.
- The display is no longer a question at `/dm:dnd load` or `/dm:dnd new`: it always starts in LAN mode with autorun on. Only the dice question remains.
- **Because the page and its token are now visible to every device on the network, loading a campaign, changing settings and Quit only answer to the computer running the game** (loopback, or its own network address). Other devices can still open and read the pages, and input from a new device still waits for the DM's approval.

## [2.14.0] — 2026-11-15 — Voice speed 80%

### Changed — the narrator speaks at 80% speed

Narration is slowed to 80% of the model's natural pace, with the pitch unchanged (a plain slowdown would deepen the voice). Pocket TTS has no speed setting, so `local_tts/stretch.py` re-joins short overlapping pieces of each clip (WSOLA) inside the voice server; it adds no noticeable time. The speed is part of the cache identity, so clips stored at the old speed are not replayed. `DND_TTS_SPEED` changes it (0.5 to 1.5).

## [2.13.0] — 2026-11-15 — Voice controls and Dutch summary

### Changed — voice controls, and a Dutch summary you can play

- The voice button is now a clear **Play** (triangle) when idle and **Stop** (square) while the voice is speaking, and goes back to Play when stopped or finished; replaying a stored clip starts almost instantly. Clicking while a clip is still being generated cancels it, and frees any text held back for that voice.
- **Dutch summaries are their own block** (`send.py --dutch`): labelled "Nederlands", with its own Play/Stop and the Dutch voice, and it never starts by itself. It is stored with the session, so it survives a reload. The "Explain in Dutch" setting now tells Claude to send it this way.
- `/tts` and `/tts-cached` take a language (`en`, `nl` or `auto`); clips are cached per language, and clips stored before languages existed still play.

## [2.12.0] — 2026-11-15 — Quit button

### Added — Quit button

The Main Menu has a Quit button. It queues `[Menu]: quit` for Claude (which saves the campaign and stops waiting), then about three seconds later the display exits and asks the local voice server to exit too (`/shutdown` on `pocket_server.py`). Before this, the display and voice kept running in the background after the terminal was closed.

## [2.11.0] — 2026-11-15 — TV/PC display merged

### Added — the owner's TV/PC display work, merged into the fork

The display features that had only existed as patched copies in a local plugin install are now part of the repo, merged (three-way, against upstream 2.7.0) with the Main Menu, Settings and local-voice work:

- **TV View / PC View**: TV View is a no-input mirror (relay) of the PC; clicking PC View on one screen puts the others into TV View. Spell and rule pop-ups opened on the PC open on the TV too.
- **GO mode and the input gate** (`/player-input/go`, `/input-gate`): the DM controls who may enter input and when staged actions fire.
- **Per-block voice status line** (voice, state, progress) with a Retry button, and a **turn progress bar** that runs until both text and voice are done. Text is held until its voice is ready so they start together. Cache badges show whether a block's clip is already stored.
- **Character sheet tabs** and **Dutch explanations** for spells, features, conditions and items (`/srd-lookup` uses `~/.claude/dnd/tools/srd_nl.json` for campaigns with `language: nl`).
- **Flavour images**: `send.py --image ID --caption "..."` and `/img/<file>` from `<campaign>/images/`.
- **Language question** at campaign start (English or Dutch, with the Dutch hybrid rule).

Adapted on the way in: everything that talked to the remote voice (voice menu, quota and API-call wording, model tags, retry-Gemini) now speaks of the local Pocket TTS voice only. `DND_DISPLAY_PORT` runs a second display beside the live one for testing.

## [2.10.2] — 2026-11-15 — Tests stay out of the real folder

### Fixed — tests wrote into the real runtime folder

The display remembers its runtime folder from the moment it is first imported, so when the whole suite ran, the menu, settings and narration tests could write to the real `.runtime` (for example a fake `[Menu]: load alpha-quest` line in a live session's input queue). Those tests now pin the runtime folder to a temporary one and fail if they would touch anything else.

## [2.10.1] — 2026-11-15 — Local Pocket TTS narration

### Fixed — narration uses the local Pocket TTS voice

2.10.0 removed the remote voice but left the browser's built-in voice in its place, which was not the intended replacement. Narration now uses the local Pocket TTS model (Kyutai; English and Dutch, chosen from the text) through `/tts`, with `display/local_tts/` carrying the model server and its client. Clips are cached on disk, the voice is loaded in the background when the display starts (so the first block does not wait ~30 s), and if the local voice is missing the speaker button says "No local voice" rather than switching to another voice. The browser speech code is removed.

## [2.10.0] — 2026-11-15 — Local narration only

### Removed — the remote narration service

Narration audio now uses the browser's own speech synthesis only. The Gemini text-to-speech module (`display/tts.py`), its `/tts` and `/voice` routes, the API-key lookup, the clip cache, the Gemini voice picker and `docs/SKILL-tts.md` are gone. Nothing is configured, billed or sent to a third party by this project. The `tts_voice` session flag is no longer used (existing values in `state.md` are ignored).

## [2.9.0] — 2026-11-15 — Settings page

### Added — Settings page

The Main Menu has a Settings page (`/settings`), saved to `settings.json` in the data root:

- **Flavour and detail** (low / medium / high): caps each DM step at 100 / 250 / 500 words.
- **Combat** (none / low / medium / high): how many fights come up.
- **Explain in Dutch** (on / off): keeps the full English and adds a short, simple Dutch summary.
- **Narration audio** (on / off): default for the play screen's auto-narrate.
- **Ruleset for new campaigns** (2014 / 2024): the default offered by `/dm:dnd new`.
- **Experience** per character (New / Experienced), saved in `<campaign>/experience.json`.

Claude receives these as `[[Table settings - ...]]` lines with every batch of player input (`check_input.py` and `autorun_wait.py`), and `scripts/settings.py directives` prints the same lines for sessions without a display.

## [2.8.0] — 2026-11-15 — Web Main Menu

### Added — web Main Menu

`/dm:dnd` with nothing after it now starts the display with `--menu` and waits. The browser opens on a Main Menu that lists your campaigns; clicking Load sends `[Menu]: load <name>` to Claude through the existing input queue. Manage characters and Settings are placeholders. See `docs/product-vision.md`.

### Fixed — python3 on Windows

`start-display.sh`, `verify_tail.sh` and the autosave hook no longer need a working `python3`; they use `python3`, `python` or `py`, whichever runs. Backup folders no longer show in the menu.

### Changed

This fork's marketplace is named `nice-dungeon-master` (install with `dm@nice-dungeon-master`).

## [2.7.0] — 2026-11-08 — Timed effects on in-game time, rests and rolls that follow the rules, 2024 backgrounds and level-up choices, and short replies that survive every script

Twenty changes in one release, so an existing install updates once and receives
all of them. Each defect below was reproduced against this repo before it was
fixed, and each fix carries a test that fails with the defect put back.

### Fixed — a short rest deleted an eight-hour spell, and a long rest woke the dying

**Timed effects ran on the wall clock, and both rests wiped them.** `tracker.py`
started minute and hour effects with `started_at=time.time()`, so an effect
expired after that many real hours whatever happened in the fiction, and the
rest procedures ran `tracker.py clear`, which set every entity's effects to an
empty list. Together: a one-hour short rest deleted an eight-hour Mage Armor
outright, while an in-game eight-hour rest expired nothing, because eight hours
had not passed at the table.

Durations are now counted in in-game minutes. They move when a turn ticks (a
round is six seconds), when `tracker.py effect advance <time>` runs, and when
`calendar.py advance` or `calendar.py rest` moves the date — so a journey or a
rest runs effects down by exactly the time it took. `tracker.py rest
short|long` does the same for a campaign without a calendar. **Neither rest
wipes anything.** An existing `tracker.json` keeps the remaining time each
effect showed at the moment of the update, and only in-game time moves it from
then on.

`clear` is the end of an encounter again, not part of a rest: it ends
encounter conditions, effects counted in rounds, and concentration no surviving
effect holds, and keeps minute and hour effects, exhaustion and petrification.
`clear --all` also resets death saves, but never a dead character's.

**The long-rest procedure stated three rules wrongly.** It said "restore all HP,
half max Hit Dice (round up)" and then `clear --all`:

- Hit Dice regained are half the character's total **rounded down, minimum 1**
  (2014), or every spent die (2024). Rounding up gave a level-1 or odd-level
  character an extra die every night.
- A character at 0 HP gains **nothing** from a long rest; RAW they need at least
  1 HP. "Restore all HP" brought the dying back on a night's sleep.
- `clear --all` wiped exhaustion outright (a long rest removes one level) and
  reset the death saves of a character still lying at 0 HP.

The procedure now gates on life state first, names the correct Hit Dice rule
for each ruleset, lowers exhaustion by one, and ends concentration. Exhaustion
is tracked in levels (`condition add <name> exhausted` adds one; 6 is death),
and the 2024 row of the ruleset table now says death at 6 rather than "max 10".

### Fixed — rolls were labelled and resolved by the wrong rules

- **Every natural 20 was a CRITICAL HIT.** `dice.py` labelled any nat 20
  CRITICAL HIT and any nat 1 FUMBLE, whatever the roll was for — and the display
  flashes its full-screen crit overlay on exactly that text, so a Perception
  check or a saving throw announced a crit to the table. `--vs
  check|save|attack|death` now says what the d20 is for: only an attack crits
  or fumbles, a death save reports regaining 1 HP on a 20 and two failures on a
  1, and a check or save just notes the natural roll. Without `--vs` nothing is
  called a crit. `--dc N` appends PASS / FAIL by arithmetic (for an attack, N
  is the target's AC).
- **`combat.py attack --crit` did nothing.** `resolve_attack` accepted `is_crit`
  and never read it, so an attack on a paralyzed or unconscious creature within
  5 feet rolled ordinary damage. `--crit` now makes any hit a critical hit; a
  natural 1 still misses.
- **Topple saved with the attacker's modifier.** The target's CON save added
  the ATTACKER's ability modifier, and the DC assumed +2 proficiency — so a
  strong attacker made its own target harder to knock down, and a level-5
  fighter's DC was one short. The DC is now 8 + the attacker's ability mod +
  `--prof`; the save is rolled with `--target-con-save` when it is known, and
  otherwise the DC is reported for the DM to roll with the target's own bonus.
- **Two random sources.** `dice.py`, `combat.py`, the dice server and
  `ability-scores.py` used `random` while `dice_player.py` and the display used
  `secrets`. Every game die now comes from `secrets`. (`oracle.py` keeps a
  seedable `random.Random`; its tables are not dice and its tests depend on the
  seed.)

### Fixed — every armor in the dataset added DEX

**`build_srd.py` formatted armor AC from `base` alone, as `AC {base} + DEX`.**
Upstream carries `dex_bonus` and `max_bonus` beside it, and both were ignored,
so the bundled dataset read "Plate Armor — AC 18 + DEX", "Chain Shirt — AC 13 +
DEX" with no cap, and "Shield — AC 2 + DEX" as though a shield replaced armor.
Heavy armor now takes no DEX, medium carries `(max 2)`, and a shield reads
`AC +2`. `data/dnd5e_srd.json` was patched by re-formatting the upstream armor
records with the corrected function: 10 of 13 armor strings change, and every
other field of every record was checked to be unchanged.

### Fixed — importing a Chinese or Japanese module read the whole book at once

**`import_campaign.py` chunked with `text.split()` and rejoined with `" ".join`.**
Chinese and Japanese put no spaces between words, so a 48,000-character Chinese
module counted as one word and came back as one chunk — a single 144 KB read,
the exact thing chunking exists to prevent. And rejoining on a space flattened
every newline in every language, so markdown headings, tables and stat blocks
arrived as one long line, which is the structure the import step finds chapters
by. Chunks are now cut on line boundaries by weight, with a CJK character
counting four, so a chunk is about 4,000 English words or about 6,000 CJK
characters and the chunks reassemble to the source exactly. `--chunk N` is
unchanged.

### Fixed — short replies vanished, and straight quotes curled

- **A one- or two-word reply disappeared in most scripts.** The display's
  chrome filter drops any line of three characters or fewer without
  `[a-zA-Z]{2}`, as escape-code residue. That test is ASCII: 好的, はい。, 不。,
  Да. and Нет — an NPC's whole answer — were dropped while "No." stayed.
  Letters are now counted with `str.isalpha`, and in a script without case one
  letter is already a word (不 is "no"). Escape residue such as `[0m` is still
  dropped.
- **Straight quotes rendered as closing quotes.** IM Fell English draws U+0022
  and U+0027 with the outline of ” and ’, so `"Halt," he said` read as
  ”Halt,” he said. A font face covering only those two code points, mapped to a
  serif already on the machine, now sits ahead of IM Fell in every stack that
  names it. Curly quotes still come from IM Fell, and no font file is shipped.

### Fixed — `graph init` was documented and did not exist (#78 — @qclayssen)

Thanks to **@qclayssen** for spotting this. `SKILL-commands.md` calls
`/dm:dnd graph init` a hard requirement, and says every graph subcommand runs
`campaign_graph.py <subcommand>` — but there was no `init` subcommand, and
argparse rejected it, so the first documented step of the graph flow could not
be taken. `campaign_graph.py init --campaign <name>` now creates the empty
`graph.json`: idempotent on an empty graph, and it refuses to overwrite one
that already holds nodes or edges. Proposing the seed nodes and edges stays a
reviewed step through `add-node` / `add-edge`. The rest of the proposal in #78
is a separate discussion and is not part of this release.

### Added — rules the character script now applies

- **2024 background ability increases.** In SRD 5.2 the increase comes from the
  background: +2 and +1, or +1 to all three, among its three listed abilities.
  `calc --background <acolyte|criminal|sage|soldier> --background-asi
  STR=2,CON=1` (or `+1/+1/+1`) applies it and prints base / background / final.
  An unknown background, an ability it does not list, or a shape the rules do
  not allow exits non-zero; a missing choice is reported as still to assign.
- **Armor Class.** `calc --armor <srd-armor-index> [--shield]
  [--fighting-style defense]` computes AC from the corrected armor records, with
  Unarmored Defense for a barbarian (CON) or monk (WIS, not with a shield), the
  heavy-armor Strength requirement and the Stealth note.
- **Hit Dice and long rests.** `hitdie` spends dice on a short rest (roll + CON
  mod, never below 0 in 2014 or 1 in 2024, HP capped at max) and refuses a
  character at 0 HP or with none left. `rest long` reports what the rest
  restores and gives nothing to a character at 0 HP.
- **The choices a level owes.** `levelup` printed HP and proficiency only, so a
  fighter reaching 6 had no ASI prompted and a warlock reaching 2 no
  invocations. It now lists the Ability Score Improvement (Epic Boon at 19 in
  2024), the subclass level by class and ruleset, Eldritch Invocations learned,
  the 2014 Pact Boon, the Fighting Style (and the Champion's additional style),
  and the retroactive HP when the CON modifier rose. Invocations follow the SRD
  Warlock table: the 5e-database Levels file lists one more at levels 4 and 6,
  which would owe a warlock an invocation the rules do not grant.
- **Invocations, pact boons and fighting styles in the dataset.** 32
  invocations, 3 pact boons and 14 fighting styles from the SRD, added as
  `class_options`; bundled dataset 1,467 → 1,516 records, so an existing install
  gets them on update without a rebuild. `lookup.py invocation <name>` (also
  `fighting-style`, `pact-boon`) prints one, and `levelup` names the options
  available at the new level.

### Added — modifiers an effect grants

`tracker.py effect start ... --mod +1d4 --on attack,save` records what an
effect does to rolls — Bless's +1d4, Bane's -1d4. `status` shows it, and
`dice.py --effects <name> -c <campaign>` and `combat.py attack --effects <name>`
roll it into the result, so a Bless the tracker holds is added rather than
remembered. The modifier ends with its effect.

### Added — table guidance

- When combat starts: flirting, sparring, a figure of speech or a spell on a
  friendly creature does not roll initiative, and a creature already down is
  not a combatant.
- Call for a check only when failure would change the scene, and open each turn
  on what changed.
- A style request made mid-session is written to `## DM Style Notes` at once,
  replacing an earlier note it contradicts — and the section now exists in the
  `state.md` template, which the load procedure already read from.
- An out-of-character question is answered in the language it was asked; level
  and XP come from the record; damage and loot are checked against the sheet
  before they are applied, especially after a context compaction.
- **One word per game term.** A table playing in another language settles one
  translation for each game term and records it in the new `## Glossary` section
  of `state.md`, read at load, so a condition or a faction does not drift
  between two words that read as two different things.

### Added — narration clips are cached

Every press of a block's play button called Gemini, so replaying a line, or a
second player pressing play on the same block, paid for the same audio again.
Clips are now cached on disk, keyed by a hash of the voice, the model and the
text, bounded at 64 MB by default (`DND_TTS_CACHE_MB`; `0` turns it off) with
the least-recently-played clips evicted first. `tts.py --test` always calls
the API, so it still checks the key.

### Fixed — the browser voice reads a block in the language it is written in

The free fallback chose its voice from the page's declared language first, and
the display page always declares English, so a Japanese or Russian block went
to an English voice that reads it as silence or noise. The block's own script
now comes first where it names a language: kana is Japanese, hangul Korean, Han
Chinese, and Thai, Greek and Hebrew are read directly; a script several
languages share (Cyrillic, Arabic) takes the browser's own language in that
script, else the script's most common one. Latin text leaves the existing order
alone.

### Added — the name registry hears an echo, in every script

- `name_registry.py check` warns when a proposed name's first name, titles
  stripped, matches a player character's — "Lady Willa Torne" beside a PC named
  "Willa Finch" passed as unique, and left two people at the table answering to
  "Willa". `name_registry.py clashes` lists every existing case.
- The session-log prose scan matched `[A-Z][a-z]+`, so "Élodie Marchand",
  "Søren Halvik" and "Дмитрий Орлов" were invisible to it. Words are now Unicode
  letters tested for case, and Chinese, Japanese and Korean names — which have
  no capitals — are found by the honorific that follows them (田中さん,
  李明先生, 민수씨). An unspaced Chinese run is never cut into a guessed name.

## [2.6.0] — 2026-10-09 — Narration audio without an API key, racial bonuses that are applied rather than remembered, and a rename that works in every script

### Fixed — "apply racial bonuses" was a request to the model, with nothing behind it

**`character.py calc` had no `--race` parameter at all.** Step 4 of character
creation told the DM to apply racial bonuses and then run `calc` to derive the
secondary stats, but `calc` never saw the race, so it could not apply the bonus
and could not check the step had happened. The bonus was an instruction to the
model, and the model is the one part of the toolchain with no way to be
verified. A Dwarf and an Elf built from the same array came out with the same
Constitution and nothing could notice.

`calc --race dwarf --subrace hill-dwarf` now applies the bonuses itself and
prints base / race / final, with the secondary stats derived from the boosted
scores — so HP follows a Dwarf's Constitution without anyone remembering to
redo the arithmetic. **An unknown race exits non-zero rather than applying
nothing**, because a typo that silently applied no bonus is the failure being
closed. Half-Elf's "+1 to two abilities of your choice" cannot be held in a
table, so it is reported as still-to-assign instead of dropped. Calling `calc`
without `--race` behaves exactly as before, and step 4 of the creation flow now
names the flag instead of asking for the arithmetic.

### Added — races and subraces in the SRD dataset

- **The dataset had no race data of any kind**, so there was nothing for the
  creation flow to consult even in principle: it carried spells, equipment,
  magic items, conditions, monsters and class features. `build_srd.py` now
  fetches `5e-SRD-Races.json` and `5e-SRD-Subraces.json`, and each record
  carries its ability bonuses flattened to a `{STAT: n}` map rather than
  upstream's nested shape — so `lookup.py race dwarf` prints the same numbers
  the calculator applies. 9 races and 4 subraces; bundled dataset 1,454 →
  1,467 records, so an existing install gets them on update without a rebuild.
- `lookup.py` takes `race` / `races` / `ancestry` and `subrace` / `subraces`,
  and a race entry carries its traits, speed, size, age, languages and
  subraces alongside the bonuses.
- The bonus table in `character.py` is a second copy of upstream data, which is
  a drift risk, so `tests/test_racial_bonuses.py` reconciles it against the
  bundled dataset record by record.

### Fixed — renaming an NPC did nothing in four of our scripts

**`/dm:dnd npc rename` was a no-op for any name written without word
delimiters.** `_whole_word_pattern` anchored with `\b`, which is the right
guard for a Latin name (it stops "Sera" matching inside "Seraphim") and an
impossible condition for a Chinese, Japanese, Korean or Thai one: Python's
`\w` counts Han, Kana, Hangul and Thai as word characters, and those scripts
put no space between a word and the text around it, so the lookbehind can
never be satisfied. Measured — the anchored pattern replaced the name in en,
fr, de, ru, uk and el and in **none** of zh, ja, ko, th.

The failure was silent and worse than an error: the rename resolved, reported
success, and left the session log, `world.md`, `state.md` and `npcs.md` all
still carrying the old name, leaving a campaign inconsistent with itself
rather than unchanged.

Korean shows this is not simply about spacing. Korean does space its words, so
the leading anchor holds, but its particles attach to the noun with no space,
so the trailing one fails; each edge is now decided independently. A
one-character name keeps both anchors, because a single Han character is a
morpheme rather than a name — 王 occurs inside 王國 ("kingdom") — and
over-matching would rewrite the player's transcript, which is not recoverable,
while under-matching leaves a stale name, which is. Latin, Cyrillic and Greek
behaviour is unchanged, asserted directly so the guard that stops "Ann"
matching inside "announce" cannot be lost while chasing this. New shared
module `scripts/script_ranges.py`.

### Fixed — the scene background was decided by what a character carried

- **`lantern` and `cleric` were temple keywords.** Every other word in that
  list names a place or a fixture of one — a nave, an altar, incense. Those
  two named a thing a character *carries* and a thing a character *is*, so
  they scored wherever the party went: three mentions of a lantern in a room
  with no other keyword present rendered the room as THE TEMPLE, and so did a
  cleric walking down a road. Both removed; `prayer` is kept as the weakest
  survivor, since it at least describes an act performed at the place.
- **Keyword scoring counted substrings, not words.** Scores came from
  `window.count(kw)`, so the arcane keyword `ward` matched inside "deputy
  warden" and a prison fight scored as arcane — along with "wardrobe",
  "forward" and "steward". Scoring is now whole-word, through the same module
  as the rename above, so a campaign that overrides a scene's keywords in
  Chinese or Japanese still scores.
- **One stray keyword could move the background.** The scene was a bare
  `max()` over keyword counts with no threshold, so a single hit took the room
  and two plausible scenes traded the background on a one-point edge. A
  challenger must now beat the scene on screen by 2, and the incumbent carries
  a bonus of 1 so it can defend itself after its own keywords scroll out of
  the window — the usual case for a long scene, since a fight in a crypt stops
  saying "crypt" after the first line. The constants were measured against
  this repo's own keyword lists: a genuine arrival at a city narrated over
  three chunks scores 4 and incidental night words at sea score 2, so a bar of
  3 admits the transition and blocks the noise.

### Narration audio without an API key (#80 — @valeriopalazzo-beep)

Thanks to **@valeriopalazzo-beep** for spotting that narration audio was a paid
feature by accident, and for the fix. With no Gemini key configured, `/tts`
answers 503 and the per-block play button put the text "TTS 503" on itself for
three seconds and gave up. There was no second path — `speechSynthesis` did not
appear anywhere in the repo — so an install without a key simply had no voice.

The play button now falls back to the browser's own speech synthesis — no key,
no account, no cost. It is not necessarily offline: the voice picker prefers
neural voices, and in Chrome and Edge the best ones are synthesized on the
browser vendor's servers rather than on the machine. Nothing is sent to us or
to Gemini, and nothing has to be configured, but a reader who needs audio to
stay on the device should pick a local voice in their OS speech settings. A
503 means no key exists, so the server is not
asked again for the rest of the session; any other failure (429, a bad gateway,
a dropped connection) falls back for that block alone and tries the server
again on the next one. Stop cancels whichever voice is speaking. When a Gemini
key *is* configured nothing changes: the server path is still preferred, and
the fallback only runs when it cannot answer.

Two changes to the contributed version:

- **No locale is pinned.** The voice is chosen from the page's declared
  language, then the browser's accept-language chain, then English, then any
  installed voice — a voice in the wrong accent still beats silence. The
  submitted version preferred `it-IT`, which is right for its author's table
  and would have read Italian over everyone else's narration.
- **The chunker splits CJK.** Long speech is broken into ~220-character
  utterances to stay under Chrome's roughly fifteen-second cut-off on a single
  utterance. The terminator set now includes `。！？` and the Arabic and
  Armenian full stops alongside `.!?`, and an unpunctuated run longer than the
  cap is split on length. Japanese and Chinese prose contains none of the Latin
  terminators, so it previously came back as one oversized chunk and hit the
  exact cut-off the chunking exists to avoid.

`tests/test_tts_fallback.py` drives the real sliced source through node rather
than asserting the functions exist: both call sites, the 503-versus-transient
distinction, Stop cancelling the browser voice, voice preference order, and the
chunker across Latin, Japanese, Chinese, unpunctuated and empty input.

## [2.5.0] — 2026-09-16 — Creature defenses, narration badges, and an XP ledger

Six fixes in one release, so an existing install updates once and receives all
of them. Creatures now carry their resistances and immunities into play.
Narration blocks are marked with a scene badge. XP awards are recorded and can
be reconciled against a character sheet. A dice result no longer cuts off the
sentence you were reading, and the reading column grows with the text size
instead of narrowing.

Several of these existed in the source already and had never reached a player.
Where that is the case the entry says so, and the commit history has the full
account.

### Added

- **Creature defenses.** Damage resistances, immunities, vulnerabilities and
  condition immunities were in the SRD all along and were dropped by the
  monster normaliser, so nothing could display them and the DM had no record to
  consult. They now survive the build and appear in the creature block —
  immunities on 136 of 334 creatures, condition immunities on 92, resistances
  on 70, vulnerabilities on 15. `data/dnd5e_srd.json` is rebuilt, since this
  repo ships the dataset rather than generating it per install; the rebuild was
  checked to be additive, with no creature added, removed, or otherwise
  changed. Nothing applies these to damage automatically — the DM reads and
  adjudicates, as before. (#70)
- **An XP award ledger.** An award left no trace except a number on a sheet, so
  an award that never happened was invisible until a player noticed weeks later
  that their total had not moved. `<campaign>/xp-ledger.jsonl` records each
  one, and `xp.py check --campaign <name>` reconciles it against the sheets,
  exiting non-zero when a sheet holds less than the ledger recorded. It detects
  gaps; it does not fill them. (#73)

### Fixed — features that existed and never ran

- **Narration block badges.** A keyword table, a function that built the image,
  and a CSS class — with nothing calling the function and no style rule for the
  class. Nobody had ever seen a badge. Now wired and styled, and no longer
  dependent on English: block KIND (NPC, dice, tutor) is badged with no word
  list at all, so that path works in every language, and the semantic word
  table can be replaced at runtime via `window.DND_BLOCK_BADGES` without
  editing the display. (#72)
- **A block arriving mid-narration no longer dumps the paragraph.** An NPC
  line, dice result or tutor note used to snap the rest of the prose to its end
  so it could land underneath — the reveal thrown away to deliver the thing
  that usually explains the sentence being read. Blocks are held until the
  typewriter drains, with a re-arming check so continuing narration is not cut
  mid-paragraph, and an 8-second valve so a stalled reveal can never swallow a
  dice roll the table is waiting on. A replay is never deferred. (#69)
- **Text Size scaled the type but not the column.** `#text-content` held a
  fixed 820px measure while the control multiplies the font up to 2.0, so the
  largest setting gave roughly half the words per line — a narrow ribbon,
  handed to the person who chose it because the text was hard to read. The
  measure now scales with the same variable, clamped against the viewport. At
  scale 1 nothing changes.

  Measured across window widths, in characters per line:

  | viewport | 1.0 | 1.4 | 2.0 |
  |---|---|---|---|
  | 1440px | 82 | 62 | 44 |
  | 1920px | 82 | 82 | 67 |
  | 2560px | 82 | 82 | 82 |

  The measure is fully preserved where there is room for it, and on a 1440px
  window there is not: the sidebar and settings gutters reserve 570px between
  them, so the column cannot exceed 870px however large the setting goes.
  Collapsing either column gives the space back. Making it hold at 1440px means
  the gutters shrinking with the scale, which is a layout change rather than a
  one-line one. (#71)

### Changed

- **The "not in the dataset" link is no longer a guess.** It slugified a name
  and constructed a URL that nothing checked, so a name not matching the target
  site's convention dead-ended, and an unknown category degraded to a bare slug
  at the site root. Constructed links now point at an SRD reference verified
  per category against a control, and it is the same SRD content without the
  ads. A supplemental record still links to the page it was fetched from,
  because that is where non-SRD content lives. A category with no verified
  mapping now produces no link at all rather than a broken one. (#74)

### Internal

- 198 tests, up from 166. Block deferral is driven through node against the
  real template rather than asserted from source, because "the function
  exists" is exactly what was true of the badge code that had never run.
- Two wiring bugs were caught during the work and are worth recording: the
  badge override first read a global the server does not set, and the `xp.py
  check` subcommand was first registered after `parse_args()` had already run,
  so it died with "invalid choice" while its implementation sat there complete.
  Both now have tests that fail if the wiring breaks again.


## [2.4.0] — 2026-07-24 — GM-side discipline: never play the player's side, table dials

- **New Standard 14 — Never Play the Player's Side.** SKILL.md gains a hard constraint separating the DM's authority from the player's: never speak a PC's dialogue, narrate their private thoughts, or decide their actions; adjudicate each *declared* action on its own terms and let it resolve — call for the check or say in-fiction why it fails — rather than skipping it, quietly swapping it, or narrating past it to a preset outcome; and treat the party as exactly the named player characters, never inventing a companion into the party or putting words in a real player's mouth to move a scene along. Faster or weaker models drift into acting for the player without an explicit rule; this is that rule.
- **Table Dials — optional per-campaign tuning.** Three neutral-by-default settings in `state.md → ## Session Flags` let a table tune the DM's instincts without touching the Standards. `difficulty` (`easy` / `standard` / `hard` / `deadly`) scales lethality and how hard failure bites — stakes only, since Standard 7 still governs rolls. `spotlight` (`dm_led` / `balanced` / `player_led`) sets how much the DM drives versus follows. `pacing` (`adventure` / `mixed` / `downtime`) sets pressure versus room for character scenes. An unset dial changes nothing; a set dial is honored every turn like `## DM Style Notes`.
- **Narration hygiene.** Standard 4 now states plainly that narration is prose for the table, never a document — no markdown headings or bulleted lists inside the fiction (that structure belongs in the campaign files), so a stray `##` no longer leaks into what the player reads, opening scenes included.
- **Inspiration backstop.** Standard 12 gains a hard mechanical trigger alongside the judgment calls: a natural 20 on any d20 test (or a natural 20 to stabilize on a death save) awards Inspiration on the spot, unless the character already holds it (it doesn't stack). The most common failure is a DM who means to reward bold play and forgets; anchoring the reward to a table-visible natural 20 makes sure the signal actually lands.
- **Keep the world clock honest.** The world-time guidance in SKILL-scripts.md now states that the clock is continuity, not decoration: narrate consistently with the last pushed time, advance it deliberately by how much an action costs, and never let it drift or silently reset. If the clock and the fiction disagree, reconcile it with a fresh `--world-time` push — including *backward* to the correct time, which undoes nothing since timed effects run on their own tracker durations, independent of the wall clock.
- **Rules lookup no longer dead-ends on a typo.** `lookup.py` gains a `suggest()` near-miss pass: when an exact/substring lookup misses, it fuzzy-matches the query against real SRD names and offers the closest ones (`poisonned` → Poisoned, `fireballl` → Fireball, `gobblin` → Goblin). The CLI prints a `Did you mean: …?` line; the display's SRD modal renders the misses as tappable chips that re-run the lookup on the chosen name. Suggestions honor the category when one is given and search across all categories otherwise, so a mistyped condition can't surface a spell of the same name. Zero LLM calls — it reads only the bundled dataset.
- **Describe-it character creation.** `/dm:dnd character new` now opens with a build-path choice: the deliberate `Step by step` flow, or a new `Describe it` path where the player says who the character is in a sentence or two and the DM assembles a legal, level-appropriate 5e sheet from it — class (and subclass, at the right level for the ruleset), species/race, background, ability priorities, granted proficiencies, starting kit, and a derived Character Pillar. The prose is validated against 5e legality before anything is shown (legal class/species/background, a legal ability method, ruleset-correct ASI source, proficiencies the build actually grants, level-available spells/features), the derived sheet is presented for a single confirm-or-adjust pass, and then it converges into the same name-check, `character.py calc`, equipment, write, and roster steps the guided flow uses. Model-driven; no new scripts or infra.
- **Pinned Facts — the memory the DM always keeps.** A new `## Pinned Facts` section in `state.md`, read at every `/dm:dnd load` alongside `## DM Style Notes` and kept hot all session. It holds the small, stable set of soft facts a table never wants forgotten — a promise made, a dead sibling's name, a house rule, a running joke, a detail the player flagged as mattering — the things that don't belong in Live State Flags because they don't shift turn-to-turn. New command `/dm:dnd pin` adds, lists, and removes them (and picks up an in-scene "remember this"), and they're deliberately never rewritten wholesale at save the way Live State Flags are. This extends the existing continuity model rather than adding a parallel one: the running account of *what happened* still lives in `session-log.md` / `## Recent Events` / `## Continuity Archive` (via `/dm:dnd recap`); Pinned Facts is the separate, intentionally short list of what to always carry.
- **Typed party disposition in the relationship graph.** `campaign_graph.py` gains `set-disposition --to <npc-or-faction> --level <allied|friendly|neutral|suspicious|hostile>` — the party's stance toward an NPC (a `disposition` edge) or a faction (a `standing` edge) on the same normalized five-point scale the display's faction panel already uses. Edges run from a shared, auto-created `party` node; setting a new stance closes the prior one at that session (so the arc stays queryable with `--at-session`) and only the current stance surfaces in `scene-context`, which now renders the level inline (`The Party --[disposition:suspicious]--> Aldric`). The `/dm:dnd save` relationship sweep now proposes these alongside NPC↔NPC edges, keeping the graph, the pushed display `standing`, and the `## Live State Flags` NPC-disposition lines telling one story. New `/dm:dnd graph set-disposition` command doc; covered by tests.
- **Display: "New ↓" pill when you've scrolled up.** The reading column already stopped auto-scrolling once the reader scrolled up to re-read something — but fresh narration then landed silently below the fold. A small "New ↓" pill now appears at the bottom of the reading column whenever new text arrives while you're scrolled up; tap it (or scroll back down) to jump to the newest line and resume follow. Theme-aware, and it retires itself the moment you catch up.
- **Display: tappable conditions.** The condition pills on each character card are now tappable — tap Poisoned, Prone, Exhaustion, etc. to pull that condition's rule text in the SRD modal, the same lookup the character sheet's spells and features already use. A name with a suffix like "Exhaustion (2)" resolves to the base condition. Quick rules reference without leaving the table view.
- **Display: the settings column no longer overlaps the narration, and folds away.** On narrower viewports the reading column's right padding wasn't enough and long prose lines ran under the right-hand settings column (Sound Effects / Narration / Type Speed / Theme / Style / etc.). The column now reserves guaranteed right clearance (`max(340px, 18vw)`), and a new `Hide ▶ / ◀ Settings` toggle at the top of it collapses the column (mirroring the left character sidebar's toggle) so the narration reclaims the space. The choice persists per browser.
- **Import hardening — oversized-chapter warning + a firmer arc-advance rule.** Two guards against a large imported module drifting off its own rails. `corpus_check.py` now flags any `source/<id>.md` past ~12k words with a suggestion to split it into sub-chapters (the lazy corpus reads a whole chapter on demand, so one giant chapter is the last way an import can still bloat a load), and the import flow acts on the warning before finishing. And the arc-pointer discipline is firmer: advancing the pointer is stated as not-optional, "cleared the current chapter's `outstanding_beats` or moved into the next chapter's situation" is spelled out as *the chapter advanced*, and `/dm:dnd load` now sanity-checks a stale pointer (current chapter looks finished but never advanced) and offers to move it, rather than opening another scene in a done chapter.

## [2.3.0] — 2026-06-27 — Zero-LLM continuity tools: deterministic recap, solo oracles, scene bangs, one-shot graph apply

- **Precomputed session recaps (deterministic, zero-LLM).** A new `scripts/session_recap.py` snapshots party state — HP/temp/level/hit dice/death saves/conditions/concentration/exhaustion/inspiration/spell slots — to JSON and diffs two snapshots into a plain-English change line (*"Aldric: took 18 damage (30→12 HP); gained Poisoned; spent 2 level 1 slots."*). It reads the character-sheet markdown and merges live `tracker.json` conditions/concentration, computing the change set from data rather than asking the model to reconstruct it — recaps are the single thing an LLM is most likely to hallucinate (wrong HP, dropped facts). Wired as **`/dm:dnd recap snapshot`** (take at `/dm:dnd end`) and **`/dm:dnd recap diff`** (inject the line at `/dm:dnd load`).
- **Solo/improv oracles as rollable tools.** A new `scripts/oracle.py` ports a Mythic-style **chaos factor** (1–9, persisted in `state.md → ## Session Flags`), an Ironsworn-shaped **yes/no** oracle (likelihood + chaos modifier → verdict with `-and`/`-but` shades + d100), a Mythic **Random Event Focus** (d100 direction labels), and **scene-meaning** word pairs. Rolls are stdlib-random and seedable for reproducibility; no Claude API call. Exposed as **`/dm:dnd oracle chaos|ask|event|scene`**. These give the table a transparent dice backbone for improvised play instead of leaving every beat to model whim.
- **Open scenes with a bang (new DM standard).** SKILL.md Standard 13 directs the DM to open every scene *transition* with a hard question that forces an immediate choice — an NPC naming a price to accept or refuse now, a door slamming with the wrong footsteps behind it — instead of dead-air "what do you do?". Scoped to transitions (chapter break, new location, time skip, post-rest); continuation scenes mid-flow are exempt so pacing isn't churned. Faction moves logged under Standard 11 are the suggested raw material.
- **One-shot deterministic graph apply.** `campaign_graph.py extract --deterministic` gains `--apply` (with `--min-confidence` and `--no-auto-nodes`): it runs the zero-LLM verb-table extractor and writes proposals at/above the confidence threshold straight into `graph.json`, deduped and **idempotent** (re-running adds nothing). This makes a hands-off relationship sweep possible at `/dm:dnd save` without the two-step write-then-review-file dance; the interactive `extract-apply --review` path is unchanged for human-in-the-loop use. The apply logic is now shared between both paths.

## [2.2.2] — 2026-06-22 — Display input fixes — reading column clears PARTY INPUT, honest send-failure

- **Display: the PARTY INPUT box no longer covers the bottom of the narration.** The fixed input panel grows when it expands (or the editorial drawer opens, or the mobile keyboard raises the viewport). The reading column now reserves bottom space equal to the panel's live on-screen footprint via a `ResizeObserver`, so the last lines of narration always clear it.
- **Display: a failed player-input submit now says so.** If the browser→server POST fails after retries, the Stage button shows "Send failed — tap to retry" (the typed text and its `localStorage` cache are preserved, so a tap re-sends) instead of silently resetting to "Stage" — which previously read as "submitted but not acknowledged."

## [2.2.1] — 2026-06-18 — Multi-column PDF import (chapter segmentation fix)

- **Imported PDFs no longer collapse into one chapter.** Most published modules are two-column, and the extractor used `pdftotext -layout`, which preserves physical layout and **interleaves the columns** — scrambling reading order (keyed encounters came out 1, 2, 4, 3…) and burying section headers mid-line. Handed that, the import had nothing clean to segment on and lumped the whole book into a single chapter. PDF extraction now uses **PyMuPDF column-aware ordering**: text blocks are sorted into true reading order (left column then right, with full-width headers acting as band dividers), so section headers and keyed encounters come out clean and in sequence and chapter segmentation works on large modules. Verified on an 82-page, 38k-word anthology that previously collapsed.
- **PyMuPDF is the recommended import dependency** (`pip3 install pymupdf`). It is not a hard requirement: if it is unavailable the extractor falls back to `pdftotext` in **reading-order mode** (no longer `-layout`), which de-columns far better than the old default. Markdown/DOCX/TXT import is unaffected.

## [2.2.0] — 2026-06-18 — Lazy-corpus imports + behind-the-scenes autosave

- **Imported modules now load like dynamic campaigns.** Previously, `/dm:dnd import` distilled a source book into the campaign files and discarded the rest, but the distilled files for a full published adventure were large — and `world.md` (the whole quest/location bank) plus the entire act/chapter arc were read in full at every session load, so big modules pushed sessions toward compaction faster. Imports now keep the full module as a **lazily-loaded reference layer** instead: the act/chapter tree lives in `arc.md`, the quest seeds and adventure nodes in `world-nodes.md`, and the source text split per chapter under `source/<chapter-id>.md` with a `source-index.md`. None of these load at session start. `state.md → ## Campaign Arc` keeps only a lightweight pointer plus the current and next chapter; the DM pulls a chapter's source, nodes, and arc detail on demand — the same way it already reads a single NPC's full entry only when a scene centers on them. A long module now sits in context like a handful of chapters, not a whole book. `scripts/corpus_check.py` validates the layout at import time.
- **Behind-the-scenes autosave keeps continuity ahead of compaction.** A new continuity checkpoint flushes the compaction-resistant anchors — Live State Flags, the campaign graph, the session tail — at scene boundaries and on a turn cadence, so a context compaction never costs more than a turn or two of state. It writes only what `/dm:dnd save` already writes, just continuously, and never changes narration. The in-model micro-save works out of the box; an **opt-in** Stop hook (`scripts/install_autosave_hook.py`) adds a deterministic per-turn snapshot and cadence backstop. Toggle per campaign with **`/dm:dnd autosave on|off`** (default on); applies to every campaign type, not just imports.
- **Backward compatible — nothing to migrate.** Dynamic and sandbox campaigns are unchanged: no `arc.md`/`world-nodes.md`/`source/` is created for them, and their load path is byte-for-byte what it was. Campaigns imported before this release also keep working as-is — the load flow reads the new lazy files only when they exist and otherwise falls through to the previous full-read behavior. Re-importing the original source enables the lazy layer for an older campaign.

## [2.1.4] — 2026-06-06 — On-screen dice roller for no-phones games

- **On-screen dice roller for games without phones.** A fifth **Dice** launcher on the editorial rail slides out a drawer hosting the same `#dice-pad` players use on their phones (reel, die grid, advantage, modifier, label, prescribed-roll prefill) — reused 1:1, costs zero screen space when closed. Under `roll_mode: players`, the DM prescribes a roll via `send.py --dice-request … --wait`; the server now tracks which characters have a live phone bound (`/stream?character=`) and routes the roll there if so, or **auto-opens the on-screen drawer** if the target has no phone. A Settings **"Roll on screen"** toggle forces on-screen rolling regardless. Rolls go through the existing `POST /player-input/dice` (server-authoritative, resolves the request, releases the DM's `--wait`). Editorial-skin only; opt-in.
- **Hardened the v2.1.x preference endpoints.** `/narration-pref` and `/roll-pref` now sit behind the same `_token_ok()` + rate-limit gate as every other write endpoint (they previously accepted any LAN request). `/roll-pref` additionally validates the `character` field with `_char_ok()` — it's templated into a `[[<Char> roll mode: …]]` directive in the DM's prompt, so an unsanitized value was a prompt-injection surface.
- **Editorial NPC dialogue size reduced.** NPC pull-quotes dropped from `1.5em` to `1.2em` (line-height `1.42`) — the previous 1.5× jump over body text was overlarge and overflowed the reading column. Applies across all editorial-family skins.
- **Internal hardening.** Defensive `_prefill` guard + dev `console.warn` around the TV-view dice-routing wrap, and unit tests for `_phone_present()` (routing-presence semantics).

## [2.1.3] — 2026-06-04 — TCC-safe autorun wait

- **Autorun mode no longer breaks under macOS TCC.** The blocking autorun wait was a shell script (`autorun-wait.sh`) whose `echo > .autorun-session` redirect is silently blocked by macOS TCC when the data root lives under `~/Documents` — so autorun/taxi mode failed to drive the turn loop. Replaced with `autorun_wait.py`, a pure-python implementation doing the identical job (session invalidation, `autorun_interval` from `state.md`, waiting-indicator broadcast, 9-minute input-queue poll, `/queue/consumed` POST) using python file I/O, which TCC permits. Output contract is unchanged, so the DM turn loop is identical. The old shell script is retired.

## [2.1.2] — 2026-06-04 — Editorial character-sheet theming

- **Character-sheet modal fully themed for Editorial.** The sheet frame was already editorial, but its inner sections still rendered in Vellum gold on the paper canvas. Section titles and ability modifiers are now vermilion; ability scores, feature names, and feature text are ink (readable, no faint gold); spell/cantrip tags and dividers use subtle ink hairlines. The portrait icon drops its purple drop-shadow, and a 404'd class icon is removed (`onerror`) instead of leaving a broken-image box.

## [2.1.1] — 2026-06-04 — Enforced roll handling + move-received confirmation

- **Roll handling is now explicit and enforced.** The DM no longer silently auto-rolls a player's PC (the bug where it fell back to `dice.py` `[auto]` when the physical-dice server was down). Roll handling is chosen at game start — `/dnd new` and `/dnd load` now ask *"Dice rolls?"* — and stored as `roll_mode` in `state.md → ## Session Flags` (default `players`). SKILL.md hard-wires it: under `players` the DM calls for each PC d20 by name and **waits**, never rolling it for them; under `auto` it rolls PCs openly with full math. Initiative and all NPC/monster rolls stay DM-rolled.
- **Per-player roll override.** A `Rolls` toggle in the phone Settings (shown when the device is bound to a PC) flips that character between *Players* and *Auto-roll*; it POSTs to `/roll-pref` and `check_input.py` surfaces it to the DM as a `[[<Char> roll mode: …]]` directive that overrides the campaign default for that character.
- **"Move received" confirmation on the phone.** When the DM actually picks up the queued action (not just when it's staged), the phone shows a `✓ The DM has your move` toast and the status strip flips to *The DM is narrating…*, then back to *Your move*. Closes the loop the status strip was missing.

## [2.1.0] — 2026-06-04 — Reading text size, narration length, phone turn-flow

- **Reading text size control.** A `Text Size` stepper in Settings (`A−` / `A+`, click the % to reset) scales the reading column via a font-size multiplier — *font size, not page zoom* — so narration stays legible across the room from a Chromecast. Persists per-browser (`localStorage["dnd-text-scale"]`), applied anti-FOUC.
- **Narration length slider.** A `Narration` slider in Settings (250–2500 words) sets the target the DM aims for each turn. The value POSTs to `/narration-pref`; `check_input.py` prepends a `[[Narration length…]]` directive to queued player input so the DM honors it as a hard budget that turn (SKILL.md instructs it). Quick "keep turns short" control for time-pressed tables.
- **Phone turn-flow redesign.** The phone input view now shows a plain status strip — *Your move → Sending… → Sent to the DM* (accent banner) → back — so a player can always tell whether their turn is in. Staging is **one tap** (auto-ready: the action sends immediately). And device approval now defaults to trusting any LAN device (`DND_REQUIRE_APPROVAL=1` restores the approve/deny gate), removing the "Awaiting approval" button-clip and the approval-card overlap on a casual home network.
## [2.0.1] — 2026-06-05 — Doc fixes — README images, /dnd → /dm:dnd command refs

- **README image paths fixed.** Top-level README references to `display/icons/*.png` now correctly point at `skills/dnd/display/icons/*.png` (the restructure in v2.0.0 moved the assets but didn't update the README). The repo page on GitHub now renders the logo and feature-bullet icons correctly.
- **Stale `/dnd` command references swept to `/dm:dnd`.** `SKILL.md`, `SKILL-commands.md`, and `SKILL-scripts.md` had ~148 internal references to the retired `/dnd` slash command (e.g. `/dnd load`, `/dnd save`). The model loads these as its operating playbook; an instruction to "type `/dnd save`" no longer resolves under the plugin. All command references swept to `/dm:dnd`; path references like `~/.claude/dnd/` and `skills/dnd/` are unaffected.
- **`update_skill.py` plugin-mode heuristic narrowed.** The path-substring fallback for `CLAUDE_PLUGIN_ROOT`-less subprocesses now matches `.claude/plugins/` specifically, not any path containing `/plugins/`. Prevents a dev tree with a `plugins` directory in the path from false-positively reporting plugin-managed mode.

## [2.0.0] — 2026-06-04 — Plugin-only · Neural Initiative org · v1→v2 migration

- **Plugin-only distribution.** The standalone skill flavor (`~/.claude/skills/dnd`, `/dnd`) is retired; the skill ships solely as the Claude Code plugin **`dm@neural-initiative`**, invoked as **`/dm:dnd`**. Install with `/plugin marketplace add neuralinitiative/claude-dnd-skill` then `/plugin install dm@neural-initiative`. The v1.x standalone is frozen on a `legacy-1.x` branch (unmaintained). Maintaining both flavors doubled the test matrix and diverged silently; one packaging path is the supported path going forward.
- **Moved to the Neural Initiative org.** The repo lives at `github.com/neuralinitiative/claude-dnd-skill` and the marketplace is named `neural-initiative`. GitHub's permanent redirects keep existing `Bobby-Gray/*` URLs (clones, bookmarks, links) resolving indefinitely — no external breakage. The hosted version at [neuralinitiative.ai](https://neuralinitiative.ai) shares the same branding.
- **One-time v1→v2 migration helper.** `scripts/migrate_v1_to_v2.py` (+ [MIGRATING.md](MIGRATING.md)) detects a legacy standalone install, **carries over device approvals, the display auth token, and TLS certs** from the old in-skill `display/` dir into the update-safe runtime dir (so paired phones stay paired and HTTPS stays trusted), then backs up and retires the old skill so `/dnd` no longer shadows `/dm:dnd`. It is symlink-aware (won't clobber a Stow/dev link), idempotent, and supports `--dry-run` / `--yes` / `--keep-standalone`. **Campaign data is never moved** — it lives at the data root (`~/.claude/dnd` / `$DND_CAMPAIGN_ROOT`), shared identically by both versions, so characters/campaigns/history need no migration.

## [1.13.0] — 2026-06-04 — Editorial (Colossal) display redesign

- **Editorial display skin — a Colossal-inspired alternative to the classic Vellum look.** A new `Editorial` *style* sits beside Vellum (toggle in the display controls / `localStorage["dnd-skin"]`), with **Dark** and **Bold** (light) themes built on a Syne + Newsreader type system. Both the TV display and the phone companion are redesigned: a full-bleed reading column, a full-height party rail (d20 logo, HP, Factions/Quests), a right-edge launcher rail whose **Party Input** and **Settings** open sliding drawers, an icon **Phone Mode** button that jumps straight to the phone view, a phone **character-select** first screen with per-phone Theme/Style, themed character-sheet and SRD modals, and a DM-Help status toast. The classic look is untouched — the skin layers on via a `data-skin="editorial"` axis, so Vellum remains the default and is unchanged.
- **Writable runtime state moved out of the code directory.** Device approvals, TLS certs, auth tokens, the input queue, session state, and logs now live under a dedicated runtime dir (`paths.runtime_dir()` → `<data-root>/.runtime`, override with `DND_RUNTIME_DIR`) instead of inside `display/`. This means **device approvals and TLS certs survive `/plugin update`** (the plugin code dir is refreshed on update, which previously wiped them) and the display no longer depends on its install dir being writable. A shared `display/runtime_paths.py` resolves the location so every reader/writer agrees. Process-management files that are recreated on every launch (`app.pid`, `app.log`, `.cert-server.pid`, `.scheme`) intentionally stay in the code dir, so the `display stop` / `status` commands are unchanged.

- **Guided entry via `AskUserQuestion`.** A bare `/dnd` (no subcommand / ambiguous opener) now opens a structured picker — Load / New / Import / Manage character — instead of relying on the player to recall a subcommand. The campaign picker (`/dnd load` with no name) and the session-setup choice (display / LAN / autorun, at `/dnd load` and `/dnd new`) are likewise `AskUserQuestion` menus rather than typed y/n prompts. The menu is skipped whenever intent is already explicit (a subcommand or named campaign goes straight to its procedure), and free-form input (character concepts, themes, in-scene choices) stays prose. `AskUserQuestion` added to the skill's tool allowlist.

- **Packaged as a Claude Code plugin.** The skill can now be installed via the plugin system (`/plugin marketplace add ethan-piper/claude-dnd-skill` → `/plugin install dm@ethan-piper`) in addition to a manual clone. Structural changes: a `.claude-plugin/plugin.json` + `marketplace.json` manifest; skill files and all bundled assets (`scripts/`, `display/`, `data/`, `templates/`) nested under `skills/dnd/`; every in-skill code path resolved via `paths.py` (`skill_root()`) or `__file__` so it works whether installed as a plugin, a standalone skill, or a dev clone; SKILL-doc script references use `${CLAUDE_SKILL_DIR}`. `update_skill.py` / `/dnd update` is now install-mode aware — plugin installs are directed to `/plugin update`. **Campaign data is unaffected** (it lives under `~/.claude/dnd` / `$DND_CAMPAIGN_ROOT`, separate from the skill code). The plugin is named `dm` and provides the `dnd` skill, so the namespaced command is `/dm:dnd`; the manual standalone install keeps `/dnd`. Migration note in the README for existing standalone users.

- **License formalized as AGPL-3.0-or-later.** Added canonical `LICENSE` file with `Copyright (c) 2026 Neural Initiative LLC` and a `CONTRIBUTING.md` documenting the contribution licensing handshake. The README's prior informal "MIT" footer is replaced with a proper AGPL-3.0-or-later section linking to the LICENSE file. Self-hosting and modification remain explicitly welcome; AGPL protects against closed-source SaaS forks. Contributions made before this change remain available under their original (MIT-as-stated) terms in git history; new contributions are AGPL-3.0-or-later.

## [1.12.1] — 2026-05-31 — Audio-controls legibility fixes (table-test feedback on v1.12.0)

Four small fixes surfaced by table-side testing right after v1.12.0 landed. All in `display/templates/index.html`; no script or data changes.

### `.theme-label` was rendering at browser-default `<span>` size

The new "Dark / Light / Auto" value beside the Theme row was sitting at ~16px while every other label in `#audio-controls` was 7.5px Cinzel. The class was declared on the element but never had a CSS rule — fixed by folding `.theme-label` into the same combined declaration as `.speed-label` and `.narrate-label`. All three now share font, sizing, transitions, and the new pill-button styling described below.

### Click-to-cycle labels now look like buttons

The three stateful labels (Type Speed, Auto Narrate, Theme) all click to cycle through their states but rendered as plain text — the affordance wasn't readable. They now share a pill-button shape: subtle dark inset background, bronze 1px border, 4px corner radius, brighter font color. Active-state ("Auto Narrate: On", "Theme: Light/Auto") gets a stronger pill background so an engaged toggle reads as engaged even when nothing is hovered. Light-mode picks up the inverse — parchment-tinted pills with deep-ink text.

### Default audio-controls opacity bumped from 0.38 → 0.78

The cluster used to fade to barely-visible at rest, then to ~0.85 only when the cursor entered the cluster. Combined with the `rgba(*,0.75)` text alpha that gave ~0.28 effective alpha against the dark backdrop — basically illegible without hover. New defaults: cluster sits at 0.78 at rest, brightens to 1.0 on cluster hover. Individual labels start at brighter `rgba(220,185,100,0.85)` instead of `rgba(180,140,60,0.75)`.

### Per-row hover affordance

The cluster used to brighten as a single block on hover — every row lit up at once. Each `.audio-row` now has its own hover state: subtle background pill (`rgba(180,140,60,0.10)`), brighter label color (`rgba(245,215,130,1)`), and the speed/narrate/theme pills get a brighter border + background. The row currently under the cursor reads as the active click target. The SFX toggle-track (which doesn't have a label, so the pill rule doesn't apply) gets a brighter border on row-hover for the matching affordance.

### Dice-result text contrast bumped

`.dice-result` was `#c8a040` (muted bronze) with a faint `0.3` text-shadow and `0.18` border alpha — readable but easy to lose against dark scenery, called out at the table as "barely visible." Now `#f0d27a` (brighter gold) with a stronger amber glow `rgba(255,210,110,0.55)` plus a deep-ink drop shadow for depth, wrapped in a faint dark plate `rgba(40,28,8,0.35)` and a stronger border alpha `0.4`. Light-mode dice-result picks up a matching deep-ink-on-parchment treatment so the gold pill doesn't look like a dark hole on the cream page.

## [1.12.0] — 2026-05-31 — Light / dark / auto theme picker (vellum mode)

Adds a three-state theme picker to the display companion. Default behavior is unchanged — anyone who doesn't touch the picker continues to see the same dark, atmospheric display the skill has always shipped. The new options ride alongside it:

- **Dark** *(default)* — the existing ornate, atmospheric look.
- **Light** — parchment scroll on dark scenery. The body, vignette, and particle backdrop stay dark for contrast; `#text-content` becomes a cream "page" with deep-ink narration. Easier on the eyes during daylight sessions or on bright laptop screens; keeps the moody frame visible at the edges so the world doesn't lose its register.
- **Auto** — follows the operating system's `prefers-color-scheme`. Switches automatically when the OS toggles light/dark and tracks the change live (no reload).

### Selector placement

Lives as a fourth row in the existing top-right `#audio-controls` cluster, alongside Sound Effects / Type Speed / Auto Narrate. Same dim-at-rest, brighten-on-hover affordance as the other rows. Click to cycle through Dark → Light → Auto → Dark. The label shows the current selection, and the tooltip surfaces the effective resolved theme when in Auto mode (e.g. *"Auto (system: light)"*).

Placement was a deliberate choice — the existing right-side rail is the natural home for display preferences, since the skill doesn't have a free-floating chrome bar at the top of the screen the way some browser-app shells do. If you'd prefer the picker elsewhere (e.g. inside the character `#sidebar` once a campaign is loaded), the row is one stop on the audio-controls flexbox; trivial to move.

### Anti-FOUC

The applied theme persists per-browser in `localStorage["dnd-theme"]`. A small inline `<script>` in `<head>` reads that value and sets the `data-theme` attribute on `<html>` *before* the stylesheet parses — so any explicit Dark or Light choice avoids the dark→light or light→dark flash that would otherwise happen on every page load while the React-free Flask template hydrates. Auto mode leaves the attribute off and lets the `@media (prefers-color-scheme: light)` block in the stylesheet resolve naturally.

### Palette

The vellum palette is carried over directly from the Neural Initiative implementation that landed earlier today, so anyone running both surfaces sees a consistent reading experience:

- **Parchment page:** radial gradient from `rgba(255, 245, 220, 0.96)` at the top center fading to `rgba(238, 224, 188, 0.82)` at the edges.
- **Deep ink narration:** `rgb(40, 28, 14)` with a soft warm-light shadow `rgba(255, 250, 235, 0.6)` to give the type depth on the cream.
- **Bronze accents** for headings, NPC names, table borders, world clock, and UI chrome: `rgb(70, 50, 18)` / `rgb(110, 75, 20)` / `rgba(140, 95, 20, *)`.
- **Block-identity colors preserved** at darker shades: cool player blue `rgb(40, 70, 110)`, DM-tab purple `rgba(100, 55, 160, *)`, NPC bronze `rgba(95, 65, 18, 0.95)`, tutor moss `rgba(200, 230, 200, 0.45)` / `rgb(25, 70, 35)`, tutor-warning amber `rgba(245, 220, 175, 0.55)` / `rgb(110, 60, 15)`.
- **Action buttons** flip to dark plate + cream text in light mode so the affordance stays visually loud against the parchment.
- **Modal panels** (character sheet, SRD lookup) get the same parchment treatment with deep-ink text — the modal backdrop itself stays dark to dim the scenery behind it.

### What's covered

Every narration block type, the input panel, character tabs, all the v1.10.0+ TTS chrome (per-block bar, voice dropdown, auto-narrate label), v1.11.0 phone-mode + full-mode buttons, the dice-pending "Waiting on…" badge, both modal types and their content tables. ~430 lines of CSS overrides plus a small JS module driving the picker.

### What's not covered (yet)

- **Particle backdrop palette.** The `#particles` canvas (embers, dust, sparks, etc.) uses scene-tied accent colors that work fine against the dark scenery the light mode preserves around the parchment page. No palette swap needed for v1; revisit if specific scenes wash out at the edges.
- **Per-campaign override.** Currently global per-browser. The Neural Initiative side supports `localStorage["ni-theme-campaign:<id>"]` overrides; if you want the same in the skill, a `theme_override: light` flag in `state.md → ## Session Flags` is the natural shape and one follow-up away.

## [1.11.0] — 2026-05-31 — Phone-mode switcher + dice-pending badge XSS hardening

Follow-up release on top of the phone companion that landed in #38. Two items: a UX polish surfaced by table-side testing, and one defense-in-depth fix noted during the same session. Both client-side only; no server changes, no new endpoints, no new dependencies.

### Phone-mode switcher on the landing page

Typing `http://<lan-ip>:5001/?view=input&char=<CharacterName>` by hand was real friction the first time you handed a phone to a player. The base URL now carries a small "📱 Phone Mode" button on the right rail (above the existing audio-controls cluster) — click it to drop a character picker populated from the campaign's current player roster (read from the same `stats` payload that already feeds the sidebar and char tabs, so no new server endpoint). Pick a name and the browser navigates to the right `?view=input&char=` URL automatically.

Symmetric "👁 Full Display" button sits bottom-left in input mode for players who want to read recent narration off their own device — strips the `?view` / `?char` query params and jumps back to the base view in one click.

Pure client-side polish; the underlying phone-companion routing from #38 is unchanged. Dim at rest and bright on hover, matching the rest of the auxiliary control aesthetic.

### Dice-pending badge XSS hardening

The "Waiting on Piper, Mira…" badge that appears on the main display while DM-prescribed rolls are outstanding rendered the server's `dice_pending` snapshot via `innerHTML` to support the inline `<span class="dpb-label">` styling on the label string. Server-side validation on `POST /dice-request` strips `` ` ``, `$`, and `\` from the label and character names but leaves `<`, `>`, and `&` intact, which meant an approved phone could inject script into the DM's browser context via either field.

Practical attack surface is small — the X-DND-Token is the existing trust boundary across the codebase and anyone holding it already has substantial privileges — but the fix is one line per sink and worth applying as defense-in-depth. A shared `_escHtml()` helper now wraps both `e.label` and every `e.pending[]` member name before they reach the template literal. The new helper is also used by the mode-switcher dropdown above for symmetry, even though `textContent` would already escape there.

The server side of `POST /dice-request` is unchanged — string escaping at the boundary it pours into innerHTML is the right place for the fix and avoids breaking any caller that does want `<` or `>` literally in a label (rare, but possible).

## [1.10.0] — 2026-05-28 — Narrator TTS + i18n expansion to all 24 Gemini locales

Two additive features in this release, both opt-in. Existing campaigns are unaffected unless you choose to engage with the new capabilities.

### Narrator TTS via Gemini Flash TTS (optional)

Per-block speaker buttons on every `.dm-block` and `.npc-block` in the display companion, paired with a 9-voice dropdown (4 male: Charon, Enceladus, Fenrir, Umbriel; 5 female: Aoede, Gacrux, Kore, Vindemiatrix, Zephyr). Click the speaker to hear the block read aloud through your chosen narrator voice. Synthesis happens server-side via Google's Gemini Flash TTS through your own AI Studio API key — the full setup walkthrough at `docs/SKILL-tts.md` gets you running in about five minutes with a free Google account.

A per-browser **Auto Narrate** toggle in the top-right audio controls (saved to `localStorage`) auto-plays each new narration block on that browser only. Practical use: turn it on for the device casting to your TV and leave it off on player phones, so the audio plays from the main display while the phones stay quiet.

Voice selection is per-campaign — persisted to `state.md → ## Session Flags → tts_voice: <name>`. Switching voices mid-session updates the active marker across every visible block's dropdown simultaneously.

The feature is **off by default** and stays off until you configure an API key. With no key the speaker buttons don't render and the display behaves exactly as it does today. Three layered fail-silent gates back this up: no key → server returns 503 and the button stays inert; invalid voice → silent fallback to the default; upstream API error → button shows a brief diagnostic label for a few seconds, then resets, while text-only narration continues uninterrupted.

Browser-side playback uses AudioContext with manual Int16 → Float32 PCM conversion rather than HTMLAudioElement. iOS WebKit's per-call gesture gating on `<audio>` is hard to work around; AudioContext only needs `ctx.resume()` once per session inside a user gesture, so subsequent plays don't require a fresh gesture. The 2000-character input cap matches the point past which Gemini Flash TTS responses begin to degrade in latency and may truncate; longer DM responses are naturally chunked at block flush.

**Per-browser cost note.** Each player clicking the speaker on the same block triggers a separate Gemini call — there's no server-side caching by content hash. A 4-player table where everyone clicks every block is roughly 4× the per-block cost. Recommended mitigation: use Auto Narrate on the casting TV only, so the TV speaker carries the audio for the table. Setup doc also points at Google's billing-cap controls for users who want a hard ceiling.

Gemini Flash TTS auto-detects the input language from the text content, so the feature works transparently across all 24 supported locales — Chinese, Japanese, Spanish, Hindi, and the rest just synthesize correctly without any language code on the request.

### i18n expansion to all 24 Gemini-supported locales

PR #32's two-language SFX foundation (English + Chinese) is extended to all 24 locales Gemini Flash TTS supports: `ar`, `bn`, `de`, `en`, `es`, `fr`, `hi`, `id`, `it`, `ja`, `ko`, `mr`, `nl`, `pl`, `pt`, `ro`, `ru`, `ta`, `te`, `th`, `tr`, `uk`, `vi`, `zh`. Same dict-of-dicts language-pack structure as #32 — each language contributes trigger phrases per SFX category (impact, sword, arrow, shout, thud, magic, coins, door, low_hum, fire, breath). Latin scripts use word-boundary regex; unspaced scripts (CJK, Thai, Arabic) use literal substring matching.

The `_PRINTABLE` character allowlist and `_CHAR_NAME_RE` regex in `display/dnd-display-app.py` and `display/wrapper.py` widen to accept letters from every script in scope: Latin Extended A/B (`é ñ ö ć ş` etc.), Greek, Cyrillic, Hebrew, Arabic, Devanagari (Hindi/Marathi), Bengali, Tamil, Telugu, Thai, Vietnamese diacritics, Hiragana, Katakana, Hangul, and the existing CJK ranges. Player and NPC names in any of these scripts are now first-class without per-script special casing.

Default behavior is unchanged. The active language list stays `["en"]` (English-only) until explicitly overridden via the new `DND_SFX_LANGUAGES` environment variable (e.g. `export DND_SFX_LANGUAGES=en,zh,es`) or per-campaign via `state.md → ## Session Flags → sfx_languages: en,zh`. Both pre-existing English-only sessions and PR #32's `["en", "zh"]` configurations continue to work without modification.

Translation quality across the 22 new packs is best-effort starter content. Community PRs to refine any individual pack are warmly welcomed — the structure is designed for additive, language-by-language extension with zero code changes needed in the regex compiler.

### README — Other ways to play

The "Using a different LLM?" section additionally mentions `neuralinitiative.ai` as the hosted browser-based sibling project for users who'd rather skip a local install entirely. Matches the existing cross-reference tone — honest about the tradeoffs, optional, no marketing language. Existing `open-tabletop-gm` mention preserved as-is.

## [1.9.0] — 2026-05-22 — Community release: i18n + optional physical dice server (hardened)

Two community contributions landed in this release, both opt-in / additive — existing campaigns are unaffected unless you choose to engage with the new features.

### CJK input + multi-language SFX triggers (#32 — @canxer314)

Thanks to **@canxer314** for genuinely thoughtful i18n work. The `display/audio.py` SFX trigger map is refactored from inline regex patterns into a per-language data structure so future contributors can drop in Japanese, Korean, or any other language pack with minimal friction. A Chinese (`zh`) pack ships with this release. `_PRINTABLE` and `_CHAR_NAME_RE` in `display/dnd-display-app.py` and `display/wrapper.py` are widened to accept CJK Unicode ranges (U+4E00–U+9FFF, U+3400–U+4DBF, U+3000–U+303F, U+FF00–U+FFEF) without weakening the existing shell-injection filter. Backward-compatible by default — `_SFX_LANGUAGES = ['en']` keeps English-only behavior unless explicitly switched.

非常感谢您的贡献!

### Optional physical 3D dice server (#30 — @ethan-piper)

Thanks to **@ethan-piper** for a beautifully atmospheric piece of work. The new `dice-server/` directory adds an opt-in local Flask server + Three.js phone client that turns each player's phone into a tactile 3D dice tray. When the DM rolls for a PC, dice push to that player's phone — they shake or tap to cast, and the result returns to the campaign. NPC/DM rolls auto-resolve server-side. Real polyhedron geometry, brass PBR material with ACES tone mapping, synthesized clatter / thud / chime audio, and a "consecrate" ritual to anchor a player's tab to the table. Existing `dice.py` behavior is preserved when the server isn't running.

### Hardening applied on top of #30

A security-review skill pass on the dice-server PR flagged a handful of items worth tightening before release. None of these are structural changes — the contributor's core design and code are preserved:

- **`dice-server/server.py` default-bind to `127.0.0.1`.** Previously bound `0.0.0.0` unconditionally. Now binds localhost by default; pass `--lan` (or use the bundled launchd plist which sets the flag) to expose to phones on the LAN. Protects against accidental LAN exposure when developing or running the server briefly without thinking about the network.
- **Subresource Integrity (SRI) on the unpkg Three.js import.** `dice-server/dice.html` now uses a `<script type="importmap">` with `integrity` field pinning the SHA-384 hash of `three.module.js@0.160.0`. If unpkg ever serves modified content for that exact version, the browser refuses to execute it. SRI omitted on the Google Fonts CSS link because Google serves UA-varying content (no single hash works); inline comment documents the choice.
- **TTL sweep on the in-memory `rolls` dict.** Entries older than 1 hour are pruned on each `/roll`, `/submit`, `/spec`, and `/result` request. Cheap O(n) sweep; prevents long-running servers from accumulating roll records forever.
- **`scripts/dice.py` opt-in inverted.** Default is now `DND_DICE_PHYSICAL=0` (no server probe, zero added latency for users who didn't install the optional server). Opt-in two ways: set `DND_DICE_PHYSICAL=1`, or have `~/.dnd-dice/` exist (the `install-launchd.sh` script creates this marker automatically). Users who explicitly install the dice server get the physical-roll routing without doing anything else; users who never installed it pay no cost.
- **`SKILL-commands.md` health-probe conditional.** The `/dnd new` step 15 and `/dnd load` step 1 dice-server-check sub-step now short-circuits when neither `~/.dnd-dice/` exists nor `DND_DICE_PHYSICAL=1` is set — no `curl` probe at all for users who haven't installed the optional server.

---

## [1.8.0] — 2026-05-08 — D&D 5e 2024 (SRD 5.2) ruleset support

The skill now supports both **2014 (SRD 5.1)** and **2024 (SRD 5.2)**, declared per campaign on the `state.md` header line. **2014 stays the default** — nothing about an existing campaign changes unless the DM opts in. Routing happens at every `/dnd load` via `paths.campaign_ruleset()`. A backwards-compat migrator handles legacy campaigns with a one-time prompt and a timestamped backup before any write.

### What changed

**Per-campaign ruleset field**

`state.md` header gains `**Ruleset:** 2014` or `**Ruleset:** 2024`. `/dnd new` step 2 prompts at creation time. `/dnd load` reads the field every session and routes lookups, combat, and the procedural docs for character creation and level-up to the matching code path.

- **`paths.campaign_ruleset(name)`** reads the header, returns the declared value or the default (`2014`) for legacy campaigns. Exposed on the CLI as `paths.py campaign-ruleset <campaign>`.
- **`paths.srd_path(ruleset)`** resolves to `data/dnd5e_srd.json` (2014) or `data/dnd5e_srd_2024.json` (2024). Exposed as `paths.py srd-path [2014|2024]`.

**2024 SRD dataset (`data/dnd5e_srd_2024.json`)**

1,424 records pulled from CC-BY-4.0 sources — `5e-bits/5e-database` (`src/2024/en/`) and `foundryvtt/dnd5e` (`packs/_source/spells24/`, `actors24/`, `classfeatures24/`). Build with `python3 scripts/build_srd.py --ruleset 2024` (one-time, ~3 minutes).

- 341 native 2024 spells, 376 native 2024 monsters, 8 weapon mastery properties, 9 species, 24 subspecies, 17 origin / general / fighting-style feats, the 4 SRD 2024 backgrounds, plus equipment, magic items, conditions, and class features.
- Every record carries `_source` (e.g. `foundryvtt-2024`) and `_license` (`CC-BY-4.0`) so any single entry traces back to its origin.
- Foundry token resolvers in `_strip_html` and the actor-item path: `[[expr]]{label}` rolled-display, `@UUID[id]{label}`, `&Reference[id]{label}`, activity-aware lookup tokens, malformed `&Reference[id}` (curly-closer typo from upstream). Output is whole-dataset artifact-clean — bad-substring scan across 10 categories returns zero hits over 1,424 records.

**Weapon mastery in `combat.py`**

The 8 properties — Vex, Topple, Sap, Cleave, Graze, Nick, Push, Slow — wired into `combat.py attack --mastery <property>`. A Fighter applying Sap on a hit gets the disadvantage tracked on the target's next attack without anyone remembering the rule. Standalone `combat.py mastery <prop>` and `combat.py masteries` subcommands surface the canonical mechanical effect for narration.

**Backwards-compat migrator (`scripts/migrate_ruleset.py`)**

Legacy campaigns auto-prompt for migration on the next `/dnd load`.

- **`--check`** is strictly non-mutating. Exit codes: `0` = already migrated, `1` = needs migration, `2` = missing campaign.
- **`--ruleset 2014|2024 --yes`** stamps the field after backing up `state.md` to `state.md.backup-pre-ruleset-<timestamp>`. Idempotent — re-running on a migrated campaign is a clean no-op.
- The default for legacy campaigns is **2014** (they *were* 2014; silently flipping mid-arc would change character math under the players' feet). Explicit migration to 2024 via `--ruleset 2024 --yes` is a separate manual exercise.

**`lookup.py` ruleset-aware routing**

Accepts `--campaign <name>` (auto-routes via `paths.campaign_ruleset`) or `--ruleset 2014|2024` (explicit override). With no flag, defaults to 2014; emits a one-line stderr hint when the 2024 dataset is also present.

**Display companion ruleset badge**

Sidebar `#ruleset-badge` in the world-clock cluster — subdued amber for 2014, gold-accented for 2024. Server reads `paths.campaign_ruleset` on `/stats --set-campaign`; `push_stats.py` exposes `--ruleset` as an explicit override.

**Procedural updates**

- `/dnd new` step 2: ruleset selection question; build dataset on the spot if 2024 is chosen and missing.
- `/dnd load` step 2: `migrate_ruleset.py --check`; one-time prompt for legacy campaigns; renumbered subsequent steps.
- `/dnd character new` and `/dnd level up`: ruleset-aware branching for subclass-at-3, ASI source (race in 2014, background in 2024), and origin feats.

### Mechanic differences applied at the table

| Mechanic | 2014 | 2024 |
|---|---|---|
| Subclass timing | varies by class (1 / 2 / 3) | level 3 across the board |
| ASI source | race | background |
| Origin feat | n/a | granted at level 1 by background |
| Weapon mastery | n/a | 8 properties |
| Exhaustion | 6-level table with varied effects | 1 stack = -2 to all d20 rolls (cumulative); death at level 6 |

Combat resolution, dice, initiative, AC/HP derivation, XP tables, cantrip damage scaling, and rest recovery are identical between editions.

### Known limits

- **No mid-arc auto-rebuild.** Switching an in-progress campaign mid-arc is allowed by the migrator but doesn't recompute character builds.
- **Non-SRD 2024 supplemental content.** Wikidot has no 2024 surface yet; `build_supplemental.py --ruleset 2024` writes a stub file with documented `_meta`. Lookups for non-SRD content in a 2024 campaign degrade to the 2014 entry.
- **No mid-session ruleset switching from the display.** The badge surfaces the campaign's ruleset; there's no UI to flip it from the couch.

### Credit

- [`5e-bits/5e-database`](https://github.com/5e-bits/5e-database) — base SRD surface for both 2014 and 2024.
- [`foundryvtt/dnd5e`](https://github.com/foundryvtt/dnd5e) — extended 2024 packs (`spells24/`, `actors24/`, `classfeatures24/`, etc.). All foundry content is CC-BY-4.0 with provenance preserved per record.

---

## [1.7.5] — 2026-05-01 — Display robustness: send.py + tail persistence + arc pre-emption

Three long-standing reliability bugs land hard fixes in this release. Each one had been tripping live sessions repeatedly; the fixes are structural rather than patch-shaped, with regression tests so they don't come back.

### What changed

**send.py — body-bundling restored, integrity checks added**

The bug: when `--stat-*` flags were combined with a heredoc body (the documented pattern for bundling state changes with narration), `send.py` would dispatch the stat update but silently drop the narration text. Root cause was in the stdin-read decision: `_build_stats_payload(args)` was being treated as a "body-less" signal, so reading stdin was skipped even when a heredoc was attached.

- **Stdin decision rewritten.** Three categories are now distinguished cleanly:
  - Content flags (`--player`/`--npc`/`--dice`/`--tutor`/`--action`) → body required, stdin always read.
  - Truly body-less flags (`--inspiration-*`, `--xp-award`, `--milestone-*`) → stdin never read; safe in chained Bash blocks.
  - Stat flags (`--stat-*`, `--effect-*`) → body OPTIONAL; stdin is read when piped (heredoc), skipped when an interactive TTY (avoids blocking).

- **Pre-flight integrity checks.** Before posting, every payload runs through `_validate_payload(...)`: chunk payloads must have text or an award; multiple content tags (e.g. `--player` + `--npc`) are rejected; stats payloads must carry a list. Validation failures abort with `sys.exit(2)` and a clear stderr line including the offending payload — no more silent drops.

- **HTTP-level receipt verification.** The `_post(...)` helper now logs every send to a per-process `_SEND_LOG` and inspects the response status. Non-2xx responses surface the body excerpt to stderr. Connection refused (display offline) is the only "expected" silent failure.

- **Post-flight self-check.** After all sends, the script tallies failures from `_SEND_LOG`. Display-offline yields one quiet stderr line; any other partial failure yields a `PARTIAL FAILURE` summary and `sys.exit(3)` so the caller can react.

- **Optional `--verify` round-trip.** When set, after sending the script GETs the new `/health` endpoint to confirm the server is processing requests. Mismatches surface clearly. Use during dev/debug.

**dnd-display-app.py — non-destructive tail persistence + atomic writes**

The bug: `session_tail.json` was being silently wiped to `[]` between sessions, so `/dnd load` had no last-scene replay to play back. Replay had only worked once or twice across many sessions.

Root cause traced to a filtering+persistence chain in the tail buffer code. `_load_tail()` cleared the buffer first then re-appended campaign-filtered entries; if every entry filtered out (or the file was empty), the buffer ended up zeroed. The next `_persist_tail()` then wrote `[]` over the file. With dual-path resolution (campaign-side vs legacy fallback), the failure was hard to pin down.

- **`_load_tail` is now non-destructive.** Builds a candidate buffer first, only swaps it in if at least one entry survived filtering. Empty file → buffer left alone. All-filtered → buffer left alone. Corrupt JSON → buffer left alone, error logged.

- **`_persist_tail` skips on empty.** Refuses to overwrite an existing non-empty file with an empty buffer. Logs a stderr warning when it does so. Breaks the "wipe → persist → file lost" chain at the persistence end too.

- **Atomic writes.** `_persist_tail` writes to `<path>.tmp` then `os.replace(...)` — readers (the next `/dnd load`) can never see a partial or zero-byte state.

- **Legacy fallback path removed.** The skill-side `~/.claude/skills/dnd/display/session_tail.json` fallback is gone. Tails only ever land in the campaign-specific path. If `CAMP_FILE` is missing/empty, persist holds the buffer in memory and skips disk — no more silent bleed across campaigns.

- **`/health` endpoint added.** Returns `alive`, `tail_buffer` count, `tail_file_size`, `text_log` count, `campaign`, `clients`. No auth required (no PII). Used by `send.py --verify` and external monitors.

**`/dnd end` tail backstop + `verify_tail.sh` + `write_canonical_tail.py`**

Even with the in-process guards above, `/dnd end` now belt-and-suspenders the tail:

- Before killing the display, `verify_tail.sh <campaign>` checks the on-disk tail is healthy (>50 bytes, parses as a non-empty JSON list, entries have recognizable shape). Exit 0 = healthy; exit 1 = unsafe to rely on.
- If unhealthy, the DM writes a canonical replacement directly to disk via `write_canonical_tail.py` from session context — bypasses the display entirely so the file is good even if the server died unexpectedly. Atomic write, campaign-stamped, capped at 30 entries.
- Re-verification post-kill catches any final-write race.

**Beat 2b structural fix — pre-emption is a revision trigger**

The bug (campaign-level): when players act faster than the world, the `world_pressure` event for an outstanding beat plays out fully without the beat's `what_changes` consequence landing. Beats were going stale and steering notes were being rewritten manually.

Root cause: dynamic-arc beats were being generated with `what_changes` written event-shaped (something specific happens) when it should be consequence-shaped (something fundamentally different is true).

- **SKILL.md rule 8 added (Pre-emption is a revision trigger).** When `world_pressure` delivers but the consequence doesn't land, this triggers `/dnd arc revise` automatically at `/dnd end`. Three landing-path templates: **cost path** (the party paid for moving fast), **secondary consequence path** (the world responds to being pre-empted in a way the party didn't anticipate), **deferred path** (rewrite `world_pressure` toward the same consequence on a longer horizon).
- **`/dnd new` step 12 strengthened.** Arc-generation prompt now explicitly demands `what_changes` be consequence-shaped, with worked event-vs-consequence example.
- **`/dnd end` arc-check rewritten.** Now performs an explicit pre-emption check on each outstanding beat and auto-triggers `/dnd arc revise` when needed. The DM doesn't have to spot it.
- **`/dnd arc revise` enhanced.** Surfaces the three landing-path templates as a structured choice; before/after diff for the affected beat is shown for review.

### Tests

- New `tests/test_display_robustness.py` (18 tests) covers:
  - Stdin-read decision across all flag combinations including the bundled-stat regression
  - Payload validation (text-or-award required, multiple-content-tags rejected, stats-as-list)
  - Tail load: empty file / filtered-out / matching / corrupt JSON / missing CAMP_FILE
  - Tail persist: skip-on-empty-over-content / atomic / no-camp-no-write
- All 80 tests in the suite pass.

## [1.7.4] — 2026-05-01 — Stack-based milestone counter (backport from open-tabletop-gm v0.9.0)

A counted milestone counter for the rewards that don't fit Inspiration's binary shape — Bardic Inspiration dice, homebrew Hero Coins, Fate Tokens, alternate-system reward tokens, anything that *accumulates*. The existing Inspiration code is unchanged; the binary gold badge in the sidebar still works as before. This release adds a parallel, stack-based reward UI alongside it.

### What's new

- **`/dnd graph`-style send.py flags**:
  - `send.py --milestone-award NAME [--reason "..."] [--label "Bardic Inspiration"]`
  - `send.py --milestone-spend NAME [--label "..."]`

  Default label is `"Milestone"`. Use the system-specific term in `--label`.

- **Sidebar counter** — each player card renders one row per active milestone label with a gold count pill (`HERO COIN  3`). Empty labels don't render; a label is removed from the underlying `milestones` dict on decrement-to-zero.

- **Server-side mutation ops** `_milestone_inc` and `_milestone_dec` — same pattern as `_conditions_add` / `_slot_use`. Increments respect optional per-label `milestone_caps` (set to `{"Bardic Inspiration": 1}` for an effectively-binary reward). Decrements floor-clamp at 0.

- **Feed block** with gold-glow styling — `.milestone-block` rendered when an award fires. Persists to text_log + session tail; replays on browser reconnect.

### Test suite (62 total, up from 55)

`tests/test_milestone_counter.py` — 7 new tests covering increment, decrement, label removal at zero, cap enforcement, multi-label coexistence, decrement-below-zero clamping, and isolation from the existing binary `inspiration` boolean.

### Compatibility

- Existing campaigns: no change.
- Existing `inspiration_award` flow: untouched. The binary badge and gold-glow inspiration block continue to work.
- New `milestones` dict on player records: created on first award. No migration.

### Why this and not just inspiration?

D&D 5e's core Inspiration is binary — you have it or you don't. But many tables track *additional* reward currencies: Bardic Inspiration die counts, homebrew Hero Coins for great roleplay, Fate Tokens for cinematic moments, table-favorite "DM Coins" you can cash in for a reroll. The binary `inspiration` field can't represent these. Now you can:

```
$ python3 display/send.py --milestone-award "Aldric" --label "Bardic Inspiration" \
    --reason "rallied the crew at the harbor"
```

Sidebar shows `BARDIC INSPIRATION  1`. Award twice more → `3`. Spend one → `2`. Spend remaining → row disappears.

---

## [1.7.3] — 2026-05-01

Future-tense planning verbs land in the seed. The recall gap from earlier today's research is closed — the deterministic extractor now picks up GM session-prep prose like *"Vedra plans to file the nomination Friday"* or *"Mira intends to confront Aldric at dawn"*, not just past-tense narrative.

### What's new

- **Six new borderline verb entries**: `plans_to`, `intends_to`, `scheduled_to`, `aims_to`, `expected_to`, `targets`. All `lifetime: dispositional` (intentions can change). All medium-confidence by default — the GM should review before applying because the patterns are looser than past-tense SVO.
- **`V` wildcard in pattern templates** — represents a variable verb phrase (1–4 lowercase tokens) between a fixed modal phrase and an entity. Lets one template like `"X plans to V Y"` match `"plans to file"`, `"plans to meet"`, `"plans to ambush before dawn"` against the same regex. Implemented with `(?-i:...)` so the wildcard never accidentally consumes a capitalized entity prefix.

### Test suite (now 55 tests)

- Seven new `FutureTenseVerbTests` — V-wildcard captures the full canonical entity, doesn't consume capitalized names, all six new patterns match expected sentences, end-to-end extraction picks up `plans_to` / `intends_to` / `targets` edges from a synthetic session-log.

### Demo verification

A session 7 added to the Havenfall demo:

```
$ /dnd graph extract --deterministic --last-session-only
Captain Renna Voss --[plans_to]--> Mira Solveig    (medium)
  "Captain Renna Voss plans to ambush Mira Solveig at the docks."
Mira Solveig --[intends_to]--> Issaly Wreth        (medium)
  "Mira intends to flip Issaly Wreth before the harvest."
Brother Halvard --[targets]--> Mayor Aldric Brandt  (medium)
  "Brother Halvard targets Mayor Aldric Brandt in his sermons."
```

All three captured with verbatim source-anchors.

### What stays deferred

- **Phase 3 hybrid mode** (deterministic-first, LLM-fallback). Still on the design board, still unbuilt.

---

## [1.7.2] — 2026-05-01

Phase 2.5 — the two graph-feature follow-ups that needed real implementation rather than just design notes. Both ship behind the same opt-in pattern as Phase 2: existing campaigns and `graph.json` files keep working unchanged.

### What's new

- **`/dnd graph supersede-edge`** — mark an edge as superseded (hard retcon). Use when canon explicitly contradicts a prior extraction — a session log was corrected, or a relationship was misread. The wrong edge stays in the graph for audit trail; `scene-context` filters it out, but `subgraph` and `show` queries can still surface it for historical review. Optional `--by <correct-edge-id>` links to the replacement; `--reason "..."` records why. Distinct from `close-edge`: closing ends a real relationship cleanly; superseding says the original was wrong.

  ```
  /dnd graph supersede-edge --campaign havenfall --id e1 --by e9 \
    --reason "S6 retcon: Halvard framed the mayor; Theodora's intel was wrong"
  ```

- **Category-node edges**. State-verbs flagged `category_object_ok: true` in the verb seed (currently `possessed_by`, `worships`, `cleric_of`, `cursed_by`, `fears`, `flagged_offlimits`) now extract proposals where the verb's object is a categorical noun phrase (`a ghost`, `the silver veil`, `some old spirit`) rather than a uniquely-named entity. `extract-apply` auto-creates a node with `category_node: true` and `type: category`; `scene-context` renders it with an `(unnamed)` marker so the GM remembers the player canonically doesn't have a name yet.

  Example proposal:
  ```
  wraith --[possessed_by]--> Brother Halvard  (low) [X is category]
  Issaly Wreth --[worships]--> silver veil    (medium) [Y is category]
  ```

  Categorical proposals start at lower confidence than entity-only matches — the captured noun ("ghost") is genuinely ambiguous in a way that named entities aren't.

### Schema additions

- **`superseded_by: <edge-id> | true`** — optional field on edges. Set by `supersede-edge`. `_edge_active_at()` excludes any edge with this field truthy.
- **`supersede_reason: "..."`** — optional companion field with the human explanation.
- **`closed_anchor`** (recap from v1.7.1) — verbatim phrase justifying a closure. Now also rendered in `scene-context` output when present.
- **Node `category_node: true`** — flag on auto-created category nodes. Display layer renders these with an "(unnamed)" suffix.

### Tests

Suite is now **48 tests in ~2s**:
- 12 verb-table sanity tests
- 25 deterministic-extractor tests
- 11 end-to-end CLI tests, including:
  - `supersede-edge` marks the edge AND filters it out of `scene-context` at later sessions
  - `supersede-edge` without `--by` (retcon with no replacement) records `superseded_by: true`
  - `extract --deterministic` on a possession scene (`"Aldric is possessed by a ghost"`) produces a categorical proposal
  - `extract-apply` auto-creates a `cat_*` node with `category_node: true`

### Bug fixes

- **Category target slot detection**: the deterministic extractor was picking the emit's `to` slot as the categorical target, but verbs like `possessed_by` emit `{from: Y, to: X}` — Y is the grammatical object, not the emit's `to`. The category slot is now resolved from the LAST `X/Y/Z` placeholder in the template (the verb's grammatical object in SVO), not from emit metadata.
- **Section-header pluralization**. `## categorys` → `## categories`. One more node type and we'd have noticed eventually; cosmetic but caught it in the demo.

### What stays deferred

- Future-tense planning verbs (`plans_to`, `intends_to`, `scheduled_to`) — still need the DM session-prep corpus pass.
- Hybrid Phase 3 mode (deterministic-first, Haiku-fallback on unmatched sentences).

---

## [1.7.1] — 2026-05-01

The Phase 2 deterministic extractor lands one day after the Phase 1 release. We had been planning to ship this as a separate v1.8 minor; on second look it's better framed as completing what v1.7.0 promised. The Haiku-backed `extract` is still there and unchanged — `--deterministic` is a new opt-in flag on the same subcommand.

This release also adds a test suite (45 tests across three files) so future changes to the graph extractor don't regress what was just shipped.

### What's new

- **`extract --deterministic`** — pattern-matches sentences against `data/graph/verb_table_seed.yaml` instead of calling Haiku. Output format is identical to the LLM extractor; `extract-apply` accepts proposals from either path. Zero LLM cost. Estimated recall ~50%, precision ~95% on clean SVO and SVO-with-prep relationships. The Haiku path stays the default until your campaigns have run with the deterministic extractor for a while.
- **`extract --last-session-only`** — narrow extraction to the most recent `## Session N` block of `session-log.md` (skip the archive). Useful for end-of-session sweeps.
- **`extract-apply --review`** — interactive proposal-by-proposal walkthrough with `y / n / q` prompts. Each prompt shows the verbatim source anchor and confidence. Mutually exclusive with `--pick`. Quitting (`q`) honours edges already accepted but stops processing further proposals.
- **`close-edge --anchor "..."`** — record the verbatim phrase that justifies the closure as a new `closed_anchor` field on the edge. The original since-anchor in `source.anchor` is preserved; closure history is now also auditable. Optional and backwards-compatible.

### Schema additions to the verb-table seed

- **`lifetime: event | state | dispositional`** annotated on every inclusion + borderline entry (119 entries). Distinguishes immutable past occurrences (`killed`, `told`) from ongoing relationships (`serves`, `married_to`) from drift-over-time stances (`fears`, `committed_to`). The deterministic extractor uses this to scope future state-end logic.
- **`category_object_ok: true`** flag on state-verbs whose object is often a category rather than a unique entity (`possessed_by a ghost`, `worships the gods`). Currently informational; consumed by Phase 2.5 work on category-node edges.

### Test suite

- **`tests/test_verb_table.py`** (12 tests) — sanity checks on the seed: YAML parses, every entry has `lifetime`, lifetime values valid, spot-checks against known event/state/dispositional verbs, `category_object_ok` only on state/dispositional.
- **`tests/test_deterministic_extract.py`** (25 tests) — entity recognizer (npcs.md / npcs-full.md / world.md), sentence splitter, pattern regex builder, alias index (first-word / surname / middle-subsequence aliases, stop-word rejection, ambiguity skipping, canonical precedence), session-number resolution, end-to-end on a synthetic campaign, dedup, `--last-session-only` behavior, empty-campaign handling.
- **`tests/test_campaign_graph.py`** (8 tests) — end-to-end against the actual CLI: `add-node` / `add-edge` / `close-edge` (with and without `--anchor`), `scene-context` filtering by `--at-session` (closed edges hidden), uninitialized-graph notice, `extract --deterministic` write, `extract-apply --pick` subset application.

Run from repo root: `python3 -m unittest discover tests -v`

### Bug fixes

- **`build_alias_index` now generates surname / middle-subsequence aliases** in addition to the first-word alias, so a session-log saying "Aldric Brandt" or just "Brandt" still resolves to the canonical "Mayor Aldric Brandt". The previous first-word-only behaviour caused the deterministic extractor to miss most of a real campaign's relationships.
- **Stop words never become aliases**. `### The Council` in `world.md` was previously generating a `"The"` alias that case-insensitively matched every "the" in any sentence, producing edges like `Drave Cors --[met]--> the`. Articles, prepositions, and conjunctions are now excluded from alias promotion.
- **Verb-table loader handles both repo layouts.** `data/graph/verb_table_seed.yaml` (public repo) and `data/verb_table_seed.yaml` (live skill) are both checked, so the deterministic extractor works in either location without manual configuration.

### What stays deferred

- **Phase 2.5 schema additions** — `closed: {session, anchor}` as an object (the lightweight `closed_anchor` field is shipped instead), category-node edges via `category_object_ok` consumption, hard-retcon `superseded_by` field. Documented in `docs/research/graph/phase-2-3-plan.md`.
- **Hybrid mode (Phase 3)** — pattern-first then Haiku-fallback on unmatched sentences. Defer until Phase 2 has soaked.
- **Future-tense planning verbs** — `plans_to`, `intends_to`, `scheduled_to`. Need a separate corpus pass on DM session-prep documents (Reddit narrative is past-tense).

---

## [1.7.0] — 2026-05-01

Earlier than expected. The v1.6.0 notes said *"the implementation lands in v1.7+"*, which framed the work as somewhere on the horizon. After looking at it again the morning after — the implementation has been running in our own live campaigns for weeks, the A/B study showed clear and bounded behaviour, and the risk profile of holding it back was higher than the risk of shipping it. So it ships now.

The campaign relationship graph is no longer a research preview. It is a feature.

### What's new

- **`scripts/campaign_graph.py`** — full extractor + query engine in the canonical skill. Subcommands: `init`, `add-node`, `add-edge`, `close-edge`, `list`, `show`, `subgraph`, `scene-context`, `extract`, `extract-apply`. Local-only, time-stamped (`since_session` / `until_session`), with verbatim source-anchors on every edge.
- **Auto-pull at `/dnd load`.** The scene-context query runs as part of the load flow, before the recap, so Claude has the active subgraph in scope before it speaks. If the graph isn't initialized yet, the load flow offers an auto-init with a backup-first prompt — see below.
- **Sweep at `/dnd save`.** The save flow scans the session for relationship shifts that weren't recorded live and presents them to the DM as a numbered list (`y / pick / skip`) before writing.
- **`/dnd graph` command suite** documented end-to-end in `SKILL-commands.md`. The README command table covers the most common subcommands.

### Backwards-compatible auto-init

Existing campaigns don't have a graph. The `/dnd load` flow now handles this gracefully:

> *"This campaign doesn't have a relationship graph yet. I can initialize one now — it improves long-session continuity recall when `npcs-full.md` falls out of context. As a safety precaution, I'll back up the campaign first to `~/.claude/dnd/campaigns/<name>.backup-YYYYMMDD-HHMMSS/`. Proceed? [y/n]"*

`y` runs a `cp -R` snapshot before anything touches the campaign, then proposes seed nodes and edges from the existing markdown for DM approval. `n` continues without the graph for that session and doesn't re-prompt. No silent extraction, no auto-write — the same review-then-apply discipline that's been in the sandbox since Phase 1.

### What stays in `docs/research/graph/`

- **`phase-2-3-plan.md`** — design for the deterministic verb-table extractor (Phase 2) and hybrid path (Phase 3). Phase 2 ships when the three schema additions (`closed`, `lifetime`, `category_object_ok`) and `--review` interactive apply land.
- **`ab-experiment-findings.md`**, **`verb-gap-categories.md`** — the research record. Useful background reading for anyone running into similar continuity-gap issues; not required to use the feature.
- **`discussion-post-draft.md`** — community write-up draft for GitHub Discussions.

### What's next

- Phase 2 deterministic extractor (zero LLM cost, ports cleanly to the LLM-agnostic [open-tabletop-gm](https://github.com/Bobby-Gray/open-tabletop-gm) fork).
- Schema additions: `closed` field on state edges, `lifetime` column on verbs, `category_object_ok` flag for state-verbs whose object is often categorical.
- A separate corpus pass on DM session-prep documents to capture future-tense planning verbs (`plans_to`, `intends_to`).

Thanks again to [@ethros19](https://github.com/ethros19) (Ethan Piper) for the issue #7 thread and the months of long-campaign feedback that made the case for shipping this rather than holding it.

---

## [1.6.0] — 2026-04-30

Today's update is a quiet but meaningful one, and it lands on a problem that's been with us — and the broader LLM-RPG community — since very early on. [@ethros19](https://github.com/ethros19) (Ethan Piper) first surfaced it in [issue #7](https://github.com/neuralinitiative/claude-dnd-skill/issues/7) back in v1.4 days, and has been the most consistent voice keeping us honest about the long-context failure modes ever since. The shape of the problem: after enough sessions, the DM voice will sometimes treat a known character as a fresh contact — *"go see the chandler, tell him I sent you"* — when the player and that character were introduced sessions ago. The relationship facts are always in the canon. They've just fallen out of scope after compaction.

We've shipped a few different methodologies for this over the last several months. The compaction-drift fix in 1.4 (re-read the source, never trust the compacted impression). The Live State Flags block (cover, faction stances, dispositions in compact key-value form). The targeted-Read directives in `SKILL.md`. Each one held the line at the scale of the campaigns we were running at the time.

Campaigns kept getting longer. The continuity surface kept getting wider. This release is the next scale of that same arc — a structural relationship graph alongside the markdown files, with verbatim source-anchors on every edge, designed to surface relationship facts cheaply when the full files are no longer in context. We think it scales much higher than the previous tools, and the research below explains why.

This release publishes the research, the design, and the tooling. It does **not** flip the implementation on yet — that lands in v1.7+. For now, what's new is documentation, data, and the version-tracking infrastructure that's been overdue for a while.

Existing campaigns are unaffected. Nothing here changes how you play today.

### Versioning is now tracked

- New `VERSION` file at the repo root. New `CHANGELOG.md` (this file) with the full history reconstructed from past releases.
- `/dnd update --check` now shows local vs. remote version side by side, so it's obvious at a glance whether you've fallen behind.

If you've ever wondered which copy of the skill you have, that's resolved.

### Campaign-graph research preview

A typed-edge relationship graph that runs alongside `npcs.md`, `state.md`, and `session-log.md`. Every edge carries a verbatim source-anchor pointing back to the line in canon that asserts it — so every claim the graph makes is auditable.

You can read everything we've put together so far under `docs/research/graph/`:

- **A/B experiment findings.** A controlled replay study (60 generations across three prompt-shape variations) measuring whether the graph reduces continuity errors. The honest answer turned out to be more interesting than the original hypothesis.
- **Verb-table gap audit.** A 17-category taxonomy of NPC-relationship verbs and which ones the seed table is missing. Eight new edge types are promoted in this release, including `possessed_by`, `in_love_with`, `swore_oath_to`, and `sworn_enemy_of`.
- **Phase 2 / 3 plan.** The design for the deterministic extractor that ships next. Six friction findings from Phase 1 live-trial, three new schema fields specified.

The supporting tooling is here too:

- `data/graph/verb_table_seed.yaml` v0.5 — saturated seed of ~50 inclusion verbs from 1,014 observations across 7 live campaigns, 4 published adventures, and 280 Reddit narrative posts.
- `scripts/graph/experiment_replay.py` — the A/B harness, configurable for your own gap-prone moment.
- `scripts/graph/external_corpus_collect.py` + `external_corpus_extract.py` — the Reddit collector and Haiku verb-frequency extractor we used to build the seed.

If any of that is interesting to you, the docs are written to be read on their own.

### Bug fixes

- **Spell slots no longer 500 on long rest.** Display-side payloads using the legacy `{remaining, max}` slot schema were tripping a `KeyError` during slot restoration. The server now accepts both shapes silently. This affects you only if you've seen "spell slots not restoring" after a long rest; you don't need to do anything to apply the fix.

### What's next

- v1.7 will land the deterministic graph extractor and the `/dnd graph` commands in the live skill — opt-in per campaign, behind a clear "experimental" marker.
- The schema changes (`closed` field on state edges, `lifetime` column on verbs, `category_object_ok` flag) need to ship before promotion to canonical.
- A separate corpus pass on DM session-prep documents is on the list to capture future-tense planning verbs (`plans_to`, `intends_to`) — those don't show up in past-tense narrative posts, which is the gap we already know about.

Thanks for sticking with this through Phase 1. The research turned out richer than we expected, and the deterministic path is now clear.

---

## [1.5.0] — 2026-04-30

This was the last pre-versioning release. PR #14 closed out the long tail of display companion polish that had been accumulating, plus the two skill-management commands that needed to land before version tracking could ship.

### What's new

- **`/dnd update`** — pull skill changes from `origin/main`. Refuses on a dirty tree, fast-forward only, so it never silently merges divergent history.
- **`/dnd path`** — view or relocate campaign storage via `DND_CAMPAIGN_ROOT`. Useful if you keep your campaigns in iCloud, on a network drive, or anywhere other than the default location.
- **Inspiration awards now render the reason inside the block.** Previously the reason landed only in the sidebar badge and you had to look twice to see why someone got it.

### Bug fixes

- **`send.py` no longer hangs on chained-bash invocations.** Body-less flags (like `--inspiration-award` or `--xp-award`) were waiting on stdin that never came. Detection skips the read entirely now.
- **Display tail replay** correctly resumes on session reload.
- **Heredoc gotcha warning** added to the send-batching docs after one too many missed `${VAR}` expansions.

---

## [1.4.0] — 2026-04-20

A big one. Every campaign now has a committed three-act narrative shape generated at `/dnd new`, and the DM is aware of it during play.

The arc isn't a script. Each of its six beats is defined by what *changes* in the story when it lands, not by what specifically happens. That gives Claude flexibility on how each beat arrives while committing to the fact that it must arrive. We've been running this on live campaigns for over a week and it's the difference between "the session was fun" and "the session was fun *and* it moved the story forward."

### What's new

- **Dynamic arc system.** Auto-generated from the world's threat, factions, and Three Truths. Six beats: 1a/1b (setup), 2a/2b (confrontation), 3a/3b (resolution). The arc commits to a thematic resolution. The shape bends; it doesn't break.
- **`/dnd arc advance <beat>`** — mark a beat complete at session end. Updates `outstanding_beats` automatically.
- **`/dnd arc revise`** — when a player choice significantly redirects the story, the arc adjusts outstanding beats to fit the new direction without retconning what already happened.
- **`/dnd arc new`** — once all six beats land, generate a new arc from the consequences of the first. Same world, new story question.
- **Arc-aware DM steering.** Claude reads `## Campaign Arc` at every session load. World pressure for the next beat lands as a visible event before the beat itself. No beats delivered cold.

### Bug fixes

- **Compaction drift (#7).** When the conversation context compacts, Claude's impression of faction states and NPC dispositions becomes lossy. The DM rules now require re-reading the source — the smallest section that covers the claim — before any recap or status statement. A new `## Live State Flags` block in `state.md` makes that re-read cheap: cover, faction stances, and dispositions live there in compact key-value form.

---

## [1.3.0] — 2026-04-16

Two quality-of-life improvements that, in combination, made tracking spell durations and non-SRD content much less painful.

### What's new

- **Timed effect tracking.** `tracker.py` now tracks effect start/end with rounds/minutes/hours/indefinite durations. Auto-expiry warnings fire when a Bless wears off mid-combat or a Hex's hour is up. Concentration syncs automatically.
- **`send.py --stat-*` flags.** HP, spell slots, conditions, concentration, inventory, effect-start, effect-end — all bundle with the narration send in a single call. No more separate `push_stats.py` round-trip just to update one stat.
- **Supplemental SRD dataset.** `dnd5e_supplemental.json` covers non-SRD spells and features (Xanathar's, Tasha's, subclass features). `build_supplemental.py` fetches descriptions from dnd5e.wikidot.com for any character feature not in the bundled SRD.

---

## [1.2.0] — 2026-04-15

The bundled SRD release. Spell and feature lookup is now offline, instant, and clickable from the character sheet.

### What's new

- **Bundled `dnd5e_srd.json`** — 1,453 records: spells, equipment, magic items, conditions, monsters, class features. No download required at runtime.
- **`/dnd data sync`** — rebuilds the dataset from upstream sources (5e-bits + FoundryVTT) only when their SHAs change. Idempotent; safe to run anytime.
- **Clickable spell and feature lookups** in the character sheet modal — tap any name to view the full description. Wikidot fallback link for anything not in the local data.

---

## [1.1.0] — 2026-04-14

This is the release that changed how the table actually plays. Before this, players told the DM what they wanted to do and the DM typed it. After this, players use their phones.

It also paved the way for autorun, which made running a campaign with a partner who isn't quite a DM possible.

### What's new

- **Player input form on the companion UI.** Players submit actions from a phone or tablet on the local network. The action lands in `.input_queue` until the DM presses Enter (or autorun fires), so Claude's context stays under DM control.
- **Autorun mode** (`/dnd autorun on`). Claude drives the turn loop without DM input. Player submissions are sanitized, character-validated, and content-checked before they enter context. A pie countdown on the display shows the next auto-fire window.
- **LAN mode.** The companion serves over your local network. Every device in the room — TV, tablet, phones — sees the same display.
- **TLS / HTTPS.** Self-signed cert generation included. Required for full browser-feature support over LAN, particularly player input from devices other than localhost.

---

## [1.0.0] — 2026-04-13

The point at which the skill felt complete enough to call it a stable foundation. The releases before this were still actively reshaping fundamentals; from this point forward, additions are additions, not rewrites.

### What's new

- **Spell slots in the sidebar.** Pip-graph rendering by level. Live updates from `--stat-slot-use` / `--stat-slot-restore` so the table sees a slot consumed the moment it's cast.
- **Faction panel in the sidebar.** Auto-refreshed faction stances and descriptions.
- **Relationship rendering** in NPC entries — the *Knows / Owes / Fears* block surfaces visibly.
- **Haiku description lookup** for SRD entries. Formats results without round-tripping through Sonnet, so the lookup feels instant.
- **DM Help button (◈).** One-shot contextual hint at the press of a button. Distinct from tutor mode, which is ongoing.

---

## [0.9.0] — 2026-04-12

Quietly the most consequential release before 1.0. We split the system prompt and added targeted-search tooling — and the result was that context bloat stopped being the limiting factor on long campaigns. Everything that came after this depends on the architecture decisions made here.

### What's new

- **`SKILL.md` split** into three files: core rules (always loaded into the system prompt), `SKILL-scripts.md` (script syntax), and `SKILL-commands.md` (command procedures). The latter two load once at session start. Core stays small; reference material is on demand.
- **Context optimization architecture.** Campaign data is tiered: the NPC index is always loaded, full entries pull only when a character becomes relevant, quest hooks and worldbuilding stay in cold storage until called for.
- **`campaign_search.py`** — targeted keyword search across campaign files. Replaces full-file Reads for most recap and status questions, which means more sessions fit in context before compaction matters.
- **Per-viewer DM Hints toggle** on the display companion.
- **Narrative structure standards** + faction and node templates surfaced in `world.md` (Adventure Nodes as situations, not plots).

---

## [0.8.0] — 2026-04-11

A small release with two distinct beneficiaries: brand-new players and experienced players who like to look things up.

### What's new

- **Tutor mode** (`/dnd tutor on`) — automatic hint blocks after every scene, decision point, and roll. Optional, session-scoped, ideal for players new to D&D.
- **SRD data tools.** Initial `data_pull.py` and `lookup.py` for spell and feature reference.
- **Character sheet modal fixes.** Clickable cards open a full sheet (attacks, features, inventory) cleanly on phones and tablets over LAN.

---

## [0.7.0] — 2026-04-11

The companion's visual identity took shape in this release. If you've seen the demo GIF, this is the version it's recorded against.

### What's new

- **LAN mode** for the display companion. Serve over your local network; cast to a TV, mirror to a second monitor, or open on a tablet at the table.
- **Browser-side sound effects.** 12 SFX types synthesized via numpy and played through Web Audio API. Works on any device with the tab open, including phones over LAN.
- **Dynamic sky canvas.** Sun arc, moon, twinkling stars, cloud density — all rendered in real time from world time data. Transitions with time of day and weather.
- **17 scene types**, auto-detected from narration keywords (tavern, dungeon, ocean, crypt, arcane, glacier, and a dozen more). Each one has its own particle effect set.
- **Model routing policy** formalized: Script / Haiku / Sonnet / Opus tiers per task class.
- **Clickable character sheet modal** on sidebar player cards.

---

## [0.1.0] — 2026-04-09

The first commit. Persistent campaigns, full 5e mechanics, atmospheric DM tone, real dice via Python `random`, the twelve applied DM standards, world-generation wizard, and the character creation and import flow.

The shape of the skill was already there. Everything since has been about deepening it.

---

## Versioning policy

- **PATCH** (1.6.x) — bug fixes, doc updates, corpus additions. No behavior change.
- **MINOR** (1.x.0) — new commands, new scripts, new opt-in features. Existing workflows continue to work without modification.
- **MAJOR** (x.0.0) — breaking change to campaign data format, command rename/removal, or workflow that requires migration.

Tag releases with `git tag v<version>` and update both `VERSION` and `CHANGELOG.md` in the same commit. Tags follow `vX.Y.Z` format.
