# 02 — Requirements

This document defines the concrete requirements that the **Noor** project must satisfy in order for the objectives in `01-overview.md` to be achieved. This document does **not** explain implementation details (see `03-architecture.md`), visual design (see `04-design.md`), detailed feature specifications (see `05-specifications.md`), scheduling (see `06-planning.md`), or testing strategy (see `07-testing.md`).

Each requirement is assigned an ID so that it can be traced to acceptance criteria and to testing.

---

## 1. Functional Requirements

Describe the functions and capabilities that the project must have.

### 1.1 Startup & Menu

- **FR-01 — The game can be run.**
  The game must be launchable from the entry point `src/play_nur.py` without errors in the designated development environment.

- **FR-02 — Main menu is available.**
  The game must display a main menu that allows the player to start the game, view brief information, and exit the game.

- **FR-03 — Exit and pause controls.**
  The player must be able to pause the game and exit at any time through clear controls.

### 1.2 Gameplay & Interaction

- **FR-04 — The player can control the character.**
  The player must be able to move the main character and interact with objects or elements in the scene using the designated keyboard (and/or mouse) input.

- **FR-05 — Narrative progression runs.**
  The game must convey the story gradually through scenes or sequences of events, so that the player experiences the character's journey from beginning to end.

- **FR-06 — Transitions between scenes.**
  The game must be able to move between scenes (e.g., from the starting room to the next room) according to the story flow.

- **FR-07 — Interaction with objects or events in the scene.**
  The player must be able to trigger certain events (e.g., dialogue, hints, or scene changes) through designed interactions.

### 1.3 Rendering & Audio

- **FR-08 — Game assets are rendered with pycairo.**
  The main visual assets of the game (at least the elements specified in the specifications) must be drawn using pycairo, in accordance with the requirements of the Computer Graphics course.

- **FR-09 — Game loop and window use pygame.**
  pygame must be used to manage the game loop, window, input, and frame synchronization.

- **FR-10 — Audio is played through pygame.**
  Sound effects and/or background music must be playable and stoppable according to scene requirements.

### 1.4 Delivery of Educational Message

- **FR-11 — The educational message about Alzheimer's is delivered.**
  The game must convey information about Alzheimer's through narrative, dialogue, or gameplay elements, without stating the diagnosis directly at the beginning of the game.

- **FR-12 — Symptoms and difficulties of people with Alzheimer's are represented.**
  The gameplay must represent at least some of the symptoms or difficulties experienced by people with Alzheimer's (e.g., confusion, forgetfulness, disorientation) according to the design in `04-design.md` and `05-specifications.md`.

- **FR-13 — An ending is available.**
  The game must have a clear ending that reveals the Alzheimer's context to the player and delivers the educational message.

### 1.5 Build & Documentation

- **FR-14 — The build can be run locally.**
  The project must produce a build or a way to run the game locally that can be demonstrated to the lecturer and examiners.

- **FR-15 — Project documentation is available.**
  The project must include minimum documentation: `01-overview.md`, `02-requirements.md`, `03-architecture.md`, `04-design.md`, `05-specifications.md`, `06-planning.md`, `07-testing.md`, `08-ai-guidelines.md`, `09-decisions.md`, `CHANGELOG.md`, `PROJECT-STATUS.md`, and `README.md` according to the `docs/` folder structure.

---

## 2. Non-Functional Requirements

Describe the quality or characteristics expected from the project.

- **NFR-01 — Performance.**
  The game must run at a stable frame rate in the target development environment (minimum target specified in `05-specifications.md`), without performance drops that disrupt gameplay.

- **NFR-02 — Compatibility.**
  The game must be runnable on at least one target desktop operating system (Windows, Linux, or macOS) designated by the team, with Python, pygame, and pycairo installed.

- **NFR-03 — Usability.**
  Controls and interface must be understandable by new users without special training, with control instructions displayed within the game.

- **NFR-04 — Accessibility.**
  The game must pay attention to text readability (font size, color contrast) and must not rely solely on color to convey important information.

- **NFR-05 — Reliability.**
  The game must not crash on the main gameplay path. Unexpected errors must be handled so as not to forcibly stop the game.

- **NFR-06 — Offline.**
  The game must be fully playable without an internet connection.

