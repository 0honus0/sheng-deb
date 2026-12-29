"""Fetch the latest GJS OSK compatible with the image's GNOME Shell."""
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

UUID = "gjsosk@vishram1123.com"
SITE = "https://extensions.gnome.org"


def download(path):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--max-time", "90",
                                    "--proto", "=https", "--proto-redir", "=https", SITE + path])


def unpack(data, shell, version, dest):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or sum(i.file_size for i in archive.infolist()) > 32 << 20:
            raise ValueError("Unexpected extension archive")
        for name in names:
            if not name or name.startswith("/") or "\\" in name or ".." in name.split("/"):
                raise ValueError("Unsafe archive path")
        meta = json.loads(archive.read("metadata.json"))
        if (meta["uuid"] != UUID or shell not in meta["shell-version"] or
                meta["version"] != version or meta["settings-schema"] != "org.gnome.shell.extensions.gjsosk"):
            raise ValueError("Unexpected GNOME extension release")
        for name in ("extension.js", "keycodes.tar.xz", "prefs.js"):
            if not archive.getinfo(name).file_size:
                raise ValueError("Missing GJS OSK component")
        dest.mkdir()
        archive.extractall(dest)


def main(shell, dest):
    if not re.fullmatch(r"[0-9]+", shell):
        raise ValueError("Invalid Shell version")
    info = json.loads(download(f"/extension-info/?uuid={UUID}&shell_version={shell}"))
    release = info["shell_version_map"][shell]
    if info["uuid"] != UUID or not isinstance(release["pk"], int):
        raise ValueError("Unexpected extension metadata")
    data = download(f"/download-extension/{UUID}.shell-extension.zip?version_tag={release['pk']}")
    unpack(data, shell, release["version"], dest)
    print(f"GNOME {shell} GJS OSK {release['version']} SHA256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
