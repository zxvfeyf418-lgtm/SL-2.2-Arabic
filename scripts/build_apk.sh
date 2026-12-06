#!/usr/bin/env bash
# build_apk.sh — SL 2.2 Arabic APK full build pipeline
# Usage: ./scripts/build_apk.sh [input.apk]
# Outputs: output/SL-2.2-Arabic-signed.apk

set -euo pipefail

# ─── Config ──────────────────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
INPUT_APK="${1:-}"
WORK_DIR="$ROOT_DIR/build_work"
OUTPUT_DIR="$ROOT_DIR/output"
DECODED_DIR="$WORK_DIR/decoded"
REBUILT_APK="$WORK_DIR/rebuilt.apk"
ALIGNED_APK="$WORK_DIR/aligned.apk"
SIGNED_APK="$OUTPUT_DIR/SL-2.2-Arabic-signed.apk"
KEYSTORE="$ROOT_DIR/keys/release.keystore"
KEY_ALIAS="sl-arabic"
KEY_PASS="sl-arabic-2024"

# Colors
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
info()    { echo -e "${BLUE}[INFO]${NC} $*"; }
success() { echo -e "${GREEN}[OK]${NC}   $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC} $*"; }
error()   { echo -e "${RED}[ERR]${NC}  $*"; exit 1; }

