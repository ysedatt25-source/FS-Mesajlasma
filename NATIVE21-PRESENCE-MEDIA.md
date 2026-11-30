# Native21 — last seen, visual media and emoji replies

Confirmed foreground presence is persisted in a small additive table; server restarts no longer erase the last-seen timestamp. Privacy settings add a server-enforced showLastSeen toggle, with strict boolean validation and blocked-user exclusion. Room responses load timestamps in one bounded shared-room query. Existing users, messages, account passwords and encryption keys are not rewritten. SQLite and MariaDB schema/statement compatibility are maintained. The client shows confirmed dates on chat headers and peer profiles; unknown times remain unknown.

Photo/video messages use an intrinsic-size visual-message style without the outer panel. Portrait photo previews keep their full aspect ratio. Emoji-only replies retain normal reply bubbles and readable quotes, place the emoji on the right, retain tap animation and preserve the keyboard.

The viewer immediately reuses the encrypted message thumbnail while the original is downloaded. Its authorized full-range download bypasses unrelated background transfer work and is cancelled when the viewer closes. One adjacent image up to 8 MB is prefetched as ciphertext; the existing 16 MB/three-entry cache coalesces identical requests, performs fresh permission checks on reuse, excludes view-once/admin paths and clears on close. Original media is not re-encoded or reduced in quality. Actual transfer time still depends on the connection and file size.

VersionCode 21 preserves package com.fs.mesajlasma and compares against the actual signed Native20 APK, including its full file hash and the same permanent certificate. No new APK signing key.

Local validation: 849 Node tests passed, including the real API/crypto/DOM integration suite; 72 server API tests passed; two last-seen persistence/privacy tests, six storage adapter tests, 14 CI source-identity tests and additive migration tests passed. Existing presence unit tests also passed. Chromium geometry/profile/media tests were updated to use production dependencies and assert no outer media panel, portrait ratio and opaque right-aligned emoji replies; browser validation remains mandatory in CI. Physical Android and real-network latency verification remain pending.

Rollout: CI development branch first, then authorized main merge/signing and a pinned server rollout with the existing temporary SQLite rollback/integrity checks. Native20 remains the last delivered APK until Native21 signing completes.

Additional scroll behavior: incoming messages retain the historical reading anchor. Explicit new sends jump through the virtual list to the actual last row, including non-text messages, and enable following subsequent row measurement and viewport/composer resizing. Background outbox retries and reactions do not force a jump. A near-bottom upward scroll is respected. Browser viewport regression asserts the latest row remains fully above the multiline composer.