- **NFR-07 — Maintainability.**
  The code must be structured into clear modules (e.g., `src/`) and understandable by other team members, with consistent naming and reasonable separation of responsibilities.

- **NFR-08 — Respectful representation.**
  The depiction of a character with Alzheimer's must be done respectfully, without demeaning and without reinforcing stigma.

---

## 3. User & Stakeholder Requirements

Describe the needs of parties with an interest in the project.

### 3.1 Players (children through adults, university students, general public)

- **USR-01 — Engaging gameplay experience.**
  Players need a story flow and interactions that are interesting enough to make them want to play the game to the end.

- **USR-02 — Clear controls.**
  Players need control instructions that are easy to understand, especially for those who are not used to playing games.

- **USR-03 — Easily understandable message.**
  Players need the message about Alzheimer's to be delivered in a way that is not complicated and not frightening.

- **USR-04 — Reasonable duration.**
  Players need a gameplay experience that is not too long, considering that the main purpose is brief education.

### 3.2 Computer Graphics Lecturer

- **USR-05 — Clear evidence of pycairo use.**
  The lecturer needs evidence that pycairo is used for drawing game assets, in accordance with course requirements.

- **USR-06 — Clear evidence of pygame use.**
  The lecturer needs evidence that pygame is used for the game loop, input, window, and audio.

- **USR-07 — Code quality and documentation.**
  The lecturer needs readable code and complete documentation to assess the project.

### 3.3 Development Team

- **USR-08 — Manageable scope.**
  The team needs a scope that can be completed within the course time limit.

- **USR-09 — Clear role division.**
  The team needs clear responsibility division among members (project manager, illustrator, coder, audio & music artist).

### 3.4 People with Alzheimer's and Families/Caregivers

- **USR-10 — Non-demeaning representation.**
  People with Alzheimer's and their families need a respectful depiction that does not reinforce stigma.

- **USR-11 — Accurate message of empathy.**
  Families and caregivers need the real difficulties of people with Alzheimer's to be conveyed so that society better understands them.

### 3.5 Potential Conflicts Between Requirements

- **USR-12 — Balance between education and entertainment.**
  There is potential tension between the need to deliver an accurate educational message (USR-11) and the need to make the game engaging (USR-01). Priority is given to message accuracy, with gameplay as the means, not the goal.

- **USR-13 — Balance between scope and quality.**
  There is potential tension between the desire to add features (USR-08) and the course time limit (see section 5). Priority is given to completing a functional main path.

---

## 4. Data & Resource Requirements

Describe the data and resources required by the project.

### 4.1 Assets

- **DR-01 — Visual assets.**
  The project requires visual assets (characters, backgrounds, UI elements, etc.) stored in `assets/`. Some assets are drawn programmatically with pycairo.

- **DR-02 — Audio assets.**
  The project requires sound effects and/or background music stored in `assets/` and played through pygame.

- **DR-03 — Fonts.**
  The project requires fonts that support text readability (see NFR-04) and are stored in `assets/`.

### 4.2 Code and Documentation

- **DR-04 — Source code.**
  The project requires Python source code structured in `src/`, with the entry point `src/play_nur.py`.

- **DR-05 — Testing.**
  The project requires test code or scenarios in `tests/` according to `07-testing.md`.

- **DR-06 — Documentation.**
  The project requires documentation in `docs/` according to the established structure.

### 4.3 Software and Environment

- **DR-07 — Python.**
  The project requires the Python version designated by the team (see `05-specifications.md`).

- **DR-08 — Required libraries.**
  The project requires `pygame` and `pycairo`. Additional libraries (if any, such as `numpy`) must be documented in `05-specifications.md` and their references added to OVR-009.

- **DR-09 — Virtual environment.**
  The project requires a virtual environment (`.venv-nur`) to run the game consistently.

- **DR-10 — Development environment.**
  The project requires a desktop device with display and audio for development and testing.

### 4.4 Data

- **DR-11 — No external data.**
  The project does not require a database, API, or online services. All content is local and static.

- **DR-12 — No user data.**
  The project does not collect personal user data (in accordance with OVR-030: no user analytics, no cloud save).

---

## 5. Constraints & Limitations

Describe the limitations that must be considered.

- **CON-01 — Academic time limit.**
  The project must be completed according to the deadline of the Computer Graphics course.

