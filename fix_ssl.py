# fix_ssl.py
# ─────────────────────────────────────────────────────────────
# Fixes Mac SSL certificate error when downloading NLTK data
# Run ONCE with: python fix_ssl.py
# ─────────────────────────────────────────────────────────────

import ssl
import nltk

print("Fixing SSL certificate issue for NLTK on Mac...")

try:
    _create_unverified = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified

packages = ['stopwords', 'punkt', 'wordnet', 'averaged_perceptron_tagger']
for pkg in packages:
    try:
        nltk.download(pkg, quiet=False)
        print(f"✅ Downloaded: {pkg}")
    except Exception as e:
        print(f"⚠️  Could not download {pkg}: {e}")

print("\nDone! NLTK data ready.")
