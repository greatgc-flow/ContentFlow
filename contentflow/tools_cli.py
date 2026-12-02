"""Install and use optional tools in ContentFlow-owned directories."""
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from . import media_io, tool_catalog

PIP_READY = ".installed"
WINDOWS_RESERVED = getattr(ntpath, "isreserved", lambda name: PureWindowsPath(name).is_reserved())


def register(parser):
    actions = parser.add_subparsers(dest="tool_action", required=True, metavar="ACTION")
    listing = actions.add_parser("list", help="list the tool catalog and installed state")
    listing.add_argument("--json", action="store_true", help="print all catalog fields and installed state")
    install = actions.add_parser("install", help="install a pinned tool or show manual instructions")
    install.add_argument("--from", dest="source", type=Path, metavar="FILE", help="use a local ZIP or file")
    check = actions.add_parser("check", help="run canaries for installed tools")
    check.add_argument("id", nargs="?", metavar="ID")
    path = actions.add_parser("path", help="print the absolute path and SHA-256 of a tool file")
    path.add_argument("bin", nargs="?", metavar="BIN")
    remove = actions.add_parser("remove", help="remove locally managed versions of a tool")
    for action in (install, path, remove):
        action.add_argument("id", metavar="ID")
    for action in (listing, install, check, path, remove):
        action.add_argument("--tools-dir", type=Path, metavar="DIR", help="override the tool storage directory")


def tools_directory(override):
    configured = override or os.environ.get("CONTENTFLOW_TOOLS_DIR")
    if configured:
        return media_io.local_path(configured).resolve()
    pack_sys = os.environ.get("PACK_SYS")
    if pack_sys:
        slot = Path(pack_sys).resolve() / "ContentFlow"
        prefix = Path(sys.prefix).resolve()
        if prefix.parent == slot / "app/venvs" and re.fullmatch(r"gen-[a-f0-9]{64}", prefix.name):
            return media_io.local_path(slot / "tools")
    base = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local"
    return media_io.local_path(Path(base) / "ContentFlow/tools").resolve()


def safe_parts(name):
    parts = name.split("/")
    if any(not part or part in {".", ".."} or part.endswith((".", " "))
           or re.search(r'[\\:<>"|?*\x00-\x1f]', part) or WINDOWS_RESERVED(part)
           for part in parts):
        raise ValueError(f"unsafe tool file path: {name!r}")
    return parts


def extract_zip(artifact, destination):
    with ZipFile(artifact) as archive:
        seen = set()
        for member in archive.infolist():
            name = member.orig_filename
            directory = name.endswith("/")
            parts = safe_parts(name.removesuffix("/"))
            key = tuple(part.casefold() for part in parts)
            mode = stat.S_IFMT(member.external_attr >> 16)
            if (key in seen or member.external_attr & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or mode not in (0, stat.S_IFDIR if directory else stat.S_IFREG)):
                raise ValueError(f"unsafe or duplicate ZIP member: {name!r}")
            seen.add(key)
            target = destination.joinpath(*parts)
            if directory:
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open("xb") as output:
                    shutil.copyfileobj(source, output)


def bin_path(entry, directory, selector=None):
    if selector is None:
        name = entry["bins"][0]
    else:
        matches = [name for name in entry["bins"] if selector.casefold() in {
            name.casefold(), Path(name).name.casefold(), Path(name).stem.casefold()}]
        if len(matches) != 1:
            raise ValueError(f"unknown or ambiguous bin {selector!r} for {entry['id']}")
        name = matches[0]
    parts = safe_parts(name)
    if entry["kind"] == "link":
        for folder in os.get_exec_path():
            if folder and (candidate := Path(folder.strip('"')) / name).is_file():
                return media_io.local_file(candidate)
        raise ValueError(f"{name} was not found on PATH")
    return media_io.local_file(directory.joinpath(*parts))


def installed(entry, directory):
    try:
        if entry["kind"] == "pip":
            media_io.local_file(directory / PIP_READY)
        for name in entry["bins"]:
            bin_path(entry, directory, name)
        return True
    except (OSError, ValueError):
        return False


def install_tool(entry, root, directory, source):
    kind = entry["kind"]
    if source is not None and kind not in {"zip", "file"}:
        raise ValueError("--from requires a ZIP or file tool")
    if kind == "link":
        print(f"{entry['title']}: {entry['homepage']}\n{entry['notes']}")
        return
    if kind in {"zip", "file"} and not re.fullmatch(r"[a-f0-9]{64}", entry["sha256"]):
        raise ValueError(f"{entry['id']} requires a verified catalog SHA-256 (current: {entry['sha256']})")
    media_io.local_path(directory)
    if directory.exists():
        if not installed(entry, directory):
            raise ValueError(f"incomplete tool directory at {directory}; run tools remove {entry['id']} before retrying")
        if source is not None:
            install_artifact(entry, root, directory, source)
    elif kind == "pip":
        install_pip(entry, directory)
    else:
        install_artifact(entry, root, directory, source)
    print(f"{entry['id']} {entry['version']}: {directory}")


