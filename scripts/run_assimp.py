"""Export a single 3MF file through the native Assimp C API."""

import argparse
import ctypes
import os
from pathlib import Path

AI_PROCESS_TRIANGULATE = 0x8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()

    assimp = ctypes.CDLL(str(args.library.resolve()))
    assimp.aiImportFile.argtypes = (ctypes.c_char_p, ctypes.c_uint)
    assimp.aiImportFile.restype = ctypes.c_void_p
    assimp.aiExportScene.argtypes = (
        ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint,
    )
    assimp.aiExportScene.restype = ctypes.c_int
    assimp.aiReleaseImport.argtypes = (ctypes.c_void_p,)
    assimp.aiReleaseImport.restype = None
    assimp.aiGetErrorString.restype = ctypes.c_char_p

    scene = assimp.aiImportFile(os.fsencode(args.source), AI_PROCESS_TRIANGULATE)
    if not scene:
        parser.exit(1, f"Assimp import failed: {assimp.aiGetErrorString().decode()}\n")
    try:
        if assimp.aiExportScene(scene, b'stlb', os.fsencode(args.output), 0) != 0:
            parser.exit(1, f"Assimp export failed: {assimp.aiGetErrorString().decode()}\n")
    finally:
        assimp.aiReleaseImport(scene)


if __name__ == '__main__':
    main()
