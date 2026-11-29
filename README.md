# FS Mesajlaşma — Native17 media candidate

Android package: com.fs.mesajlasma. Version name 34.32, version code 17. Existing permanent gm-release certificate retained. No new signing key is created.

This candidate integrates the centered emoji correction, the 84 media/story reference items, seven-choice attachment layout and 50 voice/music items. See NATIVE17-MEDIA.md for implementation mapping, actual tests and platform limits.

CI reconstructs the complete source automatically from FS-Native16-Verified-Source.zip, Native16-reference-ui.patch.gz, Pending-Emoji-Center.patch.gz and Native17-media.patch.gz in that order. All inputs and the resulting FS-FINAL-SHA256.txt are verified. Large emoji assets are restored from pinned release archives. Do not build the base ZIP alone.

Full regression is mandatory. Android build depends on every regression group, and main-only release signing uses fs-release-signing. The signer compares the actual previous Native16 APK certificate and package/version upgrade before uploading an APK.

No live database migration or account/crypto-key replacement is included in this interface release. Physical phone acceptance remains required.
