"""Transfer an explicit batch of original media on macOS."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def fingerprint(path: Path) -> tuple:
    info = path.stat()
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def identical(source: Path, target: Path) -> bool:
    if source.stat().st_size != target.stat().st_size:
        return False
    with source.open("rb") as original, target.open("rb") as copy:
        for chunk in iter(lambda: original.read(4 * 1024 * 1024), b""):
            if chunk != copy.read(len(chunk)):
                return False
        return copy.read(1) == b""


def verify(source: Path, target: Path, before: tuple) -> None:
    if target.is_symlink() or not target.is_file() or not identical(source, target):
        raise ValueError(f"copy differs or destination is occupied: {target}")
    if fingerprint(source) != before:
        raise ValueError(f"source changed during transfer: {source}")


def transfer(sources: list[Path], destination: Path, copy_only: bool) -> None:
    destination = destination.resolve()
    # refuse to create directories on the startup disk under a missing volume.
    if destination.is_relative_to("/Volumes") and len(destination.parts) >= 3:
        volume = Path(*destination.parts[:3])
        if not volume.is_mount():
            raise ValueError(f"destination volume is not mounted: {volume}")

    batch = []
    names = set()
    for path in sources:
        if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"source is not a nonempty regular file: {path}")
        source = path.resolve()
        target = destination / source.name
        if source.parent == destination:
            raise ValueError(f"source is already in the destination: {source}")
        name = source.name.casefold()
        if name in names:
            raise ValueError(f"duplicate destination filename: {target}")
        names.add(name)
        before = fingerprint(source)
        existing = None
        if target.exists() or target.is_symlink():
            existing = fingerprint(target) if not target.is_symlink() else None
            verify(source, target, before)
        batch.append((source, target, before, existing))

    destination.mkdir(parents=True, exist_ok=True)
    verified = []
    with TemporaryDirectory(prefix=".ingest-", dir=destination) as staging:
        for source, target, before, existing in batch:
            if existing is None:
                temporary = Path(staging) / target.name
                print(f"Copying {source.name}", flush=True)
                shutil.copy2(source, temporary)
                with temporary.open("rb") as data:
                    os.fsync(data.fileno())
                verify(source, temporary, before)
                existing = fingerprint(temporary)
                subprocess.run(["/bin/mv", "-n", str(temporary), str(target)], check=True)
            if target.is_symlink() or fingerprint(target) != existing:
                raise ValueError(f"could not confirm verified copy: {target}")
            verified.append((source, target, before, existing))
            print(f"Verified {target}", flush=True)

        if not copy_only:
            for source, target, before, copied in verified:
                if fingerprint(source) != before or target.is_symlink() or fingerprint(target) != copied:
                    raise ValueError(f"source or destination changed: {source}")
            for source, _, _, _ in verified:
                source.unlink()
    print(f"{'Copied' if copy_only else 'Moved'} {len(batch)} verified files to {destination}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--copy", action="store_true", help="keep source files")
    parser.add_argument("sources", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        transfer(args.sources, args.destination, args.copy)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
