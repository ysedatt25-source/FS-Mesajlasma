# Native18: complete media batch with keyboard and selection-scroll corrections

Includes the entire Native17 media/story/music/voice implementation and centered emoji correction. Native17's staging full CI regression and Android build passed before the two extra gesture requests arrived. This release repeats the full mandatory gate before signing.

Additional corrections:

- Tapping a sent standalone emoji prevents the pointer's default focus transfer when the composer is focused. It preserves draft text, caret and active input instead of closing the keyboard; the original emoji replay and double-tap reaction logic remain.
- Selection mode itself no longer blocks native vertical panning or turns an ordinary swipe into range selection. A new 420 ms hold explicitly starts range selection; after lifting the finger, subsequent up/down swipes scroll without selecting crossed rows. Long-hold range selection, reverse deselection, cancellation and virtual-list edge scrolling remain.
- Kept basename sanitization on file labels and restored ordinary person-name labels outside file cards.

Validation: complete Node suite 820/820 passed. Real Chromium touch tests passed for preserved composer focus/draft/caret, single/double/triple emoji behavior, up/down native scrolling with unchanged selection, hold/reverse range selection, cancellation, virtual-list edge scrolling and route cleanup. No regression test is disabled or relaxed. Android physical IME acceptance remains a device test.

Version code 18; package and permanent key preserved. Existing last-delivered Native16 APK is still the pinned certificate comparison baseline. Version 18 upgrades both 16 and 17 using the same certificate. No live database, accounts, encryption keys or server schema changes.
