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

import yaml

ROOT = Path(__file__).resolve().parents[1]
read_series = runpy.run_path(str(ROOT / "scripts/prepare-source.py"))["read_series"]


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


def stage(ref, branch):
    if not re.fullmatch(r"build/[0-9]+-[0-9]+", branch):
        raise ValueError("expected build/RUN_ID-ATTEMPT")
    parent = git("rev-parse", "HEAD")
    repo = "ianchb/debian-sheng"
    sha = resolve(repo, ref.strip() or "master")
    git("fetch", "--no-tags", f"https://github.com/{repo}.git", sha)
    git("read-tree", sha)
    for patch in read_series(ROOT / "patches/rootfs"):
        git("apply", "--cached", "--", str(patch))
    # Read defaults as data only. Never install upstream workflow code in the fork.
    path = ".github/workflows/rootfs.yml"
    workflow = yaml.load(git("show", ":" + path), Loader=yaml.BaseLoader)
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    kernel_repo = inputs["kernel_repo"]["default"].removesuffix(".git")
    if kernel_repo != "https://github.com/ianchb/sm8550-mainline":
        raise ValueError("review the new kernel repository before using it")
    kernel_ref = inputs["kernel_branch"]["default"]
    kernel = resolve("ianchb/sm8550-mainline", kernel_ref)
    config = inputs["kernel_config"]["default"]
    if config != "sm8550.config":
        raise ValueError("review the new kernel config path before using it")
    git("show", ":" + config)
    plan = dict(branch=branch, maintenance=parent, rootfs=sha,
                kernel_branch=kernel_ref, kernel=kernel,
                upstream_workflow=git("rev-parse", ":" + path))
    # Keep upstream patches/ and our own patches/ separate in the build tree.
    git("restore", "--source=HEAD", "--staged", "--", ".github")
    git("read-tree", "--prefix=downstream/", "HEAD")
    git("rm", "-qr", "--cached", "--", "downstream/.github")
    pins = (ROOT / "versions.toml").read_text()
    for component, commit in (("rootfs", sha), ("kernel", kernel)):
        old = tomllib.loads(pins)[component]["commit"]
        pins = pins.replace(f'commit = "{old}"', f'commit = "{commit}"')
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
    parser.add_argument("--branch", required=True)
    args = parser.parse_args()
    os.chdir(ROOT)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["GIT_INDEX_FILE"] = str(Path(tmp) / "index")
        stage(args.ref, args.branch)
