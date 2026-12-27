#!/usr/bin/env python3
"""Read MPEG audio duration without external binaries; handles MP3 Layer III/Xing files."""
from __future__ import annotations

from pathlib import Path


def _header(data: bytes, offset: int):
    if offset + 4 > len(data):
        return None
    word = int.from_bytes(data[offset:offset + 4], "big")
    if word >> 21 != 0x7FF:
        return None
    version = (word >> 19) & 0b11  # 3=MPEG1, 2=MPEG2, 0=MPEG2.5
    layer = (word >> 17) & 0b11
    protection_bit = (word >> 16) & 1
    bitrate_index = (word >> 12) & 0b1111
    sample_index = (word >> 10) & 0b11
    padding = (word >> 9) & 1
    channel_mode = (word >> 6) & 0b11
    if version == 1 or layer != 1 or bitrate_index in (0, 15) or sample_index == 3:
        return None
    mpeg1_bitrates = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
    mpeg2_bitrates = (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0)
    rates = (44100, 48000, 32000)
    rate = rates[sample_index] // (1 if version == 3 else 2 if version == 2 else 4)
    bitrate = (mpeg1_bitrates if version == 3 else mpeg2_bitrates)[bitrate_index] * 1000
    samples = 1152 if version == 3 else 576
    frame_len = (144 if version == 3 else 72) * bitrate // rate + padding
    mono = channel_mode == 3
    side_info = (17 if mono else 32) if version == 3 else (9 if mono else 17)
    xing_offset = offset + 4 + (0 if protection_bit else 2) + side_info
    return version, rate, bitrate, samples, frame_len, xing_offset


def duration(path: str | Path) -> float:
    """Return duration in seconds, using Xing/Info frame count or summed MPEG frames."""
    data = Path(path).read_bytes()
    start = 0
    if data.startswith(b"ID3") and len(data) >= 10:
        tag_size = sum((data[6 + i] & 0x7F) << (7 * (3 - i)) for i in range(4))
        start = 10 + tag_size + (10 if data[5] & 0x10 else 0)
    frame_offset = next((i for i in range(start, min(len(data) - 4, start + 4096))
                         if _header(data, i)), None)
    if frame_offset is None:
        raise ValueError(f"{path}: no MPEG Layer III frame found")
    info = _header(data, frame_offset)
    _, rate, _, samples, frame_len, xing_offset = info
    if data[xing_offset:xing_offset + 4] in (b"Xing", b"Info"):
        flags = int.from_bytes(data[xing_offset + 4:xing_offset + 8], "big")
        if flags & 1:
            frames = int.from_bytes(data[xing_offset + 8:xing_offset + 12], "big")
            if frames > 0:
                return frames * samples / rate

    # Fallback for MP3s without a Xing frame count: sum contiguous audio frames.
    cursor = frame_offset
    frames = 0
    while cursor + 4 <= len(data):
        current = _header(data, cursor)
        if current is None:
            break
        _, current_rate, _, current_samples, current_len, _ = current
        if current_len <= 4 or cursor + current_len > len(data):
            break
        frames += current_samples / current_rate
        cursor += current_len
    if not frames:
        raise ValueError(f"{path}: no complete MPEG Layer III frames found")
    return frames
