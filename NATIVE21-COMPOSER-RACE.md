# Native21 text send during background queue recovery

Main CI 188 failed only in the full DOM integration flow after an explicit account device replacement: no newly sent message reached the peer. All other suites passed, including camera effects, call notifications and Android Java syntax.

The background durable-upload queue scan temporarily set uploadBusy even when no files were pending. Composer mode treated that scan as an exclusive user send, so an immediate text submit was ignored. Plain text now remains sendable during background upload recovery. Explicit attachment batches, staged files, voice activity and empty microphone gestures retain their existing exclusive guards. Encryption, device consent, key identity checks and APK signing keys are unchanged.

The actual API/DOM/cryptographic integration flow passed locally after the fix, including independent peer decryption of old and new device messages and staged recovery import. A focused 80-test Node run and three source cleanup checks passed. Full Node and mandatory main CircleCI checks run again before signing; no check is skipped or relaxed. Physical Android verification remains pending.
