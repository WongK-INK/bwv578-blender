"""按分组恢复 GitHub Release。仅使用 Python 3.10+ 标准库，不运行下载的代码。"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sys
import tempfile
import time
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile, BadZipFile

ROOT = Path(__file__).resolve().parent
BLOCK = 1024 * 1024
GIB = 1024 ** 3


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def relative(name):
    if not isinstance(name, str) or not name or "\\" in name or ":" in name or "\0" in name:
        raise ValueError(f"不安全的文件名 {name!r}")
    parts = name.split("/")
    if (PurePosixPath(name).is_absolute() or PureWindowsPath(name).drive or
            any(p in ("", ".", "..") or p.endswith((" ", ".")) or
                p.lower() == ".git" or PureWindowsPath(p).is_reserved() for p in parts)):
        raise ValueError(f"不安全的相对路径 {name!r}")
    return name


def target(root, name):
    path = root
    for chunk in relative(name).split("/"):
        path = path / chunk
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError(f"路径包含链接 {path}")
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"目标超出目录 {path}")
    return path


def valid(path, record):
    return (path.is_file() and path.stat().st_size == record["bytes"] and
            digest(path) == record["sha256"])


def load():
    index = json.loads((ROOT / "assets.json").read_text(encoding="utf-8"))
    if index["repo"] not in ("WongK-INK/bwv578-blender", "WongK-INK/kdv-inverse-scattering"):
        raise ValueError("仓库不在允许列表内")
    if index["tag"] != "v1.0.0" or index["format"] != 1:
        raise ValueError("清单版本不一致")
    path = ROOT / "files.jsonl"
    if digest(path) != index["files_sha256"]:
        raise ValueError("文件索引已损坏，请重新下载对应版本的源代码")
    files = [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines()]
    if len(files) != index["count"] or len({f["path"].casefold() for f in files}) != len(files):
        raise ValueError("文件数不符或存在同名文件")
    for name in index["assets"]:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
            raise ValueError(f"附件名无效 {name}")
    for f in files:
        relative(f["path"])
        relative(f.get("member", f["path"]))
        if f["asset"] != "git" and f["asset"] not in index["assets"]:
            raise ValueError(f["asset"])
    return index, files


def fetch(url, path, record):
    """Resume a broken HTTPS response when the release host supports byte ranges."""
    for attempt in range(1, 6):
        try:
            offset = path.stat().st_size if path.exists() else 0
            if offset >= record["bytes"]:
                if valid(path, record):
                    return
                path.unlink()  # Only the temporary download in this invocation.
                offset = 0
            headers = {"User-Agent": "ProjectRestore/1.0", "Accept-Encoding": "identity"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            with urlopen(Request(url, headers=headers), timeout=120) as response:
                if urlsplit(response.geturl()).scheme != "https":
                    raise ValueError("拒绝非 HTTPS 下载")
                if response.status == 206:
                    if not response.headers.get("Content-Range", "").startswith(f"bytes {offset}-"):
                        raise ValueError("下载区间不符")
                elif response.status == 200:
                    offset = 0
                else:
                    raise OSError(f"HTTP {response.status}")
                with path.open("ab" if offset else "wb") as dest:
                    while chunk := response.read(BLOCK):
                        if dest.tell() + len(chunk) > record["bytes"]:
                            raise ValueError("附件超过清单大小")
                        dest.write(chunk)
            if not valid(path, record):
                raise OSError("下载中断或 SHA-256 不符")
            return
        except (OSError, EOFError) as exc:
            if attempt == 5:
                raise
            print(f"第 {attempt} 次下载未完成，稍后重试（{type(exc).__name__}）", flush=True)
            time.sleep(2 ** attempt)


def install(stream, out, rec):
    """Write a private temporary file, then install it without replacing an existing file."""
    out.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    with tempfile.NamedTemporaryFile(prefix=".restore-", dir=out.parent, delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        with stage.open("wb") as dest:
            while block := stream.read(BLOCK):
                if dest.tell() + len(block) > rec["bytes"]:
                    raise ValueError(f"超出预期大小 {out}")
                dest.write(block)
                h.update(block)
        if stage.stat().st_size != rec["bytes"] or h.hexdigest() != rec["sha256"]:
            raise ValueError(f"校验失败 {out}")
        if os.name == "nt":
            os.rename(stage, out)  # Windows refuses to overwrite an existing target.
        else:
            try:
                os.link(stage, out)
            except FileExistsError:
                raise
            except OSError:  # exFAT and other volumes without hard links
                created = False
                try:
                    with stage.open("rb") as src, out.open("xb") as dest:
                        created = True
                        shutil.copyfileobj(src, dest, BLOCK)
                except BaseException:
                    if created:
                        out.unlink(missing_ok=True)
                    raise
    finally:
        stage.unlink(missing_ok=True)


def get_asset(index, name, cache, temp, offline):
    rec = index["assets"][name]
    cached = target(cache, name) if cache else None
    if cached and cached.exists():
        if not valid(cached, rec):
            raise ValueError(f"缓存校验失败，请移开损坏的文件后重试 {cached}")
        return cached
    if offline:
        raise FileNotFoundError(f"离线目录缺少 {name}")
    url = "https://github.com/{}/releases/download/{}/{}".format(
        index["repo"], index["tag"], quote(name))
    path = temp / (name + ".part")
    fetch(url, path, rec)
    if cached:
        with path.open("rb") as stream:
            install(stream, cached, rec)
        return cached
    return path


def main():
    index, files = load()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preset", choices=index["presets"], default=index["default"],
                     help="恢复范围，默认 " + index["default"])
    cli.add_argument("--list", action="store_true", help="列出可用分组及下载量")
    cli.add_argument("--output", type=Path, default=ROOT, help="默认恢复到当前仓库")
    cli.add_argument("--cache", type=Path, help="读取已下载附件，联网时也保留新下载的附件")
    cli.add_argument("--offline", action="store_true", help="仅使用本地文件与 --cache 目录")
    cli.add_argument("--verify-only", action="store_true", help="只核验当前目标中的文件")
    cli.add_argument("--dry-run", action="store_true", help="估算还需下载和写入的大小")
    if index["repo"].endswith("bwv578-blender"):
        cli.add_argument("--shots", help="仅恢复主工程及指定镜头，例如 1,10,40")
    args = cli.parse_args()
    if args.list:
        for key, rec in index["presets"].items():
            print(f"{key:10} {rec['download']/GIB:6.2f} GiB  {rec['description']}")
        return 0
    groups = set(index["presets"][args.preset]["groups"])
    shots = set()
    if getattr(args, "shots", None) is not None:
        nums = [int(n) for n in args.shots.split(",")]
        if not nums or min(nums) < 1 or max(nums) > 40:
            cli.error("镜头编号应在 1 至 40 之间")
        shots = {f"S{n:02}" for n in nums}
        groups = {"source", "model", "frames"}
    files = [f for f in files if f["group"] in groups and
             (not shots or f["group"] != "frames" or f["path"].split("/")[4] in shots)]
    root = args.output.expanduser().resolve()
    cache = args.cache.expanduser().resolve() if args.cache else None
    queue, conflicts, missing = {}, [], []
    for f in files:
        out = target(root, f["path"])
        if out.exists():
            if not valid(out, f):
                conflicts.append(f["path"])
        else:
            missing.append(f)
            queue.setdefault(f["asset"], []).append((f, out))
    print(f"共 {len(files):,} 个路径，缺少 {len(missing):,} 个，冲突 {len(conflicts):,} 个。", flush=True)
    if conflicts:
        print("已保留内容不同的文件。请使用新的 --output 目录，或先另存自己的修改。")
        print("\n".join(conflicts[:12]))
        return 2
    if args.verify_only:
        for entry in missing[:12]:
            print("缺少", entry["path"])
        if not missing:
            print("全部文件的大小和 SHA-256 均匹配。")
        return int(bool(missing))
    if not missing:
        print("已全部核验，无需下载。")
        return 0
    need = [n for n in queue if n != "git" and not (cache and target(cache, n).is_file())]
    transfer = sum(index["assets"][n]["bytes"] for n in need)
    storage = sum(f["bytes"] for f in missing)
    print(f"需下载约 {transfer/GIB:.2f} GiB，需恢复 {storage/GIB:.2f} GiB。", flush=True)
    if args.dry_run:
        return 0
    if args.offline and need:
        raise FileNotFoundError(f"离线模式缺少 {len(need)} 个附件，例如 {need[0]}。请指定 --cache 目录。")
    root.mkdir(parents=True, exist_ok=True)
    largest = max((index["assets"][n]["bytes"] for n in need), default=0)
    if shutil.disk_usage(root).free < storage + largest:
        raise OSError("恢复目录剩余空间不足。可另选 --output 或范围更小的 --preset。")
    for rec, out in queue.pop("git", []):
        src = target(ROOT, rec.get("member", rec["path"]))
        with src.open("rb") as stream:
            install(stream, out, rec)
    for i, (name, entries) in enumerate(sorted(queue.items()), 1):
        print(f"[{i}/{len(queue)}] {name} · {len(entries)} 个文件", flush=True)
        with tempfile.TemporaryDirectory(prefix=".restore-", dir=root) as tmp:
            path = get_asset(index, name, cache, Path(tmp), args.offline)
            if index["assets"][name]["type"] == "zip":
                with ZipFile(path) as z:
                    for rec, out in entries:
                        member = rec.get("member", rec["path"])
                        info = z.getinfo(member)
                        if info.is_dir() or info.file_size != rec["bytes"]:
                            raise ValueError(f"压缩包目录与文件清单不符 {member}")
                        with z.open(info) as stream:
                            install(stream, out, rec)
            else:
                for rec, out in entries:
                    with path.open("rb") as stream:
                        install(stream, out, rec)
    print(f"完成。已校验 {len(files):,} 个文件，目录为 {root}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, BadZipFile, EOFError) as exc:
        sys.exit(f"恢复中止，已完成的文件会保留。{exc}")