def install_pip(entry, directory):
    # Venv console launchers embed absolute paths, so build at the final location.
    directory.mkdir(parents=True)
    try:
        venv = directory / "venv"
        subprocess.run([sys.executable, "-I", "-m", "venv", venv], check=True)
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run([python, "-I", "-m", "pip", "--isolated", "install",
                        f"{entry['id']}=={entry['version']}"], check=True)
        for name in entry["bins"]:
            bin_path(entry, directory, name)
        (directory / PIP_READY).touch(exist_ok=False)
    except BaseException:
        shutil.rmtree(directory)
        raise


def install_artifact(entry, root, directory, source):
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".tool-", dir=root) as scratch:
        partial = Path(scratch) / "artifact.partial"
        with partial.open("xb") as target:
            if source is None:
                digest, size = tool_catalog.download(entry["url"], entry["max_bytes"], target)
            else:
                with media_io.local_file(source).open("rb") as stream:
                    digest, size = tool_catalog.copy_artifact(stream, entry["max_bytes"], target)
        if digest != entry["sha256"] or size != entry.get("size", size):
            raise ValueError(f"artifact hash or size mismatch for {entry['id']}")
        staged = Path(scratch) / "staged"
        staged.mkdir()
        if entry["kind"] == "zip":
            extract_zip(partial, staged)
        else:
            path = staged.joinpath(*safe_parts(entry["bins"][0]))
            path.parent.mkdir(parents=True, exist_ok=True)
            partial.rename(path)
        for name in entry["bins"]:
            bin_path(entry, staged, name)
        media_io.local_path(directory)
        directory.parent.mkdir(exist_ok=True)
        if not directory.exists():
            try:
                staged.rename(directory)
            except OSError:
                if not installed(entry, directory):
                    raise
        elif not installed(entry, directory):
            raise ValueError(f"destination already exists: {directory}")


def check_tool(entry, directory):
    path = "-"
    try:
        if entry["kind"] == "pip":
            media_io.local_file(directory / PIP_READY)
        canary = entry["canary"]
        if entry["kind"] == "file":
            path = bin_path(entry, directory)
            with path.open("rb") as stream:
                digest, size = tool_catalog.copy_artifact(stream, entry["max_bytes"])
            if digest != entry["sha256"] or size != entry.get("size", size):
                raise ValueError("file hash or size mismatch")
            print(f"{entry['id']} OK\t{path}\t{entry['version']}")
            return True
        executable, *arguments = canary["argv"]
        path = bin_path(entry, directory, executable)
        if path.suffix.lower() in {".bat", ".cmd"}:
            raise ValueError("canary requires a native executable")
        if any("{bin_dir}" in arg for arg in arguments):
            bin_dir = bin_path(entry, directory).parent
            arguments = [arg.replace("{bin_dir}", str(bin_dir)) for arg in arguments]
        result = subprocess.run([path, *arguments], cwd=path.parent, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
                                errors="replace", timeout=canary["timeout_sec"], shell=False)
        lines = result.stdout.splitlines()
        match = next((line.strip() for line in lines if re.search(canary["expect_regex"], line)), "")
        ok = result.returncode == 0 and bool(match)
        detail = match or next((line.strip() for line in lines if line.strip()), "no version output")
        if not ok:
            detail += f" (exit {result.returncode}, expected {canary['expect_regex']})"
        print(f"{entry['id']} {'OK' if ok else 'FAIL'}\t{path}\t{detail}")
        return ok
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"{entry['id']} FAIL\t{path}\t{exc}")
        return False


def remove_tool(root, entry):
    target = media_io.local_path(root / entry["id"])
    if target.resolve().parent != root:
        raise ValueError("tool directory is outside tools-dir")
    if target.exists():
        shutil.rmtree(target)
    print(f"Removed local versions of {entry['id']}")


def run(args):
    try:
        catalog = tool_catalog.catalog()
        action = args.tool_action
        tool_id = getattr(args, "id", None)
        if tool_id is not None and tool_id not in catalog:
            raise ValueError(f"unknown tool ID: {tool_id}")
        root = tools_directory(args.tools_dir)
        rows = [(entry, root / entry["id"] / entry["version"])
                for entry in ([catalog[tool_id]] if tool_id is not None else catalog.values())]
        if action == "list":
            state = [entry | {"installed": installed(entry, directory)} for entry, directory in rows]
            if args.json:
                print(json.dumps(state))
            else:
                for entry in state:
                    status = "installed" if entry["installed"] else "missing"
                    print(f"{entry['id']}\t{entry['version']}\t{entry['kind']}\t{status}\t{entry['title']}")
        elif action == "check":
            results = [check_tool(entry, directory) for entry, directory in rows
                       if tool_id is not None or installed(entry, directory)]
            return 0 if all(results) else 1
        else:
            (entry, directory), = rows
            writes = action == "remove" or action == "install" and entry["kind"] != "link"
            if writes and root.is_relative_to(Path(sys.prefix).resolve()):
                raise ValueError("choose a tools directory outside the ContentFlow Python environment")
            if action == "install":
                install_tool(entry, root, directory, args.source)
            elif action == "path":
                if entry["kind"] == "pip":
                    media_io.local_file(directory / PIP_READY)
                path = bin_path(entry, directory, args.bin)
                print(f"{path}\t{media_io.file_sha256(path)}")
            else:
                remove_tool(root, entry)
    except (OSError, ValueError, BadZipFile, RuntimeError, NotImplementedError, subprocess.CalledProcessError) as exc:
        print(f"tools: {exc}", file=sys.stderr)
        return 2
    return 0
