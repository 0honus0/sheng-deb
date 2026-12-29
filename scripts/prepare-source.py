#!/usr/bin/env python3
"""Fetch current upstream sources, apply patches and optionally run a build."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def read_series(folder):
    names = []
    for line in (folder / "series").read_text().splitlines():
        name = line.partition("#")[0].strip()
        if not name:
            continue
        if not re.fullmatch(r"[\w.+-]+\.patch", name) or name in names:
            raise ValueError(f"invalid or duplicate patch: {name}")
        names.append(name)
    missing = {p.name for p in folder.glob("*.patch")} - set(names)
    if missing:
        raise ValueError(f"unlisted patches: {sorted(missing)}")
    for name in names:
        if not (folder / name).is_file():
            raise ValueError(f"missing patch: {name}")
    return [folder / name for name in names]


def kernel_defaults(workflow_text, expected_repo):
    import yaml
    workflow = yaml.load(workflow_text, Loader=yaml.BaseLoader)
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    repo = inputs["kernel_repo"]["default"].removesuffix(".git")
    if repo != expected_repo.removesuffix(".git"):
        raise ValueError("review the new kernel repository before using it")
    if inputs["kernel_config"]["default"] != "sm8550.config":
        raise ValueError("review the new kernel config path before using it")
    return inputs["kernel_branch"]["default"]


def source_ref(spec, sources):
    # A worker uses the resolution from its own dispatch, even if HEAD moved.
    if "commit" in spec:
        if not re.fullmatch("[0-9a-f]{40}", spec["commit"]):
            raise ValueError("expected a full Git commit ID")
        return spec["commit"]
    if spec.get("follow") == "rootfs":
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            prepare(sources["rootfs"], root, sources)
            workflow = (root / ".github/workflows/rootfs.yml").read_text(encoding="utf-8")
            return kernel_defaults(workflow, spec["url"])
    return spec.get("ref", "HEAD")


def prepare(spec, work, sources, override=None):
    ref = override or source_ref(spec, sources)
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./+-]*", ref) or ".." in ref:
        raise ValueError(f"invalid Git reference: {ref!r}")
    patches = read_series(ROOT / "patches" / spec["patches"])

    def git(*args):
        subprocess.run(["git", *args], cwd=work, check=True)

    git("init", "-q")
    git("remote", "add", "origin", spec["url"])
    git("fetch", "-q", "--no-tags", "--depth=1", "origin", ref)
    git("checkout", "-q", "--detach", "FETCH_HEAD")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=work, text=True).strip()
    for patch in patches:
        print(f"Applying {patch.name}", flush=True)
        git("apply", "--index", "--whitespace=nowarn", "--", str(patch))
    print(f"Ready: {sha}, {len(patches)} patches", flush=True)


def main():
    sources = tomllib.loads((ROOT / "versions.toml").read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=sources)
    parser.add_argument("--ref", help="optional trusted branch, tag or commit for this invocation")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--check", action="store_true", help="validate in a temporary tree")
    target.add_argument("--out", type=Path, help="new source directory")
    args = sys.argv[1:]
    i = args.index("--") if "--" in args else len(args)
    opts = parser.parse_args(args[:i])
    command = args[i + 1:]
    if i < len(args) and (not command or opts.check):
        parser.error("use --out DIR -- COMMAND [ARG ...] to run a build")
    spec = sources[opts.component]
    if opts.check:
        with tempfile.TemporaryDirectory() as temp:
            prepare(spec, Path(temp), sources, opts.ref)
        return
    out = opts.out.absolute()
    if out.exists() or out.is_symlink():
        raise ValueError(f"output already exists: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        work = Path(temp) / "src"
        work.mkdir()
        prepare(spec, work, sources, opts.ref)
        work.rename(out)
    if command:
        subprocess.run(command, cwd=out, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
