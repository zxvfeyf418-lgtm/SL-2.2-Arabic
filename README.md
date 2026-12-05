# SL 2.2 — Arabic localization

This repository contains the working notes for the Arabic-only localization effort.

## Original APK
- File: `SL 2.2.apk`
- Package contents extracted for inspection.
- Original APK preserved unchanged.

## Requirements
- Translate English and Russian interface text into clear Iraqi Arabic.
- Preserve every feature, setting, button, screen, visual style, and behavior.
- Do not remove functionality or redesign the application.

## Current reverse-engineering status
- APK ZIP container extracted successfully.
- `classes.dex`, `resources.arsc`, binary Android manifest, assets, resources, and native libraries are present.
- Resource decoding and DEX decompilation are still required before translation edits can safely be made.
