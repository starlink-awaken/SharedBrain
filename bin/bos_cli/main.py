import argparse
import json
import sys
import urllib.request
import urllib.error

DAEMON_URL = "http://127.0.0.1:7420"


def get_status():
    req = urllib.request.Request(f"{DAEMON_URL}/status", method="GET")
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(json.dumps(data, indent=2))
    except urllib.error.HTTPError as e:
        print(f"Error from daemon: {e.code} {e.reason}", file=sys.stderr)
        error_body = e.read().decode()
        if error_body:
            try:
                print(json.dumps(json.loads(error_body), indent=2), file=sys.stderr)
            except json.JSONDecodeError:
                print(error_body, file=sys.stderr)
    except urllib.error.URLError as e:
        print(f"Failed to connect to daemon: {e}", file=sys.stderr)
        print("Is the daemon running? Try running 'bos start'", file=sys.stderr)


def make_call(uri, payload_str):
    payload = {}
    if payload_str:
        try:
            payload = json.loads(payload_str)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON payload: {e}", file=sys.stderr)
            sys.exit(1)

    data = json.dumps({"uri": uri, "payload": payload}).encode("utf-8")
    req = urllib.request.Request(
        f"{DAEMON_URL}/call", data=data, headers={"Content-Type": "application/json"}, method="POST"
    )

    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            print(json.dumps(result, indent=2))
    except urllib.error.HTTPError as e:
        print(f"Error from daemon: {e.code} {e.reason}", file=sys.stderr)
        error_body = e.read().decode()
        if error_body:
            try:
                print(json.dumps(json.loads(error_body), indent=2), file=sys.stderr)
            except json.JSONDecodeError:
                print(error_body, file=sys.stderr)
    except urllib.error.URLError as e:
        print(f"Failed to connect to daemon: {e}", file=sys.stderr)
        print("Is the daemon running? Try running 'bos start'", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="B-OS CLI Client")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Status command
    status_parser = subparsers.add_parser("status", help="Get OS health status")

    # Call command
    call_parser = subparsers.add_parser("call", help="Make a call to a URI")
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://...)")
    call_parser.add_argument("--payload", help="JSON payload string")

    # Start command
    start_parser = subparsers.add_parser("start", help="Show instructions to start the daemon")

    args = parser.parse_args()

    if args.command == "status":
        get_status()
    elif args.command == "call":
        make_call(args.uri, args.payload)
    elif args.command == "start":
        print(
            "Please start the daemon with `uvicorn bin.bos_daemon.main:app --host 127.0.0.1 --port 7420`"
        )


if __name__ == "__main__":
    main()
