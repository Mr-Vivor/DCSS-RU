"""Check that Git's build version describes the configured upstream release."""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main():
    release = json.loads((ROOT / "localization/ru/release.json").read_text(encoding="utf8"))
    tag = release["upstream_tag"]
    if git("rev-parse", tag + "^{commit}") != release["upstream_commit"]:
        raise SystemExit("The upstream release tag does not match release.json")
    subprocess.run(["git", "merge-base", "--is-ancestor", tag, "HEAD"], cwd=ROOT, check=True)
    # Crawl's Makefile and gen_ver.pl use annotated tags through git describe.
    # Missing release tags would otherwise silently label a stable merge a0.
    if git("describe", "--abbrev=0") != tag:
        raise SystemExit("Fetch the annotated upstream release tag before building: " + tag)
    print("Release ancestry and build version OK:", git("describe"))


if __name__ == "__main__":
    main()
