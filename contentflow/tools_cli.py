"""Install and use optional tools in ContentFlow-owned directories."""
from contextlib import contextmanager
import errno
from http.client import HTTPException
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import signal
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from time import time_ns
from zipfile import BadZipFile, ZipFile

from . import media_io, tool_catalog

RECEIPT = ".contentflow-tool.json"
MAX_ZIP_MEMBERS = 100_000
WINDOWS_RESERVED = getattr(ntpath, "isreserved", lambda name: PureWindowsPath(name).is_reserved())
TOOL_ERRORS = (OSError, ValueError, HTTPException, BadZipFile, RuntimeError, subprocess.CalledProcessError)


def register(parser):
    actions = parser.add_subparsers(dest="tool_action", required=True, metavar="ACTION")
    listing = actions.add_parser("list", help="list the tool catalog and installed state")
    listing.add_argument("--json", action="store_true", help="print all catalog fields and installed state")
    install = actions.add_parser("install", help="install a pinned tool or show manual instructions")
    install.add_argument("--from", dest="source", type=Path, metavar="FILE", help="use a local ZIP or file")
    update = actions.add_parser("update", help="update installed tools to their catalog versions")
    for action in (install, update):
        selection = action.add_mutually_exclusive_group(required=action is install)
        selection.add_argument("id", nargs="?", metavar="ID")
        selection.add_argument("--all", action="store_true", help="select all catalog entries")
        selection.add_argument("--group", action="append", choices=tool_catalog.GROUPS,
                               metavar="G", help="select a tool group (repeatable)")
    check = actions.add_parser("check", help="run canaries for installed tools")
    check.add_argument("id", nargs="?", metavar="ID")
    path = actions.add_parser("path", help="print the absolute path and SHA-256 of a tool file")
    path.add_argument("bin", nargs="?", metavar="BIN")
    remove = actions.add_parser("remove", help="retire locally managed versions of a tool")
    remove.add_argument("--version", metavar="V", help="retire only this version")
    for action in (path, remove):
        action.add_argument("id", metavar="ID")
    for action in (listing, install, update, check, path, remove):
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


