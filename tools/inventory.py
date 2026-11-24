#!/usr/bin/env python3
"""Read iOS bundle versions and fingerprints from local IPA or ZIP archives."""

import argparse
import hashlib
import json
import plistlib
from pathlib import Path, PurePosixPath
import struct
import zipfile


def sha256_entry(archive, name):
    digest = hashlib.sha256()
    with archive.open(name) as entry:
        for block in iter(lambda: entry.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def arm64_text(data):
    """Return the code fingerprint for a thin, little endian ARM64 Mach-O."""
    if len(data) < 32:
        return None
    magic, cpu, _, _, count, command_size, _, _ = struct.unpack_from("<8I", data)
    if (magic, cpu) != (0xFEEDFACF, 0x0100000C):
        return None

    end = 32 + command_size
    if end > len(data):
        raise ValueError("truncated Mach-O load commands")

    cursor = 32
    for _ in range(count):
        if cursor + 8 > end:
            raise ValueError("truncated Mach-O load command header")
        command, length = struct.unpack_from("<II", data, cursor)
        if length < 8 or cursor + length > end:
            raise ValueError("invalid Mach-O load command size")
        if command == 0x19:  # LC_SEGMENT_64
            if length < 72:
                raise ValueError("truncated Mach-O segment")
            sections = struct.unpack_from("<I", data, cursor + 64)[0]
            if 72 + sections * 80 > length:
                raise ValueError("truncated Mach-O section table")
            for index in range(sections):
                base = cursor + 72 + index * 80
                name, segment, _, size, offset = struct.unpack_from("<16s16sQQI", data, base)
                if (name.rstrip(bytes(1)), segment.rstrip(bytes(1))) == (b"__text", b"__TEXT"):
                    if offset + size > len(data):
                        raise ValueError("Mach-O code section extends beyond file")
                    return {
                        "bytes": size,
                        "sha256": hashlib.sha256(data[offset:offset + size]).hexdigest(),
                    }
        cursor += length
    return None


def bundle(archive, entry):
    metadata = plistlib.loads(archive.read(entry))
    result = {
        "plist": entry,
        "bundle_id": metadata.get("CFBundleIdentifier"),
        "version": metadata.get("CFBundleShortVersionString"),
        "build": metadata.get("CFBundleVersion"),
    }
    executable = metadata.get("CFBundleExecutable")
    if executable:
        path = str(PurePosixPath(entry).parent / executable)
        try:
            info = archive.getinfo(path)
        except KeyError:
            return result
        result["executable"] = path
        result["bytes"] = info.file_size
        result["sha256"] = sha256_entry(archive, path)
        if PurePosixPath(entry).parent.name.lower() == "gibmobilesdk.framework":
            result["arm64_text"] = arm64_text(archive.read(path))
    return result


def inspect(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        apps = [
            name for name in names
            if (parts := PurePosixPath(name).parts)
            and len(parts) == 3 and parts[0] == "Payload"
            and parts[1].endswith(".app") and parts[2] == "Info.plist"
        ]
        if not apps:
            raise ValueError("no top-level app Info.plist under Payload")
        framework_names = {"gibmobilesdk.framework", "fpsfut.framework", "iossecuritysuite.framework"}
        frameworks = [
            name for name in names
            if (parts := PurePosixPath(name).parts)
            and len(parts) >= 4 and parts[0] == "Payload"
            and parts[-1] == "Info.plist" and parts[-2].lower() in framework_names
        ]
        return {
            "archive": path.name,
            "applications": [bundle(archive, entry) for entry in sorted(apps)],
            "frameworks": [bundle(archive, entry) for entry in sorted(frameworks)],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        results = [inspect(path) for path in args.archives]
    except (OSError, ValueError, TypeError, zipfile.BadZipFile, plistlib.InvalidFileException) as error:
        parser.exit(1, f"inventory: {error}\n")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
