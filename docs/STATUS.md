# Status: what is done, what was tested, what was not

Every number below came from a command run in the build sandbox on 24-25 Nov 2026
(Python 3.12, FFmpeg 6.1, Node 22, headless Chromium; **no internet**, so no live API was ever called).


## 30 Nov verification update (supersedes older live-service and long-form notes where applicable)

- Main inspected at `3b2da7cdb3219535b260eeba2fc306cc7d9a223c`: Unicode title tokenization and three-word thumbnail lint are present. Four isolated checks of the copied tokenization function passed locally (Hindi, Urdu, English); full CI at this head was not established.
- [Hindi Shorts workflow 46142201473](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46142201473), 28 Nov: the generation job completed successfully, 58 regression tests passed, Piper installed/cache restored, generation returned `awaiting_approval`, and preview/state steps passed. This is workflow evidence, not a human playback or quality approval.
- That run had no Pexels API key or explicit Gemini TTS/image model configured. Do not describe its visuals as verified live Pexels footage or its narration as verified premium Gemini TTS. A real playable sample and its creative quality still need review.
- Current generation workflow includes separate Hindi Shorts and English long-form profiles; this does not establish a successful English long-form end-to-end run. No public YouTube posting is authorized here.
- Multilingual title/thumbnail regression test passed in [CI run 46456335260](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46456335260), at head `eab9639fc059b47b2a45f77d506b461fe9dd8991`: 156 tests, all passed (110.235 s). This includes the new SEO assertions, but not the subsequent native media changes.
- Subsequent development changes normalize malformed native media JSON/base64 and invalid/truncated speech WAV into recoverable `MediaError`; two new mocked regression tests added. Both media regression tests passed in [CI run 46468473929](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46468473929), head `8543bcc9792d9db64ce86066368b40a258709502`: 158 tests passed in 120.053 seconds. No live provider or playable sample quality was verified by these changes.
- Next development change: whole-narration fallback on native media errors, using a separate directory and offline provider for every sentence, with explicit voice source stored in the review queue. Two mocked regression tests passed in [CI run 46470432858](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46470432858), head `da57e988ec7bcb19669897902edacea64db89801`: 160 tests passed in 94.491 seconds. Premium TTS remains opt-in; no model or credentials changed.
- Stock search and file selection prefer landscape for English long-form and portrait for Shorts, with alternate orientation fallback. [CI run 46473153300](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46473153300) passed 162 tests on PR #2 head `dd663b1941e0393fa9deab301327b6e4d7acdce4`; merged into main as `9f4d64316999b17862ff8b2d0702c2fe94ec7183`.
- Next development change: optional `CHARACTER_LOCK_V1_PATH` for the local CLI preview profiles supplies the same explicitly selected reference to every native image request, records reference-shot count, normalizes reference images to JPEG, and skips native shots when a configured reference is missing or invalid. Two mocked tests added; CI pending. The actual approved asset is not available or verified, no user image was uploaded, and hosted runner reference provisioning is not configured. This is not proof of visual identity matching or 3D animation. Native image generation remains opt-in and may incur costs; no provider or paid flag enabled.

- Cinematic motion update: eased zoom-in, zoom-out and pan for still frames, preserving 30 fps and shot duration. Six standalone FFmpeg renders of the matching filter expressions (three motions each in 180x320 and 320x180) succeeded locally and ffprobe confirmed 30 frames and correct dimensions in each. Added a repository integration test; new full CI pending. This is 2D camera motion on stills, not true 3D animation or a quality-approved video.

- [CI run 46486070679](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46486070679), head `367aab9a5aa7b0a6465752f2f94355ef55e48c90`: all 165 tests passed, including fixed-reference mocks and eased motion FFmpeg integration. Subsequent changes add original bass suspense accents at spaced scene boundaries, mixed into ducked background music, and brief dip-to-black transitions at selected cuts without changing shot duration. Two additional render/audio tests added; CI for these changes pending. No human sound or visual quality review performed.

- Caption update: word groups stop at sentence boundaries and narration gaps, including Hindi danda and Urdu question punctuation; English long-form uses wider, calmer highlight groups while Shorts retain pop animation. Two new subtitle regression tests added. Word timing is still estimated, not speech-aligned. CI pending; no claim of human readability or retention improvement yet.

- Storytelling update: Hindi hooks now receive language-aware heuristic scores instead of an English-only word count. Hook selection prefers candidates of at most 30 words; all candidate hooks are included in banned-topic checks. Shorts prompt asks for a concrete mystery in the first 2–3 seconds, progressive clues and no filler. Three new regression tests added. CI pending. Hook score is not a measured retention forecast; live audience data and editorial review remain necessary.

- [CI run 46488450788](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46488450788), head `677366084dc3ccda3bd4d97568e4a2de688d0077`: all 172 tests passed, including scene sound accents, dip transitions, caption style and Hindi hook scoring. Subsequent SEO changes use Unicode-aware query tokens and ignore empty/generic-only queries; thumbnail text fitting now limits both width and height in both video formats. Two new regression tests added; CI pending. These are packaging checks, not evidence of higher click-through rates or search ranking.

