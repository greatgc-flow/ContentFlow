"""Install and use optional tools in ContentFlow-owned directories."""
from contextlib import contextmanager
import errno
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
from tempfile import TemporaryFile
from zipfile import BadZipFile, ZipFile

from . import media_io, tool_catalog

PIP_READY = ".installed"
OWNER_MARKER = ".contentflow-tool.json"
PIP_PENDING = ".contentflow-installing"
MAX_ZIP_MEMBERS = 100_000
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
            if (key[0] in {OWNER_MARKER, PIP_PENDING} or key in seen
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
            require_pip_ready(directory)
        for name in entry["bins"]:
            bin_path(entry, directory, name)
        return True
    except (OSError, ValueError):
        return False


def require_pip_ready(directory):
    if (directory / PIP_PENDING).exists():
        raise ValueError("pip tool installation is incomplete")
    # Older pip versions used a separate ready file.
    marker = OWNER_MARKER if (directory / OWNER_MARKER).exists() else PIP_READY
    media_io.local_file(directory / marker)


def write_marker(directory, entry):
    owner = {key: entry[key] for key in ("id", "version", "sha256")}
    with (directory / OWNER_MARKER).open("x", encoding="utf-8") as stream:
        json.dump(owner, stream)


def owns_version(directory, tool_id):
    try:
        path = media_io.local_file(directory / OWNER_MARKER)
        owner = json.loads(media_io.read(path, 4096))
    except (ValueError, FileNotFoundError):
        return False
    return (isinstance(owner, dict) and owner.get("id") == tool_id
            and owner.get("version") == directory.name
            and isinstance(owner.get("sha256"), str)
            and re.fullmatch(r"[a-f0-9]{64}|TBD", owner["sha256"]) is not None)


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


@contextmanager
def tool_staging(root, target):
    scratch = media_io.local_path(root / ".locks" / f"{target.name}.staging")
    if scratch.exists():
        shutil.rmtree(scratch)
    try:
        yield scratch
    finally:
        if scratch.exists():
            shutil.rmtree(scratch)


def install_tool(entry, root, directory, source):
    kind = entry["kind"]
    if source is not None and kind not in {"zip", "file"}:
        raise ValueError("--from requires a ZIP or file tool")
    if kind == "link":
        print(f"{entry['title']}: {entry['homepage']}\n{entry['notes']}")
        return
    tool_id = entry["id"]
    target = tool_directory(root, tool_id)
    with tool_lock(root, tool_id), tool_staging(root, target) as scratch:
        if kind in {"zip", "file"} and not re.fullmatch(r"[a-f0-9]{64}", entry["sha256"]):
            raise ValueError(f"{tool_id} requires a verified catalog SHA-256 (current: {entry['sha256']})")
        media_io.local_path(directory)
        if kind == "pip" and (directory / PIP_PENDING).is_file() and owns_version(directory, tool_id):
            directory.rename(scratch)
            shutil.rmtree(scratch)
        if directory.exists():
            if not installed(entry, directory) or not owns_version(directory, tool_id):
                raise ValueError(f"incomplete or unowned tool directory at {directory}; move it aside before retrying")
        elif kind == "pip":
            install_pip(entry, directory, scratch)
        if kind in {"zip", "file"} and (source is not None or not directory.exists()):
            install_artifact(entry, directory, source, scratch)
    print(f"{entry['id']} {entry['version']}: {directory}")


def install_pip(entry, directory, staged):
    # Venv console launchers embed absolute paths, so build at the final location.
    staged.mkdir()
    write_marker(staged, entry)
    (staged / PIP_PENDING).touch(exist_ok=False)
    directory.parent.mkdir(exist_ok=True)
    staged.rename(directory)
    try:
        venv = directory / "venv"
        subprocess.run([sys.executable, "-I", "-m", "venv", venv], check=True)
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run([python, "-I", "-m", "pip", "--isolated", "install",
                        "--index-url", "https://pypi.org/simple", "--only-binary=:all:",
                        f"{entry['id']}=={entry['version']}"], check=True,
                       env=os.environ | {"PIP_CONFIG_FILE": os.devnull})
        for name in entry["bins"]:
            bin_path(entry, directory, name)
        (directory / PIP_PENDING).unlink()
    except BaseException:
        directory.rename(staged)
        raise


def install_artifact(entry, directory, source, scratch):
    scratch.mkdir()
    partial = scratch / "artifact.partial"
    with partial.open("xb") as target:
        if source is None:
            digest, size = tool_catalog.download(entry["url"], entry["max_bytes"], target)
        else:
            with media_io.local_file(source).open("rb") as stream:
                digest, size = tool_catalog.copy_artifact(stream, entry["max_bytes"], target)
    if digest != entry["sha256"] or size != entry.get("size", size):
        raise ValueError(f"artifact hash or size mismatch for {entry['id']}")
    if directory.exists():
        return
    staged = scratch / "staged"
    staged.mkdir()
    if entry["kind"] == "zip":
        extract_zip(partial, staged, entry["max_bytes"])
    else:
        path = staged.joinpath(*safe_parts(entry["bins"][0]))
        path.parent.mkdir(parents=True, exist_ok=True)
        partial.rename(path)
    for name in entry["bins"]:
        bin_path(entry, staged, name)
    write_marker(staged, entry)
    directory.parent.mkdir(exist_ok=True)
    staged.rename(directory)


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
        return process.returncode, output.read().decode("utf-8", errors="replace").splitlines(), timeout_detail


def check_tool(entry, directory):
    path = "-"
    try:
        if entry["kind"] == "pip":
            require_pip_ready(directory)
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
        timeout = canary["timeout_sec"]
        returncode, lines, timeout_detail = run_canary(path, arguments, timeout)
        match = next((line.strip() for line in lines if re.search(canary["expect_regex"], line)), "")
        ok = not timeout_detail and returncode == 0 and bool(match)
        detail = match or next((line.strip() for line in lines if line.strip()), "no version output")
        if timeout_detail:
            detail += f" ({timeout_detail})"
        elif not ok:
            detail += f" (exit {returncode}, expected {canary['expect_regex']})"
        print(f"{entry['id']} {'OK' if ok else 'FAIL'}\t{path}\t{detail}")
        return ok
    except (OSError, ValueError) as exc:
        print(f"{entry['id']} FAIL\t{path}\t{exc}")
        return False


def remove_tool(root, entry):
    tool_id = entry["id"]
    target = tool_directory(root, tool_id)
    if entry["kind"] == "link":
        raise ValueError(f"{tool_id} is a link entry and must be removed manually")
    with tool_lock(root, tool_id), tool_staging(root, target) as scratch:
        if target.exists():
            versions = [version for version in target.iterdir() if owns_version(version, tool_id)]
            if not versions:
                raise ValueError(f"no owned versions of {tool_id} at {target}")
            for version in versions:
                version.rename(scratch)
                shutil.rmtree(scratch)
            if not any(target.iterdir()):
                target.rmdir()
    print(f"Removed local versions of {tool_id}")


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
                    require_pip_ready(directory)
                path = bin_path(entry, directory, args.bin)
                print(f"{path}\t{media_io.file_sha256(path)}")
            else:
                remove_tool(root, entry)
    except (OSError, ValueError, BadZipFile, RuntimeError, NotImplementedError, subprocess.CalledProcessError) as exc:
        print(f"tools: {exc}", file=sys.stderr)
        return 2
    return 0
