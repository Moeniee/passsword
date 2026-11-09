import argparse
import sys
from passsword.generate import generate_password


def main():
    parser = argparse.ArgumentParser(
        prog="Passsword",
        description="Password tool",
        epilog="Thank you for using Passsword"
    )

    subparsers = parser.add_subparsers(
        dest="command", required=True, help="Sub-commands"
    )

    generate = subparsers.add_parser(
        "generate",
        help="Generate password"
    )

    generate.add_argument(
        "-s", "--size",
        type=int,
        help="Size of password"
    )


    generate.add_argument(
        "--no-uppercase",
        action="store_false",
        dest="uppercase",
        help="Exclude uppercase letters"
    )

    generate.add_argument(
        "--no-lowercase",
        action="store_false",
        dest="lowercase",
        help="Exclude lowercase letters"
    )

    generate.add_argument(
        "--no-number",
        action="store_false",
        dest="number",
        help="Exclude numbers"
    )

    generate.add_argument(
        "--no-symbol",
        action="store_false",
        dest="symbol",
        help="Exclude symbols"
    )


    subparsers.add_parser(
        "check",
        help="Check password"
    )

    subparsers.add_parser(
        "leaked",
        help="If your password is leaked on internet"
    )

    def handle_gp(args):
        words = {
            "uppercase": args.uppercase,
            "lowercase": args.lowercase,
            "number": args.number,
            "symbol": args.symbol
        }

        if args.size is not None:
            words["size"] = args.size

        print(generate_password(**words))

    generate.set_defaults(func=handle_gp)

    args = parser.parse_args()

    try:
        args.func(args)
        sys.exit(0)
    except ValueError as e:
        print(f"[ERROR]: {e}", file=sys.stderr)
        sys.exit(1)
