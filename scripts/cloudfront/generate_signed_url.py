from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
import base64
import json
import datetime
import urllib.parse

# ── FILL THESE IN ──────────────────────────────────────────
CLOUDFRONT_DOMAIN  = 'd307py3qnfp29g.cloudfront.net'  # your CF domain
OBJECT_KEY         = 'test.tar.gz'                    # file in S3
KEY_PAIR_ID        = 'K371XOFBPR1ATZ'                    # CloudFront Public Key ID
PRIVATE_KEY_PATH   = '/home/ec2-user/cloudfront_private.pem'
# ────────────────────────────────────────────────────────────

# URL to sign
url = f'https://{CLOUDFRONT_DOMAIN}/{OBJECT_KEY}'

# Expiry time — 1 hour from now
expire_time = int((datetime.datetime.utcnow() + datetime.timedelta(hours=1)).timestamp())

# Policy
policy = json.dumps({
    "Statement": [{
        "Resource": url,
        "Condition": {
            "DateLessThan": {
                "AWS:EpochTime": expire_time
            }
        }
    }]
}, separators=(',', ':'))

# Sign the policy with private key
with open(PRIVATE_KEY_PATH, 'rb') as f:
    private_key = serialization.load_pem_private_key(
        f.read(),
        password=None,
        backend=default_backend()
    )

signature = private_key.sign(
    policy.encode('utf-8'),
    padding.PKCS1v15(),
    hashes.SHA1()
)

# Encode signature
def cf_base64(data):
    return base64.b64encode(data).decode('utf-8').replace('+', '-').replace('=', '_').replace('/', '~')

encoded_signature = cf_base64(signature)
encoded_policy    = cf_base64(policy.encode('utf-8'))

# Build final signed URL
signed_url = (
    f"{url}"
    f"?Policy={encoded_policy}"
    f"&Signature={encoded_signature}"
    f"&Key-Pair-Id={KEY_PAIR_ID}"
)

print("\n✅ Signed URL generated successfully!\n")
print(signed_url)
print()
