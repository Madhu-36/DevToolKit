"""JWT (JSON Web Token) decoder — decode and inspect JWT tokens without verification."""

import base64
import json
import sys
from datetime import datetime, timezone


def decode_jwt(token: str) -> str:
    """Decode a JWT token and display its header, payload, and metadata."""
    output = []

    parts = token.strip().split('.')
    if len(parts) != 3:
        return f"❌ Invalid JWT: Expected 3 parts (header.payload.signature), got {len(parts)}"

    header_b64, payload_b64, signature = parts

    try:
        # Decode header
        header_json = _b64_decode(header_b64)
        header = json.loads(header_json)

        # Decode payload
        payload_json = _b64_decode(payload_b64)
        payload = json.loads(payload_json)
    except Exception as e:
        return f"❌ Failed to decode JWT: {e}"

    # Header
    output.append("🔑 JWT Header:")
    output.append(f"  Algorithm: {header.get('alg', 'unknown')}")
    output.append(f"  Type:      {header.get('typ', 'unknown')}")
    if 'kid' in header:
        output.append(f"  Key ID:    {header['kid']}")
    output.append(f"  Raw:       {json.dumps(header, indent=2)}")

    output.append("")

    # Payload
    output.append("📋 JWT Payload:")
    output.append(f"  {json.dumps(payload, indent=2)}")

    output.append("")

    # Common claims
    output.append("📊 Decoded Claims:")
    claim_names = {
        'iss': 'Issuer',
        'sub': 'Subject',
        'aud': 'Audience',
        'exp': 'Expires',
        'nbf': 'Not Before',
        'iat': 'Issued At',
        'jti': 'JWT ID',
        'name': 'Name',
        'email': 'Email',
        'role': 'Role',
        'scope': 'Scope',
    }

    for claim_key, claim_label in claim_names.items():
        if claim_key in payload:
            value = payload[claim_key]
            # Format timestamps
            if claim_key in ('exp', 'nbf', 'iat') and isinstance(value, (int, float)):
                dt = datetime.fromtimestamp(value, tz=timezone.utc)
                is_expired = claim_key == 'exp' and dt < datetime.now(timezone.utc)
                status = " ⚠️ EXPIRED" if is_expired else ""
                output.append(f"  {claim_label:12s}: {dt.isoformat()} (unix: {value}){status}")
            else:
                output.append(f"  {claim_label:12s}: {value}")

    output.append("")

    # Signature info
    output.append("🔏 Signature:")
    output.append(f"  Base64: {signature[:40]}...")
    output.append(f"  ⚠️  Signature NOT verified (decode-only mode)")

    # Expiry check
    if 'exp' in payload:
        exp_dt = datetime.fromtimestamp(payload['exp'], tz=timezone.utc)
        now = datetime.now(timezone.utc)
        if exp_dt < now:
            diff = now - exp_dt
            output.append(f"\n  ❌ Token EXPIRED {_format_timedelta(diff)} ago")
        else:
            diff = exp_dt - now
            output.append(f"\n  ✅ Token valid for {_format_timedelta(diff)}")

    return "\n".join(output)


def _b64_decode(data: str) -> str:
    """Decode base64url-encoded data with padding fix."""
    padding = 4 - len(data) % 4
    if padding != 4:
        data += '=' * padding
    return base64.urlsafe_b64decode(data).decode('utf-8')


def _format_timedelta(td) -> str:
    """Format a timedelta into a human-readable string."""
    total_seconds = int(td.total_seconds())
    if total_seconds < 60:
        return f"{total_seconds} seconds"
    elif total_seconds < 3600:
        return f"{total_seconds // 60} minutes"
    elif total_seconds < 86400:
        return f"{total_seconds // 3600} hours"
    else:
        return f"{total_seconds // 86400} days"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(decode_jwt(sys.argv[1]))
    else:
        print("Usage: python jwt_decoder.py <jwt_token>")
        print("\nExample:")
        print("  python jwt_decoder.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6Ik1hZGh1IiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c")