- **CON-02 — Small team.**
  The project is worked on by 4 people with multiple roles (see OVR-006 and section 14 of `01-overview.md`).

- **CON-03 — No special budget.**
  The project has no budget; assets must be created in-house, use free sources, or be drawn programmatically.

- **CON-04 — Desktop platform only.**
  The project targets desktop only; a mobile version is not included (see OVR-030, OVR-033).

- **CON-05 — Offline and single-player.**
  The project does not support multiplayer, online backend, cloud save, or analytics (see OVR-030, OVR-044).

- **CON-06 — Limited technology.**
  The project uses Python with pygame and pycairo; other technologies only if truly necessary and documented.

- **CON-07 — Not a medical tool.**
  The project must not be used for diagnosis, treatment, or clinical claims (see OVR-045).

- **CON-08 — Limited content.**
  The depth of educational content is limited to what can be delivered in a single short play session.

- **CON-09 — Not clinically validated.**
  The educational content has not been validated by medical experts; this must be stated explicitly within the game or documentation.

- **CON-10 — No multi-language localization.**
  The current version is in one language only (see OVR-033).

---

## 6. Acceptance Criteria

Describe the conditions that must be met for a requirement or the project to be considered successful.

### 6.1 Functional Criteria

- **AC-01 — The game can be run.**
  `src/play_nur.py` runs successfully in the target environment without errors, and the game window appears.

- **AC-02 — The main path can be completed.**
  The player can complete the game from the main menu to the ending without obstacles that stop the game.

- **AC-03 — Controls work.**
  All documented controls respond correctly to input.

- **AC-04 — Scene transitions work.**
  Transitions between scenes occur according to the flow and do not cause crashes.

- **AC-05 — Audio works.**
  Audio designed to play in a given scene is actually heard and can be stopped.

- **AC-06 — pycairo is used for assets.**
  The assets specified in the specifications are proven to be drawn using pycairo (verifiable from the code).

- **AC-07 — pygame is used for the game loop.**
  The game loop, window, input, and audio are managed through pygame (verifiable from the code).

- **AC-08 — The educational message is delivered.**
  At least one narrative or gameplay element conveys information about Alzheimer's, and the ending clearly reveals the disease context.

### 6.2 Non-Functional Criteria

- **AC-09 — Stable performance.**
  The game runs at the target frame rate in the development environment without disruptive lag.

- **AC-10 — Runs offline.**
  The game can be played without an internet connection.

- **AC-11 — No crashes on the main path.**
  Testing of the main path (see `07-testing.md`) finds no crashes.

- **AC-12 — Text is readable.**
  Text at the target resolution can be read without difficulty.

### 6.3 Academic Criteria

- **AC-13 — Documentation is complete.**
  All files in `docs/` are available and filled according to their structure.

- **AC-14 — Meets course requirements.**
  The project meets the Computer Graphics assessment criteria, including verifiable application of pycairo and pygame.

- **AC-15 — Can be demonstrated.**
  The project can be demonstrated to the lecturer and examiners in the form of a runnable build.

### 6.4 Ethical Criteria

- **AC-16 — Respectful representation.**
  No element in the game demeans people with Alzheimer's or reinforces stigma.

- **AC-17 — Disclaimer is available.**
  The game or documentation explicitly states that Noor is not a medical tool and has not been clinically validated.

---

## 7. What Is Not Included in This Document

To avoid overlap with other documents:

- **How features are implemented** → `03-architecture.md`, `05-specifications.md`
- **Visual design and user experience** → `04-design.md`
- **Technical details of each feature (parameters, state, data formats)** → `05-specifications.md`
- **Schedule and work division** → `06-planning.md`
- **Testing scenarios and methods** → `07-testing.md`
- **Design decisions and their rationale** → `09-decisions.md`

---

## 8. Open Notes

Several matters still need to be confirmed by the team and may affect the contents of this document:

- Minimum target frame rate (NFR-01) and target resolution (NFR-04).
- Main target operating system (NFR-02).
- Python version and additional libraries used (DR-07, DR-08).
- The definite list of scenes and gameplay mechanics, which will affect FR-04 through FR-07 and FR-12.
- Whether a local save/load feature is needed; currently not included because it was not mentioned in `01-overview.md`.