import json
import sys
import urllib.error
import urllib.request


def main() -> int:
    url = "http://127.0.0.1:8000/api/v1/health"
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            result = json.load(response)
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"Backend health check failed: {exc}", file=sys.stderr)
        return 1

    if result.get("status") != "ok" or result.get("service") != "codemind-api":
        print(f"Unexpected health response: {result}", file=sys.stderr)
        return 1

    print("CODEMIND API is healthy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
