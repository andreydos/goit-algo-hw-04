#!/usr/bin/env python3
"""
Копіює файли з дерева тек і кладе в підтеки по розширенню (txt, py і тд).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def extension_subdir_name(file_path: Path) -> str:
    # імя папки = розширення без крапки, якщо розширення нема то no_extension
    suffix = file_path.suffix.lower().lstrip(".")
    return suffix if suffix else "no_extension"


def process_directory(directory: Path, dest_root: Path) -> None:
    # walk тільки шлях приймає, рекурсія тут. куди копіювати берем з замикання

    def walk(dir_path: Path) -> None:
        try:
            entries = list(dir_path.iterdir())
        except OSError as e:
            print(f"Помилка доступу до директорії {dir_path}: {e}", file=sys.stderr)
            return

        for entry in entries:
            if entry.is_dir():
                walk(entry)
            elif entry.is_file():
                sub = extension_subdir_name(entry)
                target_dir = dest_root / sub
                dest_file = target_dir / entry.name
                try:
                    target_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(entry, dest_file)
                except OSError as e:
                    print(f"Не вдалося скопіювати {entry} -> {dest_file}: {e}", file=sys.stderr)
                except shutil.Error as e:
                    print(f"Помилка копіювання {entry}: {e}", file=sys.stderr)

    walk(directory)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Копіює все файли з теки в іншу, сортує по розширенню в підтеки.",
    )
    parser.add_argument(
        "source",
        type=Path,
        help="звідки брати файли",
    )
    parser.add_argument(
        "destination",
        type=Path,
        nargs="?",
        default=Path("dist"),
        help="куди класти, якщо не вказати буде dist",
    )
    args = parser.parse_args()
    source = args.source.resolve()
    destination = args.destination.resolve()

    if not source.is_dir():
        print(f"Вихідна директорія не існує або не є текою: {source}", file=sys.stderr)
        return 1

    try:
        destination.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(f"Не вдалося створити директорію призначення {destination}: {e}", file=sys.stderr)
        return 1

    process_directory(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
