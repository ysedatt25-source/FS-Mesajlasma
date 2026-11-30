# Native22 incoming call vibration

Incoming voice/video and group calls retain the receiver's selected native ringtone, falling back to the phone ringtone when no custom tone is selected. Android remains responsible for normal/vibrate/silent mode and Do Not Disturb.

App-wide call mute and peer/room silent calls now use a dedicated soundless channel with vibration enabled and an explicit waveform. This replaces the old silent channel whose default disabled vibration. The old channel is retained; blocked or reduced importance is carried forward. An already-created new channel is never recreated or modified, preserving user changes. Mute/unmute retains the chosen tone. Availability red still suppresses incoming calls.

Android full silent mode, notification/channel blocks, DND and force-stop can suppress alerts. No ringer mode, volume or DND changes are made. Device/OEM physical behavior cannot be guaranteed by a JVM or browser test.

Android versionCode is 22. Package and permanent signing certificate remain unchanged; CI still requires every regression suite, source identity validation and signed APK verification. The patch is appended after all Native21 inputs.

Validation: 33 targeted Node tests; production CallRingtones executed against Android API test doubles for default/custom tone, migration, vibration, unmute and preserved user choices; 3 call notification API tests, 1 call refresh API test, 9 Firebase provisioning tests and 3 source-cleanup tests. Actual hardware sound/vibration and killed-process FCM acceptance remain device tests.
