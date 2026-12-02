"""Command line: python -m app <command>."""

import argparse
import os

from app.build import ROOT, build


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app")
    sub = parser.add_subparsers(dest="cmd", required=True)
    serve = sub.add_parser("serve", help="run the site")
    serve.add_argument("--reload", action="store_true", help="restart on code changes and rebuild the site on content changes")
    sub.add_parser("build", help="validate the catalog and write the site to dist/")
    args = parser.parse_args()

    if args.cmd == "build":
        print(build(ROOT / "dist"))
        return

    import uvicorn

    uvicorn.run(
        "app.main:create_app",
        factory=True,
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
        reload=args.reload,
        reload_dirs=[str(ROOT / "app")] if args.reload else None,
        server_header=False,
    )


if __name__ == "__main__":
    main()
