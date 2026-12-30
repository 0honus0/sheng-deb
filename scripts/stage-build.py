#!/usr/bin/env python3
"""Create a temporary build commit without changing the current checkout."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import tempfile
import tomllib
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
source = runpy.run_path(str(ROOT / "scripts/prepare-source.py"))
read_series = source["read_series"]


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data, text=True).strip()


def resolve(repo, ref):
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./+-]*", ref) or ".." in ref:
        raise ValueError(f"invalid Git reference: {ref!r}")
    endpoint = f"repos/{repo}/commits/{quote(ref, safe='')}"
    sha = subprocess.check_output(["gh", "api", endpoint, "--jq", ".sha"], text=True).strip()
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("expected a full commit ID")
    return sha


def add_file(name, text):
    blob = git("hash-object", "-w", "--stdin", data=text)
    git("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")


def stage(ref, branch, kernel_ref):
    if not re.fullmatch(r"build/[0-9]+-[0-9]+", branch):
        raise ValueError("expected build/RUN_ID-ATTEMPT")
    parent = git("rev-parse", "HEAD")
    specs = tomllib.loads((ROOT / "versions.toml").read_text())

    def repo(component):
        return specs[component]["url"].removeprefix("https://github.com/").removesuffix(".git")

    sha = resolve(repo("rootfs"), ref.strip() or specs["rootfs"]["ref"])
    kernel_ref = kernel_ref.strip() or specs["kernel"]["ref"]
    kernel = resolve(repo("kernel"), kernel_ref)
    iris = resolve(repo("iris"), specs["iris"]["ref"])
    git("fetch", "--no-tags", specs["rootfs"]["url"], sha)
    git("read-tree", sha)
    for patch in read_series(ROOT / "patches/rootfs"):
        git("apply", "--cached", "--", str(patch))
    plan = dict(branch=branch, maintenance=parent, rootfs=sha,
                kernel_repo=repo("kernel"), kernel_branch=kernel_ref, kernel=kernel,
                iris_repo=repo("iris"), iris=iris,
                upstream_workflow=git("rev-parse", ":.github/workflows/rootfs.yml"))
    # Keep upstream patches/ and our own patches/ separate in the build tree.
    git("restore", "--source=HEAD", "--staged", "--", ".github")
    git("read-tree", "--prefix=downstream/", "HEAD")
    git("rm", "-qr", "--cached", "--", "downstream/.github")
    pins = (ROOT / "versions.toml").read_text()
    for component, commit in (("rootfs", sha), ("kernel", kernel), ("iris", iris)):
        header = f"[{component}]"
        pins = pins.replace(header, f'{header}\ncommit = "{commit}"', 1)
        if tomllib.loads(pins)[component]["commit"] != commit:
            raise ValueError("cannot record resolved source")
    add_file("downstream/versions.toml", pins)
    add_file("downstream/build.json", json.dumps(plan, indent=2) + "\n")
    tree = git("write-tree")
    git("diff", "--exit-code", parent, tree, "--", ".github/workflows")
    commit = git("commit-tree", tree, "-p", parent, "-m", f"Sheng build {branch} from {sha}")
    print(json.dumps(plan, indent=2))
    print(f"Build commit: {commit}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            print(f"commit={commit}", file=f)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            print(f"Branch `{branch}` · build `{commit}`", file=f)
            print(f"\nDebian `{sha}` · kernel `{kernel_ref}` at `{kernel}`", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="")
    parser.add_argument("--kernel-ref", default="")
    parser.add_argument("--branch", required=True)
    args = parser.parse_args()
    os.chdir(ROOT)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["GIT_INDEX_FILE"] = str(Path(tmp) / "index")
        stage(args.ref, args.branch, args.kernel_ref)
