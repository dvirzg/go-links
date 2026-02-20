"""CLI: serve, add, list."""

import argparse
import sys

from golinks.server import run as run_server
from golinks.store import get, list_links, set_link


def cmd_serve(port: int) -> None:
    run_server(port=port)


def cmd_add(name: str, url: str) -> None:
    set_link(name, url)
    print(f"{name} -> {url}")


def cmd_list() -> None:
    links = list_links()
    if not links:
        print("no links")
        return
    for name, url in sorted(links.items()):
        print(f"{name} -> {url}")


def cmd_resolve(name: str) -> None:
    url = get(name)
    if url is None:
        sys.exit(1)
    print(url)


def main() -> None:
    p = argparse.ArgumentParser(prog="golinks")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("serve", help="Run redirect server").add_argument(
        "-p", "--port", type=int, default=8080, help="Port (default 8080)"
    )
    add_p = sub.add_parser("add", help="Add or update a link")
    add_p.add_argument("name")
    add_p.add_argument("url")
    sub.add_parser("list", help="List all links")
    res_p = sub.add_parser("resolve", help="Print URL for a link (exit 1 if missing)")
    res_p.add_argument("name")
    args = p.parse_args()

    if args.cmd == "serve":
        cmd_serve(args.port)
    elif args.cmd == "add":
        cmd_add(args.name, args.url)
    elif args.cmd == "list":
        cmd_list()
    elif args.cmd == "resolve":
        cmd_resolve(args.name)
