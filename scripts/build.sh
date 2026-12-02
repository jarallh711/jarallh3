#!/usr/bin/env bash
# Usage: bash scripts/build.sh /path/to/apktool.jar
set -euo pipefail
cd "$(dirname "$0")/.."
TOOL=${1:?Supply Apktool 2.11.1 jar path}
TOOL=$(realpath "$TOOL")
(cd input && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tests -v
mkdir -p out work
java -jar "$TOOL" d -f input/original.apk -o work/decoded 2>&1 | tee out/decode.log
# Baseline check before changing any code.
java -jar "$TOOL" b work/decoded -o work/baseline-unsigned.apk 2>&1 | tee out/baseline-build.log
python3 scripts/apply_source_patch.py work/decoded --report out/applied-source.json
# Change build metadata only if Apktool decoded it into its standard yml form.
python3 - <<'PY'
from pathlib import Path
import re
p=Path('work/decoded/apktool.yml');s=p.read_text()
s,n=re.subn(r'(?m)^(\s*versionName:\s*)["\']?0\.8\.10["\']?\s*$',r"\g<1>0.8.11-candidate",s)
assert n==1, 'Expected original versionName exactly once'
s,n=re.subn(r'(?m)^(\s*versionCode:\s*)["\']?810["\']?\s*$',r"\g<1>811",s)
assert n==1, 'Expected original versionCode exactly once'
p.write_text(s)
PY
java -jar "$TOOL" b -f work/decoded -o work/candidate-unsigned.apk 2>&1 | tee out/candidate-build.log
BT="${ANDROID_HOME:?Android SDK required}/build-tools/35.0.0"
if [ ! -x "$BT/apksigner" ]; then sdkmanager 'build-tools;35.0.0'; fi
# The original signing key is not present; this is an isolated test signature.
if [ ! -f work/test-only.jks ]; then
 keytool -genkeypair -keystore work/test-only.jks -storepass android -keypass android -alias test-only -dname 'CN=Solitaire Candidate Test Only' -keyalg RSA -keysize 2048 -validity 30
fi
"$BT/zipalign" -f 4 work/candidate-unsigned.apk work/candidate-aligned.apk
"$BT/apksigner" sign --ks work/test-only.jks --ks-pass pass:android --key-pass pass:android --out out/SolitaireBot_0.8.11_Integrated_Candidate.apk work/candidate-aligned.apk
"$BT/apksigner" verify --verbose --print-certs out/SolitaireBot_0.8.11_Integrated_Candidate.apk | tee out/candidate-signature.log
"$BT/aapt" dump badging out/SolitaireBot_0.8.11_Integrated_Candidate.apk | tee out/candidate-badging.txt
sha256sum out/*.apk > out/apk-sha256.txt
