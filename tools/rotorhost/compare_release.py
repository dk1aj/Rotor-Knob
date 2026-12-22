"""Compare ESP32-S3 application payloads after independent image/signature checks."""

import argparse
import hashlib
import struct
from pathlib import Path


def read_image(path):
    image = path.read_bytes()
    header = image[:24]
    if len(header) != 24 or header[0] != 0xE9 or not 1 <= header[1] <= 16:
        raise ValueError(f"Invalid ESP application header: {path}")
    segments = []
    offset = 24
    for _ in range(header[1]):
        address, size = struct.unpack_from("<II", image, offset)
        offset += 8
        data = image[offset:offset + size]
        if len(data) != size:
            raise ValueError(f"Truncated image segment: {path}")
        segments.append((address, data))
        offset += size
    if len(segments[0][1]) < 256 or segments[0][1][:4] != struct.pack("<I", 0xABCD5432):
        raise ValueError(f"First segment does not begin with esp_app_desc_t: {path}")
    return header, segments, hashlib.sha256(image).hexdigest()


def without_build_metadata(data):
    # ESP-IDF 5.5.5 esp_app_desc_t: time, date and app_elf_sha256 are
    # build-dependent. Version, project name, IDF version and security fields
    # remain subject to exact comparison, as does each other payload byte.
    result = bytearray(data)
    result[80:112] = bytes(32)
    result[144:176] = bytes(32)
    return bytes(result)


def compare(reference, candidate):
    ref_header, ref_segments, ref_hash = read_image(reference)
    new_header, new_segments, new_hash = read_image(candidate)
    print(f"Reference SHA-256: {ref_hash}")
    print(f"Candidate SHA-256: {new_hash}")
    if ref_header != new_header:
        print("FAIL application headers differ")
        return False
    if [(a, len(d)) for a, d in ref_segments] != [(a, len(d)) for a, d in new_segments]:
        print("FAIL segment addresses or sizes differ")
        for label, segments in (("reference", ref_segments), ("candidate", new_segments)):
            print(label, [(f"0x{a:08x}", len(d)) for a, d in segments])
        return False
    identical = True
    for index, ((address, ref_data), (_, new_data)) in enumerate(zip(ref_segments, new_segments)):
        if index == 0:
            ref_data = without_build_metadata(ref_data)
            new_data = without_build_metadata(new_data)
        if ref_data != new_data:
            offsets = [i for i, (a, b) in enumerate(zip(ref_data, new_data)) if a != b]
            print(f"FAIL segment {index} at 0x{address:08x}: {len(offsets)} differing bytes, "
                  f"first offset 0x{offsets[0]:x}")
            identical = False
        else:
            print(f"PASS segment {index} at 0x{address:08x}: {len(ref_data)} bytes")
    if identical:
        print("PASS all application payload bytes match except permitted build metadata")
    return identical


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    raise SystemExit(0 if compare(args.reference, args.candidate) else 1)
