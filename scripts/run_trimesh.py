"""Export a single 3MF scene with trimesh's default importer."""

import argparse
from pathlib import Path

import trimesh


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    scene = trimesh.load_scene(args.source)
    mesh = scene.to_mesh()
    args.output.write_bytes(trimesh.exchange.stl.export_stl(mesh))


if __name__ == '__main__':
    main()
