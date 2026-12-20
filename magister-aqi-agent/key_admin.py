import argparse
import json

from key_registry import init_registry, load_registry, revoke_key, rotate_key


def main() -> None:
    parser = argparse.ArgumentParser(description="Administracja kluczami Ed25519")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("init")
    subparsers.add_parser("list")
    subparsers.add_parser("rotate")
    revoke = subparsers.add_parser("revoke")
    revoke.add_argument("key_id")
    revoke.add_argument("--reason", required=True)
    args = parser.parse_args()

    if args.command == "init":
        result = init_registry()
    elif args.command == "list":
        result = load_registry()
    elif args.command == "rotate":
        result = rotate_key()
    else:
        result = revoke_key(args.key_id, args.reason)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
