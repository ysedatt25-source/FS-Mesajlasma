# FS Mesajlaşma — Native18

Android package com.fs.mesajlasma; version name 34.32, version code 18; existing gm-release permanent key and fs-release-signing retained.

Includes the complete Native17 reference media/story/music/voice batch and centered emoji correction, plus preserved keyboard focus on emoji taps and normal up/down scrolling while messages are selected. Long-hold range selection and reverse deselection remain. See NATIVE17-MEDIA.md and NATIVE18-GESTURES.md for implementation mapping, evidence and platform limits.

CI reconstructs the exact source from FS-Native16-Verified-Source.zip, Native16-reference-ui.patch.gz, Pending-Emoji-Center.patch.gz and Native18-media.patch.gz, in that order. Inputs and the full resulting source manifest are checked; emoji assets are restored from pinned verified archives. The older Native17 patch is historical and is not applied on top of Native18.

The entire regression gate remains mandatory before Android build and main-only existing-key signing. Source, unsigned build and signing attestations are bound together. Signer compares the actual previous Native16 certificate/package and enforces the higher versionCode.

No live database/schema/account/crypto-key replacement. Story exports retain the existing 8 MB server limit; commercial music catalogue access is not claimed. Physical Android/provider acceptance remains a device test.