def extract_zip(artifact, destination, max_bytes):
    with ZipFile(artifact) as archive:
        members = archive.infolist()
        if len(members) > min(MAX_ZIP_MEMBERS, max_bytes // 30):
            raise ValueError("ZIP exceeds member count limit")
        if sum(member.file_size for member in members) > 8 * max_bytes:
            raise ValueError("ZIP exceeds uncompressed size limit")
        seen = set()
        for member in members:
            name = member.orig_filename
            directory = name.endswith("/")
            parts = safe_parts(name.removesuffix("/"))
            key = tuple(part.casefold() for part in parts)
            mode = stat.S_IFMT(member.external_attr >> 16)
            if (key[0] == RECEIPT or key in seen
                    or member.external_attr & stat.FILE_ATTRIBUTE_REPARSE_POINT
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
    if not entry["bins"]:
        raise ValueError(f"{entry['id']} has no CLI executable")
    if selector is None:
        name = next(iter(entry["bins"]))
    else:
        matches = [name for name in entry["bins"] if selector.casefold() in {
            name.casefold(), Path(name).name.casefold(), Path(name).stem.casefold()}]
        if len(matches) != 1:
            raise ValueError(f"unknown or ambiguous bin {selector!r} for {entry['id']}")
        name = matches[0]
    parts = safe_parts(name)
    if entry.get("kind") == "link":
        for folder in os.get_exec_path():
            if folder and (candidate := Path(folder.strip('"')) / name).is_file():
                return media_io.local_file(candidate)
        raise ValueError(f"{name} was not found on PATH")
    return media_io.local_file(directory.joinpath(*parts))


def read_receipt(directory, tool_id):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", directory.name) or directory.name.endswith("."):
        return None
    try:
        path = media_io.local_file(directory / RECEIPT)
        receipt = json.loads(media_io.read(path, 64 * 1024))
        if (not isinstance(receipt, dict) or receipt.get("id") != tool_id
                or receipt.get("version") != directory.name or not is_digest(receipt.get("sha256"))):
            return None
        bins = receipt.get("bins")
        if not isinstance(bins, dict) or not bins or not all(is_digest(digest) for digest in bins.values()):
            return None
        for name in bins:
            safe_parts(name)
        return receipt
    except (OSError, ValueError, RecursionError):
        return None


def is_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def versions(target, tool_id):
    if target.is_dir():
        for directory in target.iterdir():
            if (receipt := read_receipt(directory, tool_id)) is not None:
                yield receipt, directory


def installed_version(entry, target):
    current = target / entry["version"]
    if (receipt := read_receipt(current, entry["id"])) is not None:
        return receipt, current
    candidates = list(versions(target, entry["id"]))
    if candidates and all(re.fullmatch(r"\d+(?:[.-]\d+)*", path.name) for _, path in candidates):
        return max(candidates, key=lambda row: tuple(map(int, re.split(r"[.-]", row[1].name))))
    return max(candidates, default=None, key=lambda row: ((row[1] / RECEIPT).stat().st_mtime_ns, row[1].name))


def missing_bin(receipt, directory):
    return next((name for name in receipt["bins"] if not directory.joinpath(*safe_parts(name)).is_file()), None)


def link_on_path(entry, directory):
    try:
        for name in entry["bins"]:
            bin_path(entry, directory, name)
    except (OSError, ValueError):
        return False
    return bool(entry["bins"])


def verify_bin(receipt, directory, selector):
    path = bin_path(receipt, directory, selector)
    digest = media_io.file_sha256(path)
    if digest != receipt["bins"][path.relative_to(directory).as_posix()]:
        raise ValueError(f"tool bin hash mismatch for {path}")
    return path, digest


def tool_directory(root, tool_id):
    target = root / tool_id
    if target.resolve().parent != root:
        raise ValueError("tool directory is outside tools-dir")
    return media_io.local_path(target)


@contextmanager
def tool_lock(root, tool_id):
    locks = media_io.local_path(root / ".locks")
    locks.mkdir(parents=True, exist_ok=True)
    lock = media_io.local_path(locks / f"{tool_id}.lock")
    # Keep the lock file in place so all callers lock the same file.
    with lock.open("a+b") as stream:
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if exc.errno not in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                raise
            raise ValueError(f"another tools command is using {tool_id}") from exc
        yield


def show_link(entry, with_version=False):
    label = f"{entry['title']} {entry['version']}" if with_version else entry["title"]
    print(f"{label}: {entry['homepage']}\n{entry['notes']}")


def install_tool(entry, root, directory, source=None, *, update=False):
    tool_id = entry["id"]
    if entry["kind"] == "link":
        if source is not None:
            raise ValueError("--from requires a ZIP or file tool")
        show_link(entry)
        return
    target = tool_directory(root, tool_id)
    with tool_lock(root, tool_id):
        previous = installed_version(entry, target)
        missing = missing_bin(*previous) if previous else None
        same_version = previous is not None and previous[1] == directory
        if same_version and missing is None:
            if source is not None:
                with media_io.local_file(source).open("rb") as stream:
                    verify_artifact(entry, tool_catalog.copy_artifact(stream, entry["max_bytes"]))
            return "current"
        if update and previous is None:
            return "not installed"
        if missing is not None:
            print(f"{tool_id} {previous[0]['version']} broken (missing {missing})")
        repair = same_version and missing is not None
        media_io.local_path(directory)
        if directory.exists() and not repair:
            raise ValueError(f"tool directory has no valid receipt at {directory}. Move it aside before installing")
        install_version(entry, directory, source, repair=repair)
        print(f"{tool_id} {entry['version']}: {directory}")
        if previous and not same_version:
            version = previous[0]["version"]
            print(f"older version {version} kept; run `contentflow tools remove {tool_id} --version {version}` to retire it")
    return "updated" if update else "installed"


def verify_artifact(entry, result):
    digest, size = result
    if digest != entry["sha256"] or size != entry.get("size", size):
        raise ValueError(f"artifact hash or size mismatch for {entry['id']}")


def install_version(entry, directory, source, *, repair=False):
    if not is_digest(entry["sha256"]):
        raise ValueError(f"{entry['id']} requires a verified catalog SHA-256 (current: {entry['sha256']})")
    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".staging-", dir=directory.parent) as scratch:
        work = Path(scratch)
        partial = work / "artifact.partial"
        with partial.open("xb") as target:
            if source is None:
                result = tool_catalog.download(entry["url"], entry["max_bytes"], target)
            else:
                with media_io.local_file(source).open("rb") as stream:
                    result = tool_catalog.copy_artifact(stream, entry["max_bytes"], target)
        verify_artifact(entry, result)

        staged = work / "staged"
        staged.mkdir()
        if entry["kind"] == "zip":
            extract_zip(partial, staged, entry["max_bytes"])
        else:
            path = staged.joinpath(*safe_parts(entry["bins"][0]))
            path.parent.mkdir(parents=True, exist_ok=True)
            partial.rename(path)
        receipt = {key: entry[key] for key in ("id", "version", "sha256")}
        receipt["bins"] = {name: media_io.file_sha256(bin_path(entry, staged, name)) for name in entry["bins"]}
        if not check_tool(entry, staged):
            raise ValueError(f"canary failed for {entry['id']} {entry['version']}")
        pending = work / RECEIPT
        pending.write_text(json.dumps(receipt), encoding="utf-8")
        pending.rename(staged / RECEIPT)
        retired = retire_version(directory) if repair else None
        try:
            staged.rename(directory)
        except OSError:
            if retired is not None:
                retired.rename(directory)
            raise
        if retired is not None:
            print(f"Previous files kept at {retired}. You may delete them.")


def run_canary(path, arguments, timeout):
    with TemporaryFile(mode="w+b") as output:
        with subprocess.Popen([path, *arguments], cwd=path.parent, stdin=subprocess.DEVNULL,
                              stdout=output, stderr=subprocess.STDOUT, shell=False,
                              start_new_session=os.name != "nt") as process:
            timeout_detail = ""
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timeout_detail = f"timed out after {timeout}s"
                if os.name == "nt":
                    taskkill = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/taskkill.exe"
                    try:
                        subprocess.run([taskkill, "/F", "/T", "/PID", str(process.pid)], check=True,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
                    except (OSError, subprocess.SubprocessError):
                        process.kill()
                        timeout_detail += ", taskkill could not stop the process tree"
                else:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                process.wait()
        output.seek(0)
        return process.returncode, output.read(64 * 1024).decode("utf-8", errors="replace").splitlines(), timeout_detail


def canary_command(entry, directory):
    executable, *arguments = entry["canary"]["argv"]
    path = bin_path(entry, directory, executable)
    if path.suffix.lower() in {".bat", ".cmd"}:
        raise ValueError("canary requires a native executable")
    if any("{bin_dir}" in arg for arg in arguments):
        bin_dir = bin_path(entry, directory).parent
        arguments = [arg.replace("{bin_dir}", str(bin_dir)) for arg in arguments]
    return path, arguments


def check_link(entry, directory):
    label = f"{entry['id']} (not managed)"
    if not entry["bins"]:
        print(f"{label} manual; not checked")
        return
    try:
        path = bin_path(entry, directory)
    except (OSError, ValueError):
        print(f"{label} not found")
        return
    status, detail = "found", "version unavailable"
    canary = entry["canary"]
    if canary:
        try:
            executable, arguments = canary_command(entry, directory)
            _, lines, _ = run_canary(executable, arguments, canary["timeout_sec"])
        except (OSError, ValueError, subprocess.SubprocessError):
            lines = []
        for line in lines:
            line = line.strip()
            if re.search(canary["expect_regex"], line):
                detail = line
                version = re.search(r"\d+(?:\.\d+)*(?:[-+]\w[\w.-]*)?", line)
                if version and not (version[0] == entry["version"] or version[0].startswith(entry["version"] + ".")):
                    status = f"found (catalog {entry['version']})"
                break
    print(f"{label} {status}\t{path}\t{detail}")


def check_tool(entry, directory):
    path = "-"
    label = entry["id"]
    try:
        canary = entry["canary"]
        if entry["kind"] == "file":
            path = bin_path(entry, directory)
            with path.open("rb") as stream:
                digest, size = tool_catalog.copy_artifact(stream, entry["max_bytes"])
            if digest != entry["sha256"] or size != entry.get("size", size):
                raise ValueError("file hash or size mismatch")
            print(f"{label} OK\t{path}\t{entry['version']}")
            return True
        path, arguments = canary_command(entry, directory)
        timeout = canary["timeout_sec"]
        returncode, lines, timeout_detail = run_canary(path, arguments, timeout)
        match = next((line.strip() for line in lines if re.search(canary["expect_regex"], line)), "")
        ok = not timeout_detail and returncode == 0 and bool(match)
        detail = match or next((line.strip() for line in lines if line.strip()), "no version output")
        if timeout_detail:
            detail += f" ({timeout_detail})"
        elif not ok:
            detail += f" (exit {returncode}, expected {canary['expect_regex']})"
        print(f"{label} {'OK' if ok else 'FAIL'}\t{path}\t{detail}")
        return ok
    except (OSError, ValueError) as exc:
        print(f"{label} FAIL\t{path}\t{exc}")
        return False


def check_installed(entry, receipt, directory):
    try:
        for name in receipt["bins"]:
            path, _ = verify_bin(receipt, directory, name)
    except (OSError, ValueError) as exc:
        print(f"{entry['id']} FAIL\t{directory}\t{exc}")
        return False
    if receipt["version"] == entry["version"] and entry["kind"] != "file":
        return check_tool(entry | {"bins": receipt["bins"]}, directory)
    print(f"{entry['id']} OK\t{path}\t{receipt['version']}")
    return True


def retire_version(directory):
    retired = media_io.local_path(directory.parents[1] / ".retired")
    retired.mkdir(exist_ok=True)
    destination = retired / f"{directory.parent.name}-{directory.name}-{time_ns()}"
    if destination.exists():
        raise ValueError(f"retirement destination already exists at {destination}")
    return directory.rename(destination)


def remove_tool(root, entry, version=None):
    tool_id = entry["id"]
    if entry["kind"] == "link":
        show_link(entry)
        return
    target = tool_directory(root, tool_id)
    with tool_lock(root, tool_id):
        selected = [path for receipt, path in versions(target, tool_id)
                    if version is None or receipt["version"] == version]
        if not selected:
            raise ValueError(f"no matching receipted versions of {tool_id} at {target}")
        for directory in selected:
            destination = retire_version(directory)
            print(f"Retired {tool_id} {directory.name} to {destination}. You may delete it.")


def run_batch(action, rows, root):
    counts = dict.fromkeys(("installed", "current", "skipped-link", "failed") if action == "install"
                           else ("updated", "current", "not installed", "skipped-link", "failed"), 0)
    links = []
    for entry, directory in rows:
        if entry["kind"] == "link":
            links.append(entry)
            continue
        try:
            result = install_tool(entry, root, directory, update=action == "update")
            counts[result] += 1
        except TOOL_ERRORS as exc:
            print(f"tools: {entry['id']}: {exc}", file=sys.stderr)
            counts["failed"] += 1
    for entry in links:
        show_link(entry, with_version=action == "update")
    counts["skipped-link"] = len(links)
    print(", ".join(f"{status}={count}" for status, count in counts.items()))
    return 2 if counts["failed"] else 0


def list_status(entry, target):
    if entry["kind"] == "link":
        return entry | {"installed": link_on_path(entry, target), "installed_version": None, "status": "link"}
    selected = installed_version(entry, target)
    version = selected[0]["version"] if selected else None
    if version is None:
        status = "not installed"
    elif (missing := missing_bin(*selected)) is not None:
        status = f"broken (missing {missing})"
    elif version == entry["version"]:
        status = "current"
    else:
        status = f"update available (installed {version} → catalog {entry['version']})"
    return entry | {"installed": selected is not None, "installed_version": version, "status": status}


def run(args):
    try:
        catalog = tool_catalog.catalog()
        action = args.tool_action
        tool_id = getattr(args, "id", None)
        if tool_id is not None and tool_id not in catalog:
            raise ValueError(f"unknown tool ID: {tool_id}")
        if action in {"path", "remove"} and catalog[tool_id]["kind"] == "link":
            show_link(catalog[tool_id])
            return 0
        root = tools_directory(args.tools_dir)
        entries = [catalog[tool_id]] if tool_id is not None else catalog.values()
        groups = getattr(args, "group", None)
        rows = [(entry, root / entry["id"] / entry["version"]) for entry in entries
                if not groups or entry["group"] in groups]
        writes = action == "remove" or action in {"install", "update"} and any(
            entry["kind"] != "link" for entry, _ in rows)
        if writes and root.is_relative_to(Path(sys.prefix).resolve()):
            raise ValueError("choose a tools directory outside the ContentFlow Python environment")
        if action == "list":
            state = [list_status(entry, directory.parent) for entry, directory in rows]
            if args.json:
                print(json.dumps(state))
            else:
                for row in state:
                    print(f"{row['id']}\t{row['version']}\t{row['kind']}\t{row['status']}\t{row['title']}")
        elif action == "check":
            results = []
            for entry, directory in rows:
                if entry["kind"] == "link":
                    check_link(entry, directory)
                    continue
                selected = installed_version(entry, directory.parent)
                if selected:
                    results.append(check_installed(entry, *selected))
                elif tool_id is not None:
                    print(f"{tool_id} FAIL\t-\tno receipted version is installed")
                    return 1
            return 0 if all(results) else 1
        elif action == "update" or action == "install" and tool_id is None:
            if action == "install" and args.source is not None:
                raise ValueError("--from requires a tool ID")
            return run_batch(action, rows, root)
        else:
            (entry, directory), = rows
            if action == "install":
                install_tool(entry, root, directory, args.source)
            elif action == "path":
                selected = installed_version(entry, directory.parent)
                if selected is None:
                    raise ValueError(f"no receipted version of {tool_id} is installed")
                receipt, directory = selected
                path, digest = verify_bin(receipt, directory, args.bin)
                print(f"{path}\t{digest}")
            else:
                remove_tool(root, entry, args.version)
    except TOOL_ERRORS as exc:
        print(f"tools: {exc}", file=sys.stderr)
        return 2
    return 0