- [CI run 46489158222](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46489158222) succeeded on head `54ae4ed0446be57e3eb35926a9eb6ff8506d1f17`: 174 tests passed. Subsequent updates deduplicate retention records and exclude demo, nonfinite and zero-view data; structure and visual-style preferences now use measured trait rankings when available, preserving exploration. Competitor discovery can rank observed views relative to a same-channel search sample of at least five videos, not a representative channel baseline. Urdu topic novelty uses Unicode tokenization. Three mocked regression tests added; CI pending. No live channel analytics, competitor data or retention improvement established by this change.

- Mobile dashboard update: per-profile queue filtering and generation controls, actual voice source and character-reference shot metadata, explicit preview confirmation, no approve button for missing/unsafe preview URL, and legacy-only non-demo sample control. Two JS helper tests and updated mocked mobile-browser test added; execution pending. Dashboard UI does not authorize public posting or prove real YouTube uploads.

- [CI run 46489982327](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/46489982327), head `f4f470eca63ea8aeb980e15eb0bc4fcb2f15cd51`: 177 Python tests passed, including analytics ranking and sample filtering. Dashboard JavaScript and browser tests were not part of that run. CI now includes Node 22 helper checks and Playwright mobile browser smoke checks using mocked GitHub responses; their first results are pending. Live media and channel upload remain unverified. The available GitHub connector does not expose workflow dispatch; the dashboard/Actions UI supports preview generation after a verified merge.

## Test evidence
| Check | Result |
|---|---|
| Python unit/integration tests (`python -m unittest discover -s tests -t .`) | **122 passed**, 0 failed (4 of them render full 1080p videos, ~3 min total) |
| Dashboard helper tests (`node tests/dashboard_lib.test.js`) | **10 passed** |
| Dashboard in headless Chromium, 390 px phone viewport, mocked GitHub API (`python tools/dashboard_smoke.py`) | **passed**: renders, XSS payload inert, unsafe `javascript:` URL refused, Approve/posted/settings/demo send the exact expected requests, public-publishing button locked, no JS errors, no overflow at 360 px |
| 5 workflow files | **parse as valid YAML** only; never executed |
| End-to-end demo through the real CLI (`python -m autopilot generate --demo`) | **passed**: 1080x1920 H.264+AAC, ~37 s, 2.5 MB, captions, thumbnail, queue entry. ~60 s on 1 CPU |

## Completed and tested (against fakes / local FFmpeg)
Settings + validation, publish guard (manual / private / scheduled, both-flags rule, daily cap), scheduler (timezones), state store with secret-redacting log,
Gemini client (retry, model fallback, header-only key), script validation + repair loop + hook scoring, novelty filter, swipe ranking via the installed skill,
voice licence allow-list, sentence timeline, footage selection + people filter + attribution, FFmpeg music, animated ASS captions, segment/grade/mix/duck/loudnorm render,
bitrate cap, thumbnail, title/thumbnail lint, tags, description, chapter validator, YouTube REST client (token refresh, resumable upload, thumbnails, stats, analytics, retention, comments),
retention report, insights, audit, comment triage, sample-approval and public-switch gates, doctor.

## Written but NOT tested against the real service
- **Gemini**: prompts, JSON-mode behaviour, the default `-latest` model names, free-tier limits on your key.
- **Pexels**: real search results, how often the people filter rejects or lets through a clip, download of the chosen file.
- **Piper**: CLI flags (`--model --data-dir --download-dir --output_file`), first-use voice download, whether `en_US-john-medium` exists, voice quality.
- **YouTube**: OAuth refresh, resumable upload, `thumbnails.set` (may need a verified channel), Analytics/retention response shapes (built from the docs and mocked).
- **GitHub Actions**: all five workflows (release creation, `GITHUB_TOKEN` permissions, state commit/rebase races, cron, Pages deploy), and the bootstrap unpack.
- **Dashboard against the real GitHub API**: CORS and fine-grained-token behaviour, video playback of release assets on Android Chrome.
- **Runner time**: unknown; expect a few minutes.

## Not built (honest gaps)
- **Long-form videos.** The pipeline refuses `content.mode = long` and logs why. Needs minute-scale pacing, chapters generation and a different script prompt.
- **yt-shorts clip extraction** from long videos. Only the Short *rules* are used.
- **yt-chapters generation.** Only the rule validator exists.
- Posting comment replies (drafts only, by design). Word-level caption timing from audio (it is estimated per sentence).
- An independent code review. Content-quality evaluation: nobody has watched a real Gemini-written, Pexels-illustrated video yet.

## Known risks
1. **Monetisation.** An automated daily template-like horror channel is the pattern YouTube's 2026 guidance targets. See POLICIES.md.
2. **API audit.** Until it passes, API uploads are forced private, so manual mode is the real path.
3. **Public repo.** Scripts, queue and logs are public; secrets are not.
4. **Pexels people filter** is a heuristic on the URL slug.
5. **Dashboard token** lives in browser storage on your phone.

