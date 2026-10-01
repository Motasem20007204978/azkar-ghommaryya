# Development Journey — أذكار الشاذلية

A reflection on building this Azkar (Islamic devotional-text) app, reconstructed from 28 commits
(June 17 – Aug 16, 2026), 391 files touched, ~13.1k insertions / ~6.2k deletions, and the AI
pairing sessions along the way.

---

## 1. The shape of the project

**أذكار الشاذلية** is a Python mobile app delivering the daily azkar, awrad, and hikam of the
Shadhiliyya order: a home screen with quick-access cards, a tap-to-count dhikr/tasbih reader,
prayer-time calculation, favorites, and a settings/theme system. It shipped as a small, dense
project — 28 commits, but a full framework migration and a from-scratch rewrite hide inside that
count.

| Period | Commits | What was happening |
|---|---|---|
| June 17 – Jul 16 | 8 | Kivy/KivyMD prototype: Arabic shaping, custom assets, tasbih screen |
| Jul 22 | 3 | **The pivot** — Flet port written, Kivy/KivyMD removed entirely, project flattened |
| Aug 1 | 11 | Feature sprint on the new Flet base — nine screens/features in one day |
| Aug 11 – 16 | 6 | Content model rework (JSON+sync), Android build pipeline, polish |

## 2. The framework pivot — the most important decision in the project

The project didn't start as a Flet app. `b9a2465` (June 17) is a **Kivy** app, and the next
seven commits build it out: a dark green/gold/beige theme, Buildozer Android packaging, a
redesigned tasbih screen, and — per project memory — a real fight to get Arabic to render at
all. Kivy/SDL2 does neither text shaping nor RTL by default, so [[arabic-rendering-kivy]] records
a three-part workaround (Amiri font override, `arabic-reshaper`+`python-bidi` reshaping, an
`on_text`-hook auto-reshaping `ArabicLabel`) that had to be built by hand and applied to every
label. Custom asset generation (SVG→PNG via svglib/pycairo, a two-background alpha-recovery trick
because `renderPM` can't emit transparency) and a KivyMD install quirk (the sdist silently drops
`.kv` files under `uv pip install`, requiring a raw-pip force-reinstall) round out a picture of a
framework that was fighting the developer at every layer for something as basic as displaying
Arabic text and packaging an APK.

Then, on **July 22**, three commits in one day rewrite the whole thing:
`c8078d9` "Add Flet port," `1ffb53f` "Add adhan-based prayer time calculation," and `798b8b2`
"Remove Kivy/KivyMD; flatten Flet app to project root." That's not a gradual migration — it's
build the replacement, validate it, delete the old one, same day. Flet (Flutter-backed, Python
native) gets RTL and font shaping essentially for free, which is presumably exactly the pain
point that triggered the switch — the project had already spent real effort solving Arabic
rendering by hand once and chose not to keep paying that tax. Cutting losses on a working-but-
wrong foundation once a better one is proven, rather than incrementally patching the original
framework forever, is the kind of call that's easy to justify in hindsight but requires
confidence to make in the moment.

## 3. Feature build-out on the new base

August 1 is the standout day: 11 commits landing Favorites, a generic tap-to-count dhikr reader,
a switchable theme system, a Settings screen, a redesigned Home screen (left-side menu, 2-row
prayer grid, chapterized hikam), quick-access customization (editor + repository pattern), an
الأحزاب والوظائف section, and RTL layout fixes for list icon/chevron placement — all wired
together into `main.py` by the end of the day. That density is only possible because the Flet
port had already absorbed the hard platform-compatibility problems the week before; once the
foundation stopped fighting back, feature velocity jumped an order of magnitude.

The subsequent two weeks (Aug 11–16) shifted from screens to *data and delivery*:
- `3bc9dd3` "Move content to JSON with gist-backed sync and versioning" — azkar/adhkar text
  moved out of Python source into versioned JSON pulled from a GitHub Gist, so content updates
  no longer require an app release.
- `cf393de` "Persist azkar-menu tap progress across restarts within the same day" — a real UX
  behavior (daily counters that reset at day boundaries, not on app restart).
- `be89e2b` "Route today's wird and favorites to their real content readers" — closing the loop
  between navigation and the new content model.
