#!/usr/bin/env python3
"""
Command line client for the Telepathy Game API.

  TELEPATHY_URL=https://telepathy-game.pages.dev ./rest-client.py create
  ./rest-client.py join 1234
  ./rest-client.py answer 1234 Beautiful
  ./rest-client.py update 1234

Defaults to http://localhost:8788 (wrangler pages dev).
"""
import os
import sys
import requests

BASE_URL = os.environ.get("TELEPATHY_URL", "http://localhost:8788").rstrip("/")


def post(path, payload=None):
    response = requests.post(f"{BASE_URL}{path}", json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    print("Response is", data)
    return data


def create():
    return post("/api/create")


def join(group_code):
    return post("/api/join", {"groupCode": group_code})


def answer(group_code, sentence):
    return post("/api/answer", {"groupCode": group_code, "answer": sentence})


def update(group_code):
    return post("/api/update", {"groupCode": group_code})


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)

    cmd = sys.argv[1]
    print(f"Running {cmd} on {BASE_URL}")

    if cmd == "create":
        create()
    elif cmd in ("join", "update", "answer"):
        if len(sys.argv) < 3:
            sys.exit(f"'{cmd}' needs a group code")
        group_code = int(sys.argv[2])
        if cmd == "join":
            join(group_code)
        elif cmd == "update":
            update(group_code)
        else:
            if len(sys.argv) < 4:
                sys.exit("'answer' needs a group code and an answer")
            answer(group_code, " ".join(sys.argv[3:]))
    else:
        sys.exit(f"Unknown command: {cmd}\n{__doc__}")


if __name__ == "__main__":
    main()
