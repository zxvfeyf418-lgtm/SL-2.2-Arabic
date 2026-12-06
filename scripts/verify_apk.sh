#!/usr/bin/env bash
# verify_apk.sh — Verify the built Arabic APK
# Usage: ./scripts/verify_apk.sh [path/to/apk]

set -euo pipefail

APK="${1:-output/SL-2.2-Arabic-signed.apk}"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
pass() { echo -e "  ${GREEN}✓${NC} $*"; }
fail() { echo -e "  ${RED}✗${NC} $*"; FAILED=1; }
warn() { echo -e "  ${YELLOW}⚠${NC} $*"; }
FAILED=0

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║   SL 2.2 Arabic APK Verification            ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# 1. File exists
echo "[1] File check"
if [[ -f "$APK" ]]; then
    SIZE=$(du -h "$APK" | cut -f1)
    pass "APK exists: $APK ($SIZE)"
else
    fail "APK not found: $APK"
    exit 1
fi

# 2. Signature
echo ""
echo "[2] Signature"
if command -v apksigner >/dev/null 2>&1; then
    if apksigner verify --verbose "$APK" 2>&1 | grep -q "Verified using"; then
        pass "Signature valid"
    else
        fail "Signature invalid or missing"
    fi
else
    warn "apksigner not available, skipping"
fi

# 3. Zipalign
echo ""
echo "[3] Zipalign"
if command -v zipalign >/dev/null 2>&1; then
    if zipalign -c 4 "$APK" 2>/dev/null; then
        pass "APK is zipaligned"
    else
        fail "APK is NOT zipaligned"
    fi
else
    warn "zipalign not available, skipping"
fi

# 4. Package name
echo ""
echo "[4] Package name"
if command -v aapt >/dev/null 2>&1; then
    PKG=$(aapt dump badging "$APK" 2>/dev/null | grep "^package" | grep -oP "name='\K[^']+" || echo "unknown")
    if [[ "$PKG" == "com.skyn11x.sl" ]]; then
        pass "Package: $PKG"
    else
        fail "Package: $PKG (expected com.skyn11x.sl)"
    fi
elif command -v aapt2 >/dev/null 2>&1; then
    PKG=$(aapt2 dump badging "$APK" 2>/dev/null | grep "^package" | grep -oP "name='\K[^']+" || echo "unknown")
    [[ "$PKG" == "com.skyn11x.sl" ]] && pass "Package: $PKG" || fail "Package mismatch: $PKG"
else
    warn "aapt/aapt2 not available, skipping package check"
fi

# 5. Arabic strings presence
echo ""
echo "[5] Arabic strings"
TMP_DIR=$(mktemp -d)
unzip -q "$APK" -d "$TMP_DIR" 2>/dev/null || true

if [[ -d "$TMP_DIR/res" ]]; then
    # Look for Arabic resource dir
    if find "$TMP_DIR/res" -name "*.arsc" -o -name "*.xml" 2>/dev/null | xargs grep -rl "ar" 2>/dev/null | head -1 | grep -q .; then
        pass "Arabic resources detected in APK"
    else
        warn "Arabic resources not explicitly found (may be compiled into resources.arsc)"
    fi

    # Check for values-ar in decoded (if apktool available)
    if command -v apktool >/dev/null 2>&1; then
        DECODE_TMP=$(mktemp -d)
        apktool d "$APK" -o "$DECODE_TMP" -f -q 2>/dev/null || true
        if [[ -d "$DECODE_TMP/res/values-ar" ]]; then
            AR_STRINGS=$(grep -c '<string' "$DECODE_TMP/res/values-ar/strings.xml" 2>/dev/null || echo 0)
            pass "values-ar/strings.xml contains $AR_STRINGS strings"
        else
            warn "values-ar/ directory not found in decoded APK"
        fi
        rm -rf "$DECODE_TMP"
    fi
else
    warn "Could not unzip APK for resource inspection"
fi
rm -rf "$TMP_DIR"

# 6. Minimum SDK / target
echo ""
echo "[6] SDK versions"
if command -v aapt >/dev/null 2>&1; then
    DUMP=$(aapt dump badging "$APK" 2>/dev/null)
    MIN_SDK=$(echo "$DUMP" | grep -oP "sdkVersion:'\K\d+" || echo "?")
    TGT_SDK=$(echo "$DUMP" | grep -oP "targetSdkVersion:'\K\d+" || echo "?")
    pass "minSdk=$MIN_SDK  targetSdk=$TGT_SDK"
else
    warn "aapt not available"
fi

# 7. supportsRtl
echo ""
echo "[7] RTL support"
if command -v apktool >/dev/null 2>&1; then
    DECODE_TMP=$(mktemp -d)
    apktool d "$APK" -o "$DECODE_TMP" -f -q 2>/dev/null || true
    if grep -q 'supportsRtl="true"' "$DECODE_TMP/AndroidManifest.xml" 2>/dev/null; then
        pass "supportsRtl=true in AndroidManifest"
    else
        warn "supportsRtl not found in manifest"
    fi
    rm -rf "$DECODE_TMP"
else
    warn "apktool not available, skipping RTL check"
fi

# Summary
echo ""
echo "════════════════════════════════════════════════"
if [[ $FAILED -eq 0 ]]; then
    echo -e "${GREEN}  VERIFICATION PASSED${NC}"
else
    echo -e "${RED}  VERIFICATION FAILED — see items marked ✗${NC}"
fi
echo "════════════════════════════════════════════════"
echo ""

exit $FAILED
