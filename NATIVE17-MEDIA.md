# Native17 media, story and voice reference implementation

Based on signed Native16 commit 116dd2f1ab5c29bf551bfaa376cca239b98eef7b plus the unpublished centered-emoji patch from 13add8416367f793b38940b20327f8cc1c36f42b.

Scope: the 84 media/story reference items, the seven-choice attachment screenshot and the 50 music/voice items listed in the conversation. This is an implementation and verification record, not physical-phone acceptance.

## Implementation mapping

- Media 1–14: compact photo/video cards, hidden photo/video names and storage paths, sanitized document basenames, existing 2x2 albums, existing transfer retry and stable virtual rows. New video encrypted thumbnails and duration hints use the existing optional thumbnail envelope. Existing photos and videos without new metadata retain a safe fallback.
- Media 15–29: existing full-screen album/photo gesture engine retained; new black frameless surfaces, bounded original-file read and cached ciphertext remain. User's existing blur preference is preserved. Unedited photo Apply returns the exact File, without recompression; explicitly edited photos use the established high-quality export.
- Media 30–39: existing full-screen player with seek/time/rates, pause and control auto-hide retained and restyled; real video-cover extraction added; closing still aborts/revokes the active media. No guarantee of zero buffering on physical networks.
- Media 40–50: existing consent-based OpenStreetMap cards and external map opening retained; raw coordinate text removed. Live location stays inside the existing Konum flow rather than adding an eighth tile. Bundled PDF.js generates PDF first-page previews locally; document bytes are never sent to an online preview service. Unsupported documents keep a file-type card.
- Media 51–64: existing encrypted story cover rail, seen state, actual-ready receipts, hold/pause, gesture navigation, replies and expiry cleanup retained. Black contain-fit media and compact reply/control surfaces added.
- Media 65–78: compact image-editor tool icons, all tools initially closed, real image filter thumbnails with original option, collapsible audience/duration settings, caption and share controls. Existing 6/12/24/48-hour choices retained. Existing server story limit is 8 MB and is not silently increased.
- Media 79–84: narrow viewport styling, bounded preview caching, source identity guards, async stale-result protection, current view-once and encryption restrictions retained. Profile/PIN/calculator/identity keys are not migrated.
- Attachment screenshot: exactly Galeri/Kamera/Konum/Kişi then Belge/Anket/Etkinlik; automatic native recent-media request with normal permission flow, photo/video thumbnails and video duration, explicit multi-select staging. Removed limit/help/header clutter and duplicate live-location tile.
- Audio 1–15: one-file music review before normal encrypted queue submission, local listening and optional caption, compact named document card distinct from microphone recording, full-screen local audio playback. Music files are not recompressed simply to send them.
- Audio 16–33: hold gesture, upward lock, sideways discard, release-to-send only when unlocked, explicit send when locked, inline review instead of a dialog, pause/preview/resume, real recorder state and microphone cleanup. Late permission and room/session changes still cannot send an old recording.
- Audio 34–42: actual waveform and position persistence retained; exactly 1x/1.5x/2x; one media source at a time; bounded persistent audio band survives chat replacement, reattaches on return, and stops on account lock/deletion/call. No storage paths in voice cards.
- Audio 43–50: local audio selection, preview, segment and volume controls, composited soundtrack export into the existing encrypted story upload, replacement/removal and retained original. Photo and video are supported. The result must still fit 8 MB; an oversized export asks for a shorter segment instead of secretly lowering quality. No WhatsApp commercial music catalogue integration or licensing is claimed.

## Cleanup

Removed the obsolete particle/choreography engine and competing emoji replay rules in the pending emoji patch. Consolidated attachment/recorder styling in reference-media.css, removing about 8 KB of obsolete matching rules from style.css. Kept the functioning crypto, PIN, calculator, calls, transfer and gesture engines; did not remove tests or bypass failures.

## Evidence before CI

- Complete Node regression: 820/820 passed.
- Real Chromium: music composition produces decodable WebM from a local photo; actual PDF page rendering; real MediaRecorder pause/preview/resume and track release; audio continuity and lock cleanup; seven-tile panel and responsive layout.
- Affected existing real-browser suites rerun successfully for attachment staging/authorization, media editor and JPEG/video exports, photo viewer gestures, video player lifecycle, stories, emoji acknowledgement/security, unchanged image byte identity, voice playback, and two-account encrypted UI integration.
- Build metadata/source identity unit tests: 23 passed.
- Broad local run initially recorded 95/110 passing groups; stale UI assertions were fixed and rerun, without deleting those tests. Three WebRTC connection suites cannot gather ICE candidates in the local restricted network. Java compiler groups cannot run because this local image has only a JRE. CircleCI must run every mandatory group using its full Android/JDK/browser environment before build/signing.

CircleCI first complete run: 117/118 groups passed. The remaining admin query-budget test also counted periodic background queries on its shared SQLite connection. The counter is now scoped to the full authenticated HTTP request using a ContextVar, preserving the <=10 SELECT budget, exact response comparison and unauthorized-access assertion. A deterministic 12-query background probe verifies that unrelated work cannot inflate the request count. No test or threshold is disabled.

## Release boundaries

Version code 17; com.fs.mesajlasma and gm-release preserved. Signer compares the previous actual Native16 APK and the fixed certificate SHA256 before exposing a new APK. No live data migration, signing-key creation, SMTP change, admin credential change or provider storage deletion is performed by this UI release. Live service health still advertises stories-v1, view-once-v1 and durable media support. Physical Android, two-phone/provider, permission and codec acceptance remains to be performed on devices.