# ─── Dependency check ─────────────────────────────────────────────────────────
check_deps() {
    info "Checking dependencies…"
    local missing=()
    command -v java       >/dev/null 2>&1 || missing+=("java")
    command -v apktool    >/dev/null 2>&1 || missing+=("apktool")
    command -v zipalign   >/dev/null 2>&1 || missing+=("zipalign")
    command -v apksigner  >/dev/null 2>&1 || missing+=("apksigner")
    command -v python3    >/dev/null 2>&1 || missing+=("python3")
    command -v keytool    >/dev/null 2>&1 || missing+=("keytool")

    if [[ ${#missing[@]} -gt 0 ]]; then
        error "Missing tools: ${missing[*]}\nInstall with: sudo apt-get install -y apktool zipalign apksigner default-jdk"
    fi
    success "All dependencies present"
}

# ─── Find input APK ───────────────────────────────────────────────────────────
find_input_apk() {
    if [[ -n "$INPUT_APK" && -f "$INPUT_APK" ]]; then
        echo "$INPUT_APK"
        return
    fi

    # Search common locations
    for loc in \
        "$ROOT_DIR"/*.apk \
        "$ROOT_DIR/apk"/*.apk \
        "$ROOT_DIR/original"/*.apk \
        "$ROOT_DIR/input"/*.apk; do
        if ls $loc 2>/dev/null | head -1 | grep -q '.'; then
            ls $loc 2>/dev/null | head -1
            return
        fi
    done

    error "No APK found. Place original APK in repo root or pass as argument:\n  ./scripts/build_apk.sh path/to/SL.apk"
}

# ─── Generate keystore ────────────────────────────────────────────────────────
ensure_keystore() {
    mkdir -p "$(dirname "$KEYSTORE")"
    if [[ ! -f "$KEYSTORE" ]]; then
        info "Generating test keystore…"
        keytool -genkeypair \
            -alias "$KEY_ALIAS" \
            -keyalg RSA \
            -keysize 2048 \
            -validity 10000 \
            -keystore "$KEYSTORE" \
            -storepass "$KEY_PASS" \
            -keypass "$KEY_PASS" \
            -dname "CN=SL Arabic Build, OU=Dev, O=SL, L=Baghdad, ST=Baghdad, C=IQ" \
            -noprompt
        success "Keystore generated: $KEYSTORE"
    else
        info "Using existing keystore: $KEYSTORE"
    fi
}

# ─── Main pipeline ────────────────────────────────────────────────────────────
main() {
    echo ""
    echo "╔══════════════════════════════════════════════════════╗"
    echo "║        SL 2.2 Arabic APK Build Pipeline             ║"
    echo "╚══════════════════════════════════════════════════════╝"
    echo ""

    check_deps

    APK_INPUT="$(find_input_apk)"
    info "Input APK: $APK_INPUT"

    mkdir -p "$WORK_DIR" "$OUTPUT_DIR"

    # ── Step 1: Decode APK ────────────────────────────────────────────────────
    info "Step 1/6: Decoding APK with apktool…"
    rm -rf "$DECODED_DIR"
    apktool d "$APK_INPUT" -o "$DECODED_DIR" -f --no-src || \
    apktool d "$APK_INPUT" -o "$DECODED_DIR" -f
    success "APK decoded to $DECODED_DIR"

    # Verify package name
    PACKAGE=$(grep -oP 'package="\K[^"]+' "$DECODED_DIR/AndroidManifest.xml" || true)
    info "Package name: $PACKAGE"
    if [[ "$PACKAGE" != "com.skyn11x.sl" ]]; then
        warn "Expected com.skyn11x.sl, got $PACKAGE — continuing anyway"
    fi

    # ── Step 2: Localize ──────────────────────────────────────────────────────
    info "Step 2/6: Running Arabic localization…"
    python3 "$SCRIPT_DIR/localize_arabic.py" "$DECODED_DIR"
    success "Localization complete"

    # ── Step 3: Inject Arabic locale override ─────────────────────────────────
    info "Step 3/6: Injecting Arabic locale configuration…"
    inject_locale_config "$DECODED_DIR"
    success "Locale configuration injected"

    # ── Step 4: Rebuild APK ───────────────────────────────────────────────────
    info "Step 4/6: Rebuilding APK with apktool…"
    apktool b "$DECODED_DIR" -o "$REBUILT_APK" --use-aapt2 || \
    apktool b "$DECODED_DIR" -o "$REBUILT_APK"
    success "APK rebuilt: $REBUILT_APK"

    # ── Step 5: Zipalign ─────────────────────────────────────────────────────
    info "Step 5/6: Running zipalign…"
    rm -f "$ALIGNED_APK"
    zipalign -v 4 "$REBUILT_APK" "$ALIGNED_APK"
    success "Zipalign complete: $ALIGNED_APK"

    # ── Step 6: Sign & verify ─────────────────────────────────────────────────
    info "Step 6/6: Signing APK…"
    ensure_keystore
    cp "$ALIGNED_APK" "$SIGNED_APK"
    apksigner sign \
        --ks "$KEYSTORE" \
        --ks-key-alias "$KEY_ALIAS" \
        --ks-pass "pass:$KEY_PASS" \
        --key-pass "pass:$KEY_PASS" \
        "$SIGNED_APK"
    success "APK signed: $SIGNED_APK"

    # Verify signature
    apksigner verify --verbose "$SIGNED_APK" && success "Signature verified" || warn "Signature verify had warnings"

    # Verify package name preserved
    FINAL_PACKAGE=$(aapt dump badging "$SIGNED_APK" 2>/dev/null | grep "^package" | grep -oP "name='\K[^']+" || true)
    if [[ -n "$FINAL_PACKAGE" ]]; then
        info "Final package name: $FINAL_PACKAGE"
        [[ "$FINAL_PACKAGE" == "com.skyn11x.sl" ]] && success "Package name preserved ✓" || warn "Package name: $FINAL_PACKAGE"
    fi

    # File size
    SIZE=$(du -h "$SIGNED_APK" | cut -f1)
    echo ""
    echo "╔══════════════════════════════════════════════════════╗"
    echo "║  ✅  BUILD SUCCESSFUL                                ║"
    echo "╠══════════════════════════════════════════════════════╣"
    printf "║  Output: %-43s║\n" "$(basename "$SIGNED_APK")"
    printf "║  Size:   %-43s║\n" "$SIZE"
    printf "║  Path:   %-43s║\n" "$SIGNED_APK"
    echo "╚══════════════════════════════════════════════════════╝"
    echo ""
}

# ─── Locale injection helper ──────────────────────────────────────────────────
inject_locale_config() {
    local decoded="$1"
    local manifest="$decoded/AndroidManifest.xml"

    # Ensure supportsRtl is present (already handled by python script,
    # but double-check here)
    if ! grep -q 'supportsRtl' "$manifest"; then
        sed -i 's/<application/<application android:supportsRtl="true"/' "$manifest"
        info "  Added supportsRtl"
    fi

    # Inject locale override via smali if Application class exists
    # We look for the main Application subclass and add locale override
    # This is a best-effort injection for apps that don't use LocaleConfig API
    local app_class
    app_class=$(grep -oP 'android:name="\K[^"]+(?="[^>]*>)' "$manifest" | grep -v 'Activity\|Service\|Receiver\|Provider' | head -1 || true)

    if [[ -n "$app_class" ]]; then
        info "  Application class: $app_class"
        # Convert class name to smali path
        local smali_path="${app_class//./\/}.smali"
        local smali_file
        smali_file=$(find "$decoded" -name "$(basename "$smali_path")" 2>/dev/null | head -1 || true)
        if [[ -n "$smali_file" ]]; then
            info "  Found Application smali: $smali_file"
        fi
    fi

    # Create a locale_config.xml resource (Android 13+ API)
    # For older API, we rely on locale override in strings
    local locale_dir="$decoded/res/xml"
    mkdir -p "$locale_dir"
    if [[ ! -f "$locale_dir/locale_config.xml" ]]; then
        cat > "$locale_dir/locale_config.xml" << 'LOCALEEOF'
<?xml version="1.0" encoding="utf-8"?>
<locale-config xmlns:android="http://schemas.android.com/apk/res/android">
    <locale android:name="ar"/>
</locale-config>
LOCALEEOF
        info "  Created locale_config.xml"
    fi
}

main "$@"