## Bugs found and fixed during the build (so you know the checks are real)
Wrong JSON key from the swipe skill; 127 MB demo video (27 Mbps grain) now capped at 5 Mbps; a commented-out thumbnail call (caught by running the tests,
now guarded by an output check); captions burned into thumbnails; clipped nav tab on narrow phones; queue ordering depended on array order; misleading "pull down to refresh" copy.

## 3 Dec 2026 development receipt

- Re-inspected the default `main` README and STATUS plus the open development PR branch. PR #3 remains the only open PR returned by the repository-scoped search; PR #1 was not returned as open.
- Fixed a concrete invalid-reference recovery gap in `autopilot/cinematic_media.py`: Pillow/parser `SyntaxError` is now handled alongside filesystem and image validation errors, so a malformed configured character reference returns licensed-media fallback instead of aborting generation.
- Added `tests/test_character_reference_recovery.py`, a mocked regression test that forces `Image.open` to raise `SyntaxError` and asserts the AI-image provider is not called, fallback slots remain empty for licensed-media selection, and a warning is logged.
- Change commits on the existing PR branch: `22644d80` (fix) and `43aae6af` (regression test). No force push and no new PR.
- **Verification state:** test added but not executed in this environment; CI for the new head is pending/not yet inspected. This is not evidence of a real provider call, character asset availability, or a playable video. Public publishing remains locked.


## 3 Dec 2026 — native speech contract repair (PR #3)

- Fresh PR-head inspection found two escaped-string regressions in `autopilot/cinematic_media.py`: the TTS prompt contained a literal backslash-n rather than a line break, and the PCM sample-rate regex matched a literal backslash-d rather than digits. This could skip the intended sample-rate validation and send a malformed prompt.
- Corrected both source expressions and added `tests/test_cinematic_media_contract.py`: mocked PCM responses verify a 24 kHz WAV is written and a 16 kHz response is rejected. These tests are committed but have **not yet been executed** in this run.
- Commits on the existing PR branch: `b6015b7b`, `7bb3b0c6`, `cd567c55`. Existing PR #3 reused; no new PR or force push.
- The previously inspected PR-head CI run `47000648210` succeeded before these commits; it does not validate this new head. Fresh CI is required. No live TTS provider call, voice-quality check, playable preview, or publishing action occurred.


## 3 Dec 2026 — CI regression fixture correction (PR #3)

- Fresh CI run [47025523776](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/47025523776) failed in test_pcm_sample_rate_is_parsed_and_written: the test fixture used escaped text \\x00\\x00 instead of two actual zero bytes, so the generated WAV contained 9,600 frames rather than the asserted 2,400. The failure was in the test fixture, not evidence of a provider failure.
- Corrected the fixture to use actual PCM zero bytes and assert the actual newline in the narration prompt. The 16 kHz rejection fixture was corrected too.
- Commit: 9215e7c0 on the existing PR #3 branch. No new PR, no force push.
- Verification state: corrected test has not yet been executed; a fresh CI run for the new head is required. This does not verify a live TTS provider, audio quality, playable preview, or character asset. Public publishing remains locked.


## 3 Dec 2026 — fresh PR CI and production queue verification

- Current open development PR is #3 at head `cce6ffa2e33aeb6d242176efa84f39cc3176923c`; its current CI run [47033932866](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/47033932866) completed successfully. All listed steps passed: Python unit suite, dashboard helper tests, Playwright install and mocked mobile dashboard integration. This validates the current PR head, including the corrected speech test fixture; it is not a live provider or human playback test.
- Current `main` is `63c7c0419af1627f5493bd19d6fc167b3a05ec25`. Its latest scheduled generation run [47020764229](https://github.com/shani001223-droid/youtube-autopilot-ai/actions/runs/47020764229) completed successfully at the workflow level, but the Generate step emitted `STATUS=skipped`; the workflow skipped preview upload. CLI reason in current source: review backlog limit reached. Existing pending preview must be reviewed/rejected before another scheduled generation is admitted.
- The existing Hindi preview [preview-20261201-213201-1c17](https://github.com/shani001223-droid/youtube-autopilot-ai/releases/tag/preview-20261201-213201-1c17) is a real 1080x1920, 49.37-second MP4 with audio, 8,285,479 bytes. Its recorded voice source is `espeak_preview`, not Piper or Gemini TTS. Footage log records 0 moving clips, 4 animated Wikimedia Commons photos and 1 original illustration; Pexels key was absent. Do not describe it as live Pexels footage or a premium voice sample.
- Source inspection confirms the `english_long` profile and 1920x1080 render path exist in code and workflow configuration, but no successful English long-form end-to-end run is evidenced. The checked-in `docs/STATUS.md` older section claiming long-form is not built is stale relative to this code; implementation presence is not end-to-end proof. README also still describes the original single horror/mystery Shorts product.
- PR #3 remains open and mergeable; it is not merged. No public publishing, credential, secret, or paid-service settings were changed. Character Lock V1 image itself remains unprovided/unverified.
