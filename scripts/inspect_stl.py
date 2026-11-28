"""Read dimensions, triangle and edge counts, and signed volume from binary STL."""

import argparse
import json
import math
import struct
from collections import Counter
from pathlib import Path

FACET = struct.Struct('<12fH')
HEADER_SIZE = 84


def inspect_stl(path):
    data = path.read_bytes()
    if len(data) < HEADER_SIZE:
        raise ValueError('File is too short for a binary STL header')
    count, = struct.unpack_from('<I', data, 80)
    if count == 0 or len(data) != HEADER_SIZE + count * FACET.size:
        raise ValueError('Binary STL facet count does not match the file size')

    minimum = [math.inf] * 3
    maximum = [-math.inf] * 3
    edges = Counter()
    degenerate_triangles = 0
    volumes = []
    for facet in FACET.iter_unpack(memoryview(data)[HEADER_SIZE:]):
        a, b, c = facet[3:6], facet[6:9], facet[9:12]
        for point in (a, b, c):
            if not all(map(math.isfinite, point)):
                raise ValueError('Found a non-finite vertex coordinate')
            for axis, coordinate in enumerate(point):
                minimum[axis] = min(minimum[axis], coordinate)
                maximum[axis] = max(maximum[axis], coordinate)

        abx, aby, abz = (b[i] - a[i] for i in range(3))
        acx, acy, acz = (c[i] - a[i] for i in range(3))
        cross = (aby * acz - abz * acy, abz * acx - abx * acz, abx * acy - aby * acx)
        if cross == (0.0, 0.0, 0.0):
            degenerate_triangles += 1

        for start, end in ((a, b), (b, c), (c, a)):
            edges[tuple(sorted((start, end)))] += 1

        bx, by, bz = b
        cx, cy, cz = c
        volumes.append(a[0] * (by * cz - bz * cy) +
                       a[1] * (bz * cx - bx * cz) +
                       a[2] * (bx * cy - by * cx))

    boundary_edges = sum(uses == 1 for uses in edges.values())
    non_manifold_edges = sum(uses > 2 for uses in edges.values())
    return {
        'triangles': count,
        'dimensions_mm': [round(maximum[i] - minimum[i], 6) for i in range(3)],
        'degenerate_triangles': degenerate_triangles,
        'boundary_edges': boundary_edges,
        'non_manifold_edges': non_manifold_edges,
        'signed_volume_mm3': (
            round(math.fsum(volumes) / 6, 6)
            if degenerate_triangles == boundary_edges == non_manifold_edges == 0
            else None
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stl', type=Path)
    args = parser.parse_args()
    try:
        result = inspect_stl(args.stl)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
