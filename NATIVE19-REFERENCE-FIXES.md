# Native19 reference fixes — awaiting full CI and physical acceptance

Built on Native18 main cf523f93250773875797477fd6c95e207e2a034f. Apply Native19-reference-fixes.patch.gz after the Native18 signing baseline overlay. Existing package, PIN, calculator, data and encryption keys are preserved; no live database or server migration is included.

The completed 49-item implementation and acceptance matrix is in REFERENCE-49-ACCEPTANCE.md. A second verified overlay, Native19-reference49-completion.patch.gz, is applied after the original Native19 overlay.

## Changes
- Voice: permission-time release retains a visible locked recording, requires explicit send, clears failed controllers for retry, preserves cancellation and prevents duplicate send. Hidden recording buttons now actually remain hidden. Native permission interruption does not discard the still-pending permission session.
- Camera: ContentProvider honors requested projection and column order, including size-only queries. Camera bytes are read into a real File without recompression before size validation; empty files and actual over-limit files have distinct errors. The real 50 MiB server limit remains. Actual oversized camera files now have explicit lossless PNG / optional HD JPEG preparation, preserving the original and retaining the server limit.
- Calls: transparent control container, separate round buttons, centered unboxed name, existing 10-second/tap toggle extended to header/name. Contain-fit movable local image retained. The remote call stream is not re-encoded by this UI change.
- Chat: sticky-bottom survives media measurements; manual upward scrolling disables following. Older messages load on upward scroll with concurrency guard and anchor preservation, replacing the older-messages button. Tapping the jumped-to reply target returns to the saved response position.
- Media: authorized older media metadata extends the active viewer without sparsely inserting records into chat pagination. Mixed photo/video navigation, proper video disposal, compact sender/time header and inline encrypted reply/reaction controls. Visible photo/video file names removed from library cards; document basenames retained. Existing view-once restrictions and authorization retained.
- Stories: four real audience radio rows in a bottom sheet, existing close-friend/exclusion recipient logic retained; compact music/edit controls and fullscreen editor, existing captions, filters, duration, media fit and story reply behavior preserved.
- Android 13+ media selection uses the system photo picker with document-provider fallback.

## Verification
- 37 initial focused Node tests passed, including actual application composer + VoiceRecorder integration, permission release/denial/cancel, explicit send and track cleanup, gallery extension, gestures and video helpers.
- 14 source-identity tests passed. Changed JavaScript parses; Python browser suites compile.
- Broad local Node run exposed missing pinned emoji archives; those assets are restored and hash-checked by mandatory CircleCI setup. The initial broad run also caught an unhandled close action, which was corrected and re-tested. No suite was disabled.
- This local image has no executable Chromium binary and its browser download returned HTTP 403. Real Chromium suites, native Java compilation and full regressions remain mandatory in CircleCI; they have NOT been reported as passed for Native19.
- Physical Android microphone/camera, two-device calls and visual acceptance remain unverified.

## Release and rollback
VersionCode 19; com.fs.mesajlasma; existing gm-release / fs-release-signing only. Signer verifies actual delivered Native18 SHA256 bcf8cb0ab39e7181a30a80eda6ab3f9d669fd2680d71790e04a2eb64e80a0971 and the unchanged certificate 9c2daf267765845ed6ffa497d8f592ac23f336c17e54383f9a2fa9bbbaf341b4 before signing. Staging branch runs full tests/build; signing remains main-only. Rollback uses the verified Native18 source with a higher version code and the same signing key; never uninstall or reset user data.

Final completion overlay local checks: 833/833 Node tests, 62/62 authenticated/encrypted DOM scenarios, 14 source identity tests. All source manifest entries (including restored immutable animation assets) verified. Real Chromium reference49 acceptance, complete regressions, Java and Android build remain mandatory CI gates before signing. See REFERENCE-49-ACCEPTANCE.md for all 49 items and physical acceptance boundaries.
