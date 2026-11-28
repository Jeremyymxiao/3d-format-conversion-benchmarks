"""Import a 3MF with the ThreeMF_io extension and export it as binary STL."""

import importlib.util
from pathlib import Path
import sys

import bpy


def main():
    extension, source, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index('--') + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    units = bpy.context.scene.unit_settings
    units.system = 'METRIC'
    units.scale_length = 0.001
    units.length_unit = 'MILLIMETERS'

    spec = importlib.util.spec_from_file_location('ThreeMF_io', extension / '__init__.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module.register()

    result = bpy.ops.import_mesh.threemf(filepath=str(source))
    if 'FINISHED' not in result or not any(obj.type == 'MESH' for obj in bpy.context.scene.objects):
        raise RuntimeError('The 3MF import produced no mesh')
    result = bpy.ops.wm.stl_export(
        filepath=str(output),
        ascii_format=False,
        use_scene_unit=False,
        forward_axis='Y',
        up_axis='Z',
    )
    if 'FINISHED' not in result:
        raise RuntimeError('Binary STL export did not finish')


if __name__ == '__main__':
    main()
