# SL 2.2 — Arabic localization

Goal: translate all English and Russian user-facing text into clear Iraqi Arabic while preserving every feature, setting, screen, button, design element, and behavior.

## APK identified
- App: `SL`
- Package: `com.skyn11x.sl`
- Version: `2.2` (version code `4`)
- Minimum Android: API 24
- Target Android: API 36

## Inspection findings
- The APK container has been extracted and inspected.
- The app contains 1,343 app-owned string resources in the default resource table.
- Default app-owned strings are predominantly Russian; English variants exist.
- No Arabic variants were found for the app-owned strings.
- The APK includes 5,601 infrared database files and native libraries for four CPU architectures.

## GitHub build pipeline
- `.github/workflows/build-arabic-apk.yml` — GitHub Actions workflow to decode, apply Arabic string resources, rebuild, align, sign, and upload the APK artifact.
- `localization/res/values-ar/strings.xml` — Arabic Android string-resource template.
- `GITHUB-BUILD.md` — instructions and current build limitations.

The workflow is prepared but cannot produce the localized APK until the original APK is uploaded to `input/SL 2.2.apk` and the Arabic string translations are completed.

## Repository contents
- `analysis/SL-2.2-APK-INSPECTION.md` — package and APK inspection report.
- `localization/RESOURCE-INVENTORY.md` — string inventory and localization rules.

## Important status
This is not yet a decompiled Android Studio project and no APK changes have been made. The binary Android resources and DEX still need decoding with Android reverse-engineering tools before Arabic resources can be safely added and the APK rebuilt and signed. The original APK has been preserved unchanged.
