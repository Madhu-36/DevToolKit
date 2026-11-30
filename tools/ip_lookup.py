"""IP address and network utility — lookup, validate, and analyze IP addresses."""

import json
import re
import socket
import struct
import sys
from urllib.request import urlopen
from urllib.error import URLError


def analyze_ip(ip: str) -> str:
    """Analyze an IP address — validate, classify, and lookup."""
    output = []

    # Validate
    if not _is_valid_ipv4(ip) and not _is_valid_ipv6(ip):
        return f"❌ Invalid IP address: {ip}"

    is_v6 = ':' in ip
    output.append(f"🌐 IP Address Analysis: {ip}")
    output.append(f"{'─' * 50}")

    output.append(f"\n  Version:    {'IPv6' if is_v6 else 'IPv4'}")
    output.append(f"  Valid:      ✅ Yes")

    if not is_v6:
        # IPv4 specific analysis
        octets = [int(x) for x in ip.split('.')]
        binary = '.'.join(format(o, '08b') for o in octets)
        decimal = struct.unpack('!I', socket.inet_aton(ip))[0]

        output.append(f"  Binary:     {binary}")
        output.append(f"  Decimal:    {decimal}")
        output.append(f"  Hex:        {ip_to_hex(ip)}")

        # Classification
        ip_class = _classify_ipv4(octets)
        output.append(f"\n  Class:      {ip_class}")
        output.append(f"  Private:    {'Yes ✅' if _is_private(octets) else 'No'}")
        output.append(f"  Loopback:   {'Yes' if octets[0] == 127 else 'No'}")
        output.append(f"  Multicast:  {'Yes' if 224 <= octets[0] <= 239 else 'No'}")
        output.append(f"  Link-local: {'Yes' if octets[0] == 169 and octets[1] == 254 else 'No'}")

    # Geolocation lookup (using free API)
    output.append(f"\n  📍 Geolocation (via ip-api.com):")
    try:
        response = urlopen(f"http://ip-api.com/json/{ip}?fields=66846719", timeout=5)
        data = json.loads(response.read().decode())
        if data.get('status') == 'success':
            output.append(f"    Country:  {data.get('country', 'N/A')} ({data.get('countryCode', '')})")
            output.append(f"    Region:   {data.get('regionName', 'N/A')}")
            output.append(f"    City:     {data.get('city', 'N/A')}")
            output.append(f"    ISP:      {data.get('isp', 'N/A')}")
            output.append(f"    Org:      {data.get('org', 'N/A')}")
            output.append(f"    AS:       {data.get('as', 'N/A')}")
            output.append(f"    Timezone: {data.get('timezone', 'N/A')}")
        else:
            output.append(f"    ⚠️  Lookup failed: {data.get('message', 'private/reserved range')}")
    except (URLError, Exception) as e:
        output.append(f"    ⚠️  Could not reach lookup service: {e}")

    return "\n".join(output)


def ip_to_hex(ip: str) -> str:
    """Convert IPv4 to hex."""
    return '0x' + ''.join(format(int(o), '02x') for o in ip.split('.'))


def _is_valid_ipv4(ip: str) -> bool:
    """Check if string is a valid IPv4 address."""
    try:
        socket.inet_aton(ip)
        return ip.count('.') == 3
    except socket.error:
        return False


def _is_valid_ipv6(ip: str) -> bool:
    """Check if string is a valid IPv6 address."""
    try:
        socket.inet_pton(socket.AF_INET6, ip)
        return True
    except (socket.error, OSError):
        return False


def _classify_ipv4(octets: list) -> str:
    """Classify IPv4 address into classes."""
    first = octets[0]
    if first < 128:
        return "Class A (1.0.0.0 – 126.255.255.255)"
    elif first < 192:
        return "Class B (128.0.0.0 – 191.255.255.255)"
    elif first < 224:
        return "Class C (192.0.0.0 – 223.255.255.255)"
    elif first < 240:
        return "Class D — Multicast (224.0.0.0 – 239.255.255.255)"
    else:
        return "Class E — Reserved (240.0.0.0 – 255.255.255.255)"


def _is_private(octets: list) -> bool:
    """Check if IPv4 is a private address."""
    if octets[0] == 10:
        return True
    if octets[0] == 172 and 16 <= octets[1] <= 31:
        return True
    if octets[0] == 192 and octets[1] == 168:
        return True
    return False


def get_my_ip() -> str:
    """Get the current public IP address."""
    try:
        response = urlopen("https://api.ipify.org?format=json", timeout=5)
        data = json.loads(response.read().decode())
        return data.get('ip', 'Unknown')
    except Exception:
        return "Could not determine public IP"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == 'me':
            my_ip = get_my_ip()
            print(f"Your public IP: {my_ip}")
            print()
            print(analyze_ip(my_ip))
        else:
            print(analyze_ip(sys.argv[1]))
    else:
        print("Usage: python ip_lookup.py <ip_address>")
        print("       python ip_lookup.py me")
        print("\nExample: python ip_lookup.py 8.8.8.8")
