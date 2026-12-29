# Changelog

All notable changes to Prisme are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). Downloads are on the [Releases](https://github.com/d3Ita/prisme/releases) page.

## [Unreleased]

### Added

- **CUDA image engine on Linux** (experimental): with an NVIDIA card and driver 525 or later, a new installation gets stable-diffusion.cpp's official CUDA build (1.1 GB, its libraries included) instead of Vulkan. A Vulkan engine already installed is kept; `PRISME_ACCELERATION=cuda` or `vulkan` switches, on Linux too. (#21)

### Changed

- Recent versions of the image engine no longer store the full settings in the image, and add the path of your models. Prisme now writes the description and settings itself when needed, and removes that path: the gallery and **Reuse** keep working, and a shared image does not reveal your folders.

## [2.5.1] - 2026-12-29

### Changed

- Z-Image Turbo's description says clearly that it only creates images for now: no editing, no characters, and which profiles to pick for that (FLUX.2 klein or Qwen-Image).

### Fixed

- With the interface in English, the two default prompt enhancement instructions (creation and editing) are now in English too, instead of French. They follow the language of the interface; an instruction you wrote yourself is kept as it is. (#20)
- With the interface in English, the server's messages (errors, missing models, updates, characters, webtoon strips) are now in English in the desktop window too; it used to show them in French.
- Browser window in English: "llama.cpp is not installed yet." and "None" in the vision list are now fully translated. (#20)

## [2.5.0] - 2026-11-29

### Added

- **One-click setup**: on first launch, a welcome screen reads your computer and **Install everything** gets the engine for your graphics card, the models for your machine and the text engine, in the right order, with one progress bar, the speed and the time left. Free disk space is checked first, an interrupted model download resumes, and **Try again** continues after an error. Models you chose yourself are kept. The web window (Linux) has the same button (`/api/installation`, `/api/tout-installer`).
- **A proper place on Windows**: opened from Downloads, the desktop or a zip, `Prisme.exe` no longer scatters its folders there. Its data go to the `Prisme` folder of your user folder, and the setup copies the program there (or to the folder you choose), adds Start menu and desktop shortcuts if you want them, then reopens Prisme and carries on by itself. A `Prisme.exe` downloaded again finds the chosen folder. Nothing changes if Prisme already has its data next to it, or is in a folder of its own.

## [2.4.2] - 2026-11-16

### Fixed

- **Creations with a LoRA failed on a K-compressed model** (Qwen-Image 2.1 Turbo Q4_K, for example) since 2.2.1: merging the LoRA at the start is not possible on those formats with an NVIDIA card, and the engine stopped ("cannot run the operation (CPY)", code 0xC0000409), for a creation as for an edit. With a model compressed in K (Q4_K, Q5_K, Q6_K…) or IQ, Prisme now applies the LoRA at every step. And if the engine still stops while merging a LoRA, Prisme redoes the creation by itself with the LoRA at every step, and notes it in the log.

## [2.4.1] - 2026-11-16

### Added

- **Logs to understand a problem**, in the `journaux` folder next to Prisme (**Settings → Logs → Open the folder**). `prisme.log` notes Prisme's start (version, system, graphics card, memory, settings), each creation (models, size, LoRA, characters, the engine's command, duration, exit code, peak memory) and unexpected errors with their trace; it is kept under 2 MB, plus the two previous ones. When a creation fails, the engine's full output goes to `moteur-creation-<date>.log` (the last 20 are kept). Your descriptions are never written to them, and they stay on your computer.

### Fixed

- **A clearer message when the engine stops**: instead of "sd-cli stopped (code …)" alone, Prisme shows the engine's last error lines (an internal check that failed, for example), the exit code explained (0xC0000409: internal stop, 0xC0000005: crash…) and the name of the log with the details.

## [2.4.0] - 2026-11-16

### Added

- **Webtoon strip**: the **Strip** button next to the project list shows the project's images one below the other, like a webtoon episode. Panels are in creation order (new images are added at the bottom); arrows move them, and a panel can be taken out of the strip without deleting the image. Choose the width (Webtoon and Naver 800 px, Tapas 940 px, or 1080 px), the space between panels and the background (white or black), then **Export…**: pieces of 1280 px at most (the Webtoon Canvas limit), cut between two panels when possible, or a single image, in JPG or PNG (`/api/planche`).

### Fixed

- An image created with characters showed, in the feed and in Details, the characters' descriptions added for the engine; it now shows the description you wrote, and Details lists the characters.

## [2.3.0] - 2026-11-16

### Added

- **Characters**, a first step toward webtoons and manhwa: keep the same character from one image to the next. Under each image, "Create a character from this image" saves it with a name and a description (a copy of the image goes into the `personnages` folder, so the sheet stays valid if the image is deleted). The **Characters** button in the writing area picks up to two of them; they stay picked from one image to the next, in any format (portrait for a webtoon panel). Their images are given to the engine as references and their descriptions follow yours. Works with the models that can start from an image (FLUX.2 klein, Qwen-Image): in our tests both keep the face, hair and clothes; FLUX.2 klein gives more natural poses and is three to four times faster (`/api/personnages`).

## [2.2.1] - 2026-11-16

### Fixed

- **The PC stays usable during a creation with a LoRA.** With a compressed drawing model (Qwen-Image 2.1 Turbo Q4_K, for example), the engine applied the LoRA at every step, and the whole PC froze until the image was done (no video, Notepad would not even open). Prisme now merges the LoRA into the model once at the start: the PC stays usable and the image is the same. **Settings → Performance → Applying LoRA** offers "At every step" if a LoRA gives a strange image, and "Engine's choice".

## [2.2.0] - 2026-11-14

### Added

- **LoRA library** in Prisme 2: "Find LoRA…" in the LoRA menu (or "Library" in Settings) lists the LoRA shared on Hugging Face for the drawing model in use (FLUX.2 klein, Z-Image, Qwen-Image), most downloaded first, with a search field, an example image, the license and the trigger word. One click downloads it into `models/loras`, checked by SHA-256. Private, gated, adult and face-swap repositories are left out (`/api/loras/bibliotheque`, `/api/loras/telecharger`). Prisme fetches the example images itself as soon as the list arrives, four at a time and at most 25 s each, and keeps them on disk (300 MB at most): reopening the library or searching again shows them at once (`/api/loras/apercu`).

## [2.1.3] - 2026-11-13

### Fixed

- **Models can be chosen freely again, one by one.** The advanced mode of the Models window only offered to download or delete: a model added by hand (a Qwen-Image 2.1 variant, for example) could not be used from there. The window now shows "Your setup" at the top, with a list for each role (drawing model, text model, vision, VAE) that offers every file of the models folder; it says whether the setup comes from a profile or is custom. In advanced mode, each installed model has a "Use" button, and each file added by hand a "Use as…" list. Before a profile replaces a custom setup, Prisme says so. Same in the web version. Machine profiles stay as they are.

## [2.1.2] - 2026-11-13

### Fixed

- **Prisme 2 looks as finished on Windows as on macOS.** The window's title bar now takes Prisme's colors instead of staying white, and follows the light or dark theme (exact colors on Windows 11, dark bar on Windows 10). Text is drawn by Windows, sharper than before, with Windows 11's modern font (Segoe UI Variable) when it is installed.

## [2.1.1] - 2026-11-13

### Changed

- **Clearer, consistent icons in Prisme 2.** The actions under each image, the top bar (phone, models, settings), the writing area (image, enhance, LoRA, compare) and the formats are now small line icons drawn in one style, each with a tooltip; the formats show the shape of the image. In the writing area, the tools keep their name next to the icon (Image, Enhance with a magic wand, LoRA with a puzzle piece, Compare) when the window is wide enough. Close buttons and list arrows use the same icons.

### Fixed

- **Nothing spills out of the window anymore**: on a narrow window, the top bar buttons and the "Create" button went past the edge. The search field and the project list now shrink, and the model name hides when space runs out.
- The project list sometimes showed empty instead of "All images".
- **Updates are still found when GitHub limits checks.** GitHub allows 60 checks per hour per internet connection (shared by an office or a school); past that, Prisme said "GitHub is not answering" and showed no update. It now reads the latest version from the releases page and offers its download link; the one-click update comes back at the next check.

## [2.1.0] - 2026-11-13

### Added

- **Image details** in Prisme 2: a "Details" button under each image shows how it was made (description, variant, size, date, steps, CFG, method, models, LoRA), read from the image file itself.
- **Redo identically**: from the details, Prisme puts back the description, variant and size, and uses that image's models, steps, CFG and method for the next creation only, without changing the Settings. `/api/generer` accepts these as `parametres`.
- **Time and memory of each creation**: Prisme keeps in each new image how long it took and the engine's peak memory (RAM, not the graphics card's), shown in the details.
- **Compare models**: "Compare" in the writing area creates the description with 2 to 4 installed profiles, the same variant and each model's recommended settings; each image is captioned with its model and time (`/api/generer` with `comparer`).
- **Projects**: a list at the top shows all images or one project; new creations go into the project shown, enlarged images stay in their original's project, and the details move an image to another project (`/api/projet`, stored in `images/projets.json`).
- **LoRA per creation**: a "LoRA" button in the writing area picks the LoRA of the next creations and their strength (-2 to 2) without changing the Settings; "Redo identically" also reuses the image's LoRA.

## [2.0.1] - 2026-11-13

### Fixed

- **Saving the Settings works again.** Since 1.10.1, the settings version sent back by the window was a 19-digit number that JavaScript rounds, so Prisme always answered that the settings had changed and refused to save (for example when turning on phone access).
- **Prisme 2 shows the real error message** instead of "Prisme is not responding": the window's requests now go through Python, since Qt's XMLHttpRequest dropped the answer of some errors (409, such as "A generation is already running").

## [2.0.0] - 2026-11-12

### Added

- **A real desktop app on Windows and Mac**, in Qt Quick (PySide6) instead of a browser window: its own window and Dock or taskbar icon, light or dark following the system, native file dialogs. All of Prisme 1's screens: the feed (newest image at the bottom, with search), creating and editing images (choose, drag, paste or **Edit** an image of the feed), **Enhance**, **Enlarge ×4**, the **Models** and **Settings** windows, **Phone** with a QR code made on the computer (no Internet needed), device access requests, Claude's download approvals, and the update and Claude banners.
- **Variant**: a number next to the description; empty means random, and **Reuse** brings back an image's description and variant to redo it while changing a detail.
- **Copy** an image of the feed to the clipboard, or **Save** it elsewhere.
- **Language** in **Settings → Application**: Français, English or Automatic, kept on this computer.
- Closing the window hides it: Prisme keeps serving the phone, Claude and downloads, then stops according to its settings. Opening Prisme again, or clicking its Dock icon, brings the window back.

### Changed

- **Updating from Prisme 1**: click **Update** as usual. Prisme 2 replaces Prisme 1 and keeps the models, images and settings; the browser window then hands over to the new window and says it can be closed.
- The phone still uses the web page, and Claude still uses the same local server: the three share one logic.
- `--web` keeps the browser window; on Linux, the desktop window is opt-in with `--qt` (it needs Qt's system libraries).
- After a one-click update, Prisme 2 restarts with its window.
- The program is larger, since it carries Qt: about 60 MB on Windows (11 MB before) and 130 MB on a Mac.

## [1.10.1] - 2026-11-12

### Fixed

- **Closing the window no longer stops a download.** Prisme used to stop a few seconds after its window closed, or 10 minutes after Claude's last request, even in the middle of a model, engine or update download. It now stays open until the download ends.
- **Saving the Settings no longer undoes a model choice.** If a download chose a model while the Settings window was open, **Save** put the old one back; Prisme now asks to reopen the Settings. The settings file is also written in one go, so a power cut can no longer reset it.
- **An unexpected error no longer looks like a crash.** It used to cut the connection, and the window showed "The server is not responding"; it now shows the error.
- **Improve** and **Create** started at the same moment (from Claude or the phone) can no longer run together and overload the graphics card.
- Two requests for the same model at the same moment no longer download it twice.

## [1.10.0] - 2026-11-12

### Added

- **Enlarge**: a finished image ×4 with Real-ESRGAN x4plus (BSD-3-Clause, 67 MB, downloaded at the first click), in a new image that keeps the description and variant. 1280 × 704 to 5120 × 2816 in 14 s on an RTX 4070 SUPER. Refused from Claude, which keeps no access to Prisme's images.
- **Remove models from the app**: a delete button for each installed model in the models window (advanced mode), including files added by hand. Deleted for good, after a confirmation, to really free the space. Refused from the phone and from Claude, during a creation, and while that file downloads.

## [1.9.6] - 2026-11-11

### Fixed

- **The PC no longer freezes during a creation or Improve.** The image engine and the text engine now leave 1.5 GB of the graphics card to the display, which they used to fill up to 0.5 GB. It costs a few seconds at most (Improve with Qwen-Image 2.1's text model: 3.1 s instead of 1.6 s). **Settings → Performance → Keep the PC usable** turns it off.
- The **Connect to Claude** and update banners no longer cover the first message of the feed.

## [1.9.5] - 2026-11-10

### Fixed

- On a phone, the **Connect to Claude** and update banners take the full width again, instead of a narrow circle with one word per line.

### Changed

- Version numbers with a pre-release suffix (such as `2.0.0-beta.1`) are now compared correctly: a beta comes before its final version, so a beta tester is offered the final release.

## [1.9.4] - 2026-11-10

### Added

- **Quit Prisme** in **Settings → Application**, next to **Quit** at the top of the window: it stops Prisme and its engines.
- When an update could not be installed, the next launch says so at the top of the window, with a link to the releases page. The details are in `app/mise-a-jour.log`.

### Fixed

- **Updates never fall back silently to the old version.** Prisme waits for itself and its engines to stop (up to 2 minutes), renames the old program first (allowed even while Claude's MCP server still uses it) and retries for 2 minutes (antivirus, SmartScreen). If it still fails, the leftover `.prisme-maj-*` files are removed and the old version starts again with the error message.
- **One Prisme at a time**: a second launch no longer opens a second window or server. It reopens the existing window, and does nothing when started by an update (`--sans-fenetre`).
- **No more engines left running in the background**: on Windows, `sd-cli` and `llama-server` now stop with Prisme even if it crashes or is ended from the Task Manager (Job object); on Linux and macOS they get their own process group, and on Linux they also stop when Prisme dies. Engines left by a previous session are stopped at the next launch, only if they run from Prisme's own `sd/` or `llama/` folder.
- Closing the window is noticed even when the browser could not tell Prisme (sudden close, crash): after 5 minutes without news from the window, Prisme stops as if it had been closed.
- Mac started from a temporary copy (App Translocation): the update banner explains right away how to move Prisme to Applications, instead of failing on click. The one-click update keeps using the `.zip`.

## [1.9.3] - 2026-11-09

### Added

- **Mac disk image**: `Prisme-macOS-arm64.dmg` opens with Prisme next to a shortcut to Applications: drag one onto the other, like other Mac apps. The `.zip` stays for the one-click update.

### Changed

- **Claude's images apart**: images Claude asks for go to the `images-claude` folder (next to `images`) and no longer appear in Prisme's gallery. Claude can no longer read the images created in Prisme's window, follow a creation started there, or see its description. The MCP server's default `PRISME_OUTPUT_DIR` is now that folder instead of `~/Prisme-MCP`.

### Fixed

- **Mac, Prisme opened from Downloads**: macOS then runs it from a temporary read-only copy (App Translocation), whose path changes after a restart. Prisme no longer writes that path into Claude's configuration and no longer tries to update itself there; it asks you to move Prisme.app to Applications instead.

## [1.9.2] - 2026-11-09

### Added

- **Check for updates now**: Settings → Application has a **Check** button that asks GitHub right away. A new version brings back the update notice, even if you had dismissed it; otherwise Prisme says it is up to date, or that GitHub is not answering.
- `POST /api/verifier-mise-a-jour` (PC only): the same check, with an error when GitHub cannot be reached instead of silence.

## [1.9.1] - 2026-11-09

### Fixed

- **Long creations from Claude**: `PRISME_TIMEOUT` now defaults to 50 s instead of 120 s. Claude stops waiting for a tool after 60 s, so a creation longer than that ended in "Request timed out" with no image and no task id; Prisme now answers in time with a `task_id` that `get_status` turns into the image.

## [1.9.0] - 2026-11-08

### Added

- **Model profiles by hardware**: the models window offers eight profiles (CPU only, 4 to 6 GB, 8 GB, 12 GB and 16 GB cards, 8 GB, 16 GB and 32 GB Macs), each with its size, indicative speed, licenses and a **Recommended for your machine** badge. **Download this profile** fetches the whole set; files already present are only selected, not downloaded again. The catalog lives in `app/modeles.json`.
- **Profiles under permissive licenses only**: the profiles suggested for your machine use FLUX.2 klein 4B, Qwen3 4B and the FLUX.2 small decoder, all Apache-2.0 (commercial use allowed). FLUX.2 klein creates and edits images with a single model, without a vision file. The 12 GB card profile is tested (8 to 10 s per image on an RTX 4070 SUPER); the others stay experimental until tested on their hardware.
- **Other choices**: Z-Image Turbo (Apache-2.0, creation only) and Qwen-Image 2.1 Turbo (8, 12 and 16 GB). Qwen-Image is under a research license (non-commercial): Prisme asks you to accept it before downloading, and the server refuses the download otherwise.
- `GET /api/profils` (PC only, read-only): the profiles, what is already downloaded and the suggested profile.
- **Claude can use Prisme** (MCP): **Connect to Claude** adds Prisme to Claude Desktop and Claude Code in one click, with a copy of their configuration kept. The MCP server is built into the program (`Prisme --mcp`, standard library only, nothing to install) and starts Prisme if it isn't open; Prisme stays open when Claude closes.
- MCP tools: `generate_image`, `edit_image`, `get_status` (long creations return a task id), `list_models`, `list_profiles`, `install_engine`, `download_profile` and `download_model`. It only talks to Prisme on `127.0.0.1` and only edits images from its own folder. Previews for Claude are made without Pillow.
- **Your approval in Prisme's window**: when Claude asks for a profile under a non-commercial license (Qwen-Image) or a model outside the catalog (any `.gguf` or `.safetensors` link), Prisme shows the license or a warning; only your click there starts the download. Models outside the catalog are checked against the checksum given by the site when there is one, otherwise by size.
- `POST /api/generer` accepts an optional `modele`: a drawing model file from `models/`, used for that creation only (for the MCP server's `model` parameter).
- Hardware detection reads AMD and Intel cards too (`rocm-smi`, `/sys` on Linux, the Windows registry, `vulkaninfo`). It only suggests a profile; nothing is sent.

### Changed

- The per-file list moves to **Choose models one by one (advanced mode)**.
- Generation settings follow the chosen drawing model (8 steps and its own sigmas), unless you changed them yourself.
- **Enhance** asks the built-in text engine to answer without a thinking phase, which keeps Qwen3 4B fast.

### Fixed

- Editing an image with models that cannot edit now explains what to do instead of naming a missing setting.
- **Connect to Claude** with the Microsoft Store version of Claude Desktop: Prisme now writes to the configuration that recent versions read (`AppData\Local\Claude-Data`), instead of the older `AppData\Roaming\Claude`.
- The MCP server answers Claude Desktop's `prompts/list` and `resources/list` requests (empty lists) instead of an error.

## [1.8.5] - 2026-11-08

### Added

- The **text engine** (llama.cpp) needed by **Enhance** can be installed from the models window, and **Download all** installs it too. Before, it was only offered in Settings.

### Changed

- **Models window**: the text encoder is now called **Text model**, and each role says what it is for (the text model also powers **Enhance**).

## [1.8.4] - 2026-11-08

### Added

- Each engine file keeps its GitHub API backup link, so no extra request is needed when github.com fails; a `GITHUB_TOKEN` variable, if present, is used for api.github.com only.

### Fixed

- **Sturdier downloads**: when GitHub or Hugging Face answer with a temporary error (504, 503, timeout…) or the connection drops, Prisme tries again by itself, and model downloads resume where they stopped. If GitHub's direct release link keeps failing, the engine is downloaded through the GitHub API instead; the SHA-256 check guarantees it is the same file.
- Clearer message when a download still fails: which server, which error, and to try again later.
- Phone access: a request refused by the PC now always receives its answer, instead of the connection being cut abruptly on Windows.

## [1.8.3] - 2026-11-05

### Added

- **One-click updates**: the new-version notice has an **Update** button. Prisme downloads the new version from its GitHub releases only, checks the SHA-256 published by GitHub, replaces the program and restarts by itself; the open window reloads on the new version. Available from this version on, in the built programs (not when running the Python script).

### Fixed

- Linux and macOS: Prisme can restart right away on the port it just used.

## [1.8.2] - 2026-11-05

### Added

- **Recommended models adapted to the machine**: Prisme reads the memory (graphics card, RAM, or a Mac's shared memory) and recommends light versions when it's tight (about 10.7 GB instead of 14.7 GB). This avoids freezes and slowdowns, for example on an 18 GB Mac. A light vision file (Q8_0) joins the catalog.

### Changed

- A downloaded model is now selected right away in the settings.

### Fixed

- **The computer stays usable during a creation**: the engines run at a lower priority and leave one processor core free. Creation speed is unchanged when nothing else is running.

## [1.8.1] - 2026-11-05

### Changed

- GitHub builds now install the image engine over https on each system, to catch this kind of problem before a release.

### Fixed

- **macOS (and some Linux systems)**: downloads of the engine, the models and the version check failed with `CERTIFICATE_VERIFY_FAILED`. Prisme now loads the system's certificates when its bundled Python finds none.
- English interface: no space before punctuation anymore.

## [1.8.0] - 2026-11-05

### Added

- **English interface**: Prisme follows the device's language (English, or French on French devices) and the language can be chosen in **Settings → Application → Language**. The phone connection page follows the phone's language.
- Sizes, dates and times are shown in the chosen language.

## [1.7.0] - 2026-11-05

### Added

- **AMD and Intel graphics cards on Windows**: without the NVIDIA driver, Prisme installs the Vulkan engines (about 70 MB). `PRISME_ACCELERATION=cuda` or `vulkan` forces a choice.
- **Model downloads in the app**: **Download the models** fetches official, general-purpose models from Hugging Face, resumes interrupted downloads, checks each file's SHA-256, picks the models in the settings and applies the right generation settings.
- **New version notice**: once per launch, Prisme asks GitHub for the latest version number. It can be turned off in the settings.

### Changed

- The writing area resizes with the window.

## [1.6.0] - 2026-11-05

### Added

- **Light and dark themes**, chosen in the settings or following the system.
- Welcome screen with example prompts.

### Changed

- **Conversation layout**: the writing area is at the bottom and your creations appear above it, like a chat. Enter creates, Shift + Enter adds a line.
- Image tools (edit, reuse, copy, save, delete) appear when hovering an image.
- Plainer wording.
- **Phone layout**: one-line writing area, format and number of images in the options panel, swipe in the viewer, no more horizontal overflow on small screens.
- The phone connection page matches the new look.

## [1.5.0] - 2026-11-04

### Added

- **macOS (Apple Silicon) and Linux versions**, with their official Metal and Vulkan engines.
- Links to recommended official models in the settings and the README.
- Missing Linux libraries are reported with the command to install them.
- Tests on Windows, macOS and Linux; GitHub builds every version.

## [1.4.0] - 2026-11-04

### Added

- Connect a phone by typing only the address: the phone shows a 4-digit code, approved on the PC.
- **Quit** button, and Prisme stops a few seconds after its window closes.

## [1.3.1] - 2026-11-04

### Added

- Logo on the splash and loading screens.

## [1.3.0] - 2026-11-04

### Added

- Engines installed automatically from pinned official releases, verified by SHA-256: only the program and the models need downloading.
- Built-in prompt enhancement with llama.cpp, without Ollama.

## [1.2.3] - 2026-11-04

### Changed

- New logo.

## [1.2.2] - 2026-11-04

### Added

- Automated tests and documentation.

## [1.2.1] - 2026-11-04

### Added

- MIT license.

### Security

- Security hardening.

## [1.2.0] - 2026-11-04

### Changed

- Prompt enhancement adapted to image edits.

## [1.1.0] - 2026-11-04

### Added

- Prompt enhancement with a local language model.

## [1.0.0] - 2026-11-04

### Added

- First version: create and edit images locally with stable-diffusion.cpp, history, settings, LoRA and phone access.

[Unreleased]: https://github.com/d3Ita/prisme/compare/v2.5.1...HEAD
[2.5.1]: https://github.com/d3Ita/prisme/releases/tag/v2.5.1
[2.5.0]: https://github.com/d3Ita/prisme/releases/tag/v2.5.0
[2.4.2]: https://github.com/d3Ita/prisme/releases/tag/v2.4.2
[2.4.1]: https://github.com/d3Ita/prisme/releases/tag/v2.4.1
[2.4.0]: https://github.com/d3Ita/prisme/releases/tag/v2.4.0
[2.3.0]: https://github.com/d3Ita/prisme/releases/tag/v2.3.0
[2.2.1]: https://github.com/d3Ita/prisme/releases/tag/v2.2.1
[2.2.0]: https://github.com/d3Ita/prisme/releases/tag/v2.2.0
[2.1.3]: https://github.com/d3Ita/prisme/releases/tag/v2.1.3
[2.1.2]: https://github.com/d3Ita/prisme/releases/tag/v2.1.2
[2.1.1]: https://github.com/d3Ita/prisme/releases/tag/v2.1.1
[2.1.0]: https://github.com/d3Ita/prisme/releases/tag/v2.1.0
[2.0.1]: https://github.com/d3Ita/prisme/releases/tag/v2.0.1
[2.0.0]: https://github.com/d3Ita/prisme/releases/tag/v2.0.0
[1.10.1]: https://github.com/d3Ita/prisme/releases/tag/v1.10.1
[1.10.0]: https://github.com/d3Ita/prisme/releases/tag/v1.10.0
[1.9.6]: https://github.com/d3Ita/prisme/releases/tag/v1.9.6
[1.9.5]: https://github.com/d3Ita/prisme/releases/tag/v1.9.5
[1.9.4]: https://github.com/d3Ita/prisme/releases/tag/v1.9.4
[1.9.3]: https://github.com/d3Ita/prisme/releases/tag/v1.9.3
[1.9.2]: https://github.com/d3Ita/prisme/releases/tag/v1.9.2
[1.9.1]: https://github.com/d3Ita/prisme/releases/tag/v1.9.1
[1.9.0]: https://github.com/d3Ita/prisme/releases/tag/v1.9.0
[1.8.5]: https://github.com/d3Ita/prisme/releases/tag/v1.8.5
[1.8.4]: https://github.com/d3Ita/prisme/releases/tag/v1.8.4
[1.8.3]: https://github.com/d3Ita/prisme/releases/tag/v1.8.3
[1.8.2]: https://github.com/d3Ita/prisme/releases/tag/v1.8.2
[1.8.1]: https://github.com/d3Ita/prisme/releases/tag/v1.8.1
[1.8.0]: https://github.com/d3Ita/prisme/releases/tag/v1.8.0
[1.7.0]: https://github.com/d3Ita/prisme/releases/tag/v1.7.0
[1.5.0]: https://github.com/d3Ita/prisme/releases/tag/v1.5.0
[1.4.0]: https://github.com/d3Ita/prisme/releases/tag/v1.4.0
[1.3.1]: https://github.com/d3Ita/prisme/releases/tag/v1.3.1
[1.3.0]: https://github.com/d3Ita/prisme/releases/tag/v1.3.0
[1.2.3]: https://github.com/d3Ita/prisme/releases/tag/v1.2.3
[1.2.2]: https://github.com/d3Ita/prisme/releases/tag/v1.2.2
[1.2.1]: https://github.com/d3Ita/prisme/releases/tag/v1.2.1
