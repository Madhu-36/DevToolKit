"""Offline HTTP status code reference and search utility."""

import sys

HTTP_STATUSES = {
    100: ("Continue", "Informational", "Client can proceed with sending the request body."),
    101: ("Switching Protocols", "Informational", "Server agrees to switch protocols (e.g., WebSocket upgrade)."),
    200: ("OK", "Success", "Request succeeded."),
    201: ("Created", "Success", "Request succeeded and created a new resource."),
    202: ("Accepted", "Success", "Request accepted for asynchronous processing."),
    204: ("No Content", "Success", "Request succeeded with an empty response body."),
    206: ("Partial Content", "Success", "Server is delivering part of a resource (Range request)."),
    301: ("Moved Permanently", "Redirection", "Resource permanently moved to a new URL; update bookmarks."),
    302: ("Found", "Redirection", "Resource temporarily located at a different URL."),
    304: ("Not Modified", "Redirection", "Cached resource has not changed since last request."),
    307: ("Temporary Redirect", "Redirection", "Temporary redirect that preserves HTTP method and body."),
    308: ("Permanent Redirect", "Redirection", "Permanent redirect that preserves HTTP method and body."),
    400: ("Bad Request", "Client Error", "Malformed syntax, invalid parameters, or failed validation."),
    401: ("Unauthorized", "Client Error", "Authentication credentials missing or invalid."),
    403: ("Forbidden", "Client Error", "Authenticated or not, client lacks permission for this resource."),
    404: ("Not Found", "Client Error", "Requested resource does not exist on the server."),
    405: ("Method Not Allowed", "Client Error", "HTTP method (GET, POST, etc.) is not supported on this route."),
    408: ("Request Timeout", "Client Error", "Server timed out waiting for the client request."),
    409: ("Conflict", "Client Error", "Request conflicts with current resource state (e.g., duplicate key)."),
    410: ("Gone", "Client Error", "Resource existed previously but has been permanently removed."),
    413: ("Content Too Large", "Client Error", "Request payload exceeds server size limit."),
    415: ("Unsupported Media Type", "Client Error", "Content-Type header format is not supported."),
    418: ("I'm a Teapot", "Client Error", "April Fools RFC 2324 status; server refuses to brew coffee."),
    422: ("Unprocessable Content", "Client Error", "Syntax is valid, but semantic validation failed."),
    429: ("Too Many Requests", "Client Error", "Rate limit exceeded; slow down or respect Retry-After."),
    500: ("Internal Server Error", "Server Error", "Unexpected server-side exception or unhandled failure."),
    501: ("Not Implemented", "Server Error", "Server does not recognize or support the request method."),
    502: ("Bad Gateway", "Server Error", "Upstream server returned an invalid response to the proxy."),
    503: ("Service Unavailable", "Server Error", "Server is temporarily overloaded or down for maintenance."),
    504: ("Gateway Timeout", "Server Error", "Upstream server failed to respond before proxy timeout."),
}

CATEGORY_HINTS = {
    "Informational": "Interim response before final status",
    "Success": "Request received, understood, and accepted",
    "Redirection": "Further action needed to complete request",
    "Client Error": "Check request URL, headers, auth, or payload",
    "Server Error": "Server or upstream failure; often safe to retry with backoff",
}


def lookup_status(code_str: str) -> str:
    """Look up details for an HTTP status code."""
    try:
        code = int(code_str)
    except ValueError:
        return f"❌ Invalid HTTP status code: '{code_str}'. Try a number like 404 or 'list'."

    entry = HTTP_STATUSES.get(code)
    if not entry:
        return f"❓ HTTP status {code} is not in the built-in catalog. Run 'http list' to see supported codes."

    title, category, meaning = entry
    hint = CATEGORY_HINTS.get(category, "")
    return "\n".join([
        f"🌐 HTTP {code} — {title}",
        "─" * 45,
        f"  Category: {category} ({code // 100}xx)",
        f"  Meaning:  {meaning}",
        f"  Guidance: {hint}",
    ])


def list_statuses(category_prefix: str = "") -> str:
    """List HTTP status codes, optionally filtered by class like '4xx' or '4'."""
    prefix = category_prefix.lower().rstrip('x').strip()
    entries = []
    for code, (title, category, _) in sorted(HTTP_STATUSES.items()):
        if not prefix or str(code).startswith(prefix):
            entries.append(f"  {code}  {title:<24s} [{category}]")

    if not entries:
        return f"No HTTP status codes matching filter '{category_prefix}'."

    header = f"🌐 HTTP Status Codes ({category_prefix})" if prefix else "🌐 HTTP Status Codes"
    return "\n".join([header, "─" * 50, *entries])


def search_statuses(query: str) -> str:
    """Search HTTP status titles and meanings by keyword."""
    q = query.lower().strip()
    matches = [
        f"  {code}  {title:<24s} — {meaning}"
        for code, (title, _, meaning) in sorted(HTTP_STATUSES.items())
        if q in title.lower() or q in meaning.lower()
    ]
    if not matches:
        return f"No HTTP status codes matching '{query}'."
    return "\n".join([f"🔍 HTTP statuses matching '{query}':", "─" * 50, *matches])


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] == 'list':
        filt = sys.argv[2] if len(sys.argv) > 2 else ""
        print(list_statuses(filt))
    elif sys.argv[1] == 'search' and len(sys.argv) >= 3:
        print(search_statuses(' '.join(sys.argv[2:])))
    else:
        print(lookup_status(sys.argv[1]))
