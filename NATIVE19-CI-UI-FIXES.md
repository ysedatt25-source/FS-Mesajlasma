# Native19 CI UI corrections

Build 139 blocked APK generation on three failing groups. No test was removed or disabled.

- Attachment fixture referenced the deleted, unused sendRecentPhoto wrapper. It now exercises the actual guarded sendRecentPhotos(['1']) staging path and retains stale-route, ordered multi-select and encrypted-submission assertions.
- Direct-call visibility toggling was attached only to the remote video. Hit testing on overlaid content could miss that element. A single listener on the call surface now handles video, name and empty-area taps, excludes controls/local camera/inputs, and rejects stale call instances. Two tests execute the actual binding code. The existing real-browser layout suite now loads the complete production stylesheet set; narrow video docks keep all six controls at 44px or larger.
- The circular story share button gained an explicit accessible name, Paylaş. Its CSS arrow no longer changes the name used by assistive technology and exact role-based interaction tests.

Local check: 16 focused tests passed, including actual call binding, permission/cancel/retry recording and central access guards; edited JavaScript parses and Python suites compile. Full CircleCI regression and Android compilation/signing are still required. No signing key, account, crypto key, database or server behavior changed.
