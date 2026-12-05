# SL 2.2 APK inspection

## Identified package
- App label: `SL`
- Package: `com.skyn11x.sl`
- Version: `2.2` (version code `4`)
- Minimum Android: API 24
- Target Android: API 36
- Main activity: `com.skyn11x.sl.MainActivity`

## APK contents
- `classes.dex` (7,986,316 bytes)
- `resources.arsc` (1,203,920 bytes)
- Binary Android manifest
- `assets/ir/` contains 5,601 IR database files
- Native libraries for arm64-v8a, armeabi-v7a, x86 and x86_64
- Camera/ML Kit and other bundled dependencies

## Localization findings
- Default app-owned strings are predominantly Russian.
- English resource variants exist.
- No Arabic variants were found for the app-owned string resources.
- The generated `SL-2.2-Arabic-translation-worklist.csv` contains the app-owned string keys, resource IDs, current default text, English text and an empty Iraqi-Arabic translation column.
- The app's built-in language choices include English, Russian and system language.

## Important preservation constraints
- Do not remove or rename any resource key or ID.
- Keep format placeholders exactly as they are (`%1$s`, `%1$d`, etc.).
- Keep technical identifiers and protocol values unchanged where they are not user-facing labels.
- Do not modify IR databases, native libraries, app logic, permissions, or feature behavior during localization.

## Tooling limitation in this workspace
The APK ZIP container has been extracted and inspected. Android resource recompilation and DEX decompilation are not complete because `apktool`, `aapt2` and `jadx` are not installed in this environment. The original APK remains unchanged.