- `5d0bdb9` "Configure Android build pipeline (flet build apk/aab)" and `bc90cd8` "Lazy-import
  routes and content_sync to cut cold-start import cost" — packaging and startup-time work,
  mirroring the same category of problem solved the hard way on the sibling
  quran-center-management project.
- `e4d72ad` "Add Google Drive-based update checker" — an in-app updater, again echoing a pattern
  already proven out elsewhere.

## 4. Backend/architecture experience

This app has no database — content is flat JSON, state is local preferences — so the
architectural bar is deliberately lower than a multi-role synced system. That restraint shows up
directly in project memory: [[feedback-code-principles]] records a standing instruction to apply
SOLID/clean-code principles by default, but with an explicit carve-out *not* to invent
architecture the project doesn't need — "this app has no DB — persistence is flat JSON," so no
DB engine pooling or layered repositories should be added just because a sibling project has
them. That's a deliberately calibrated stance: hold code quality to a real standard, but size the
architecture to the actual problem rather than importing patterns wholesale from a bigger,
different project.

The repository-pattern usage that *is* present (`bf3a23a` "Add quick access customization
(editor + repository)") was applied where it was genuinely warranted — user-editable, persisted
configuration — not reflexively.

## 5. Frontend/platform experience

Two back-to-back framework generations of platform pain, each documented rather than worked
around blindly:

- **Kivy era**: hand-rolled Arabic shaping across every widget, a from-scratch SVG asset
  pipeline with a specific alpha-recovery trick (`renderPM` can't emit alpha, so RGB is solved
  algebraically from renders against two background colors), and screenshot-testing gotchas
  (`export_to_png` is GL-flaky, splash-screen navigation races against a `Clock.schedule_once`
  timer) — the kind of low-level friction that eventually motivated the Flet pivot.
- **Flet era**: config verified key-by-key against the *actually installed* `flet-cli==0.86.0`
  API rather than trusted from an existing reference — [[project_flet_android_build]] notes a
  "known-good" pattern copied from another project didn't match this flet-cli version (no
  `android_manifest_path`, no manifest-merge step exists in this version), and the config was
  corrected against source rather than left in a subtly-wrong state. The same memory is honest
  about what's *not* verified: the Android build is "config-verified but not output-verified"
  because the Flutter SDK isn't installed locally — a real, stated limitation rather than an
  assumed success.

## 6. Working with AI on this project

The retained project memory again shows a collaborative-but-verifying working style, consistent
with the sibling quran-center-management project:

- **A copied "known-good" pattern was checked, not trusted.** The Flet Android build config
  memory explicitly says a reference pattern from another project didn't match the installed
  `flet-cli` version, and the fix was to verify every config key against the library itself
  rather than assume portability between projects.
- **A standing code-quality instruction was given after watching AI do a narrow, correctness-only
  pass.** [[feedback-code-principles]] was recorded specifically after "a lazy-import/performance-
  checklist pass" — the user's takeaway was that functional/perf correctness alone wasn't
  enough, and structural quality (SRP, coupling, layering) needed to be a default lens, not an
  occasional ask.
- **That same instruction was immediately bounded**, in the same memory, against over-applying
  it — no inventing DB-style architecture for a JSON-backed app. That pairing (raise the bar, but
  scope it to the actual project) is the same "don't design for hypothetical future requirements"
  judgment visible in the framework-pivot decision itself: solve the real problem, not the
  general one.
- **Unverified claims are flagged as unverified, not smoothed over.** Rather than reporting the
  Android build as "done," the memory states plainly that it's config-checked only because the
  build has literally never been run to completion locally (no Flutter SDK) — a preference for
  an honest, partial status over an inflated one.

## 7. Overall arc

1. **Mid-June – mid-July** — build a working Kivy prototype, discover that Arabic RTL rendering
   and Android packaging are going to be a permanent tax on that framework.
2. **July 22** — cut losses in a single day: port to Flet, delete Kivy/KivyMD entirely, don't
   carry the old workarounds forward.
3. **Aug 1** — a single-day feature sprint (9+ features) that was only possible because the new
   foundation stopped fighting back.
4. **Aug 11–16** — move from "screens exist" to "content and delivery are real": versioned JSON
   content synced from a Gist, day-boundary-aware progress persistence, an Android build
   pipeline, an in-app updater, and startup-time optimization — the same maturity curve seen on
   the sibling project, compressed into a much smaller, more focused app.
