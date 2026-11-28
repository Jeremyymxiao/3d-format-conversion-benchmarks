"""Regenerate the four synthetic samples in fixtures/."""

from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_STORED, ZipFile, ZipInfo

FIXTURES = Path(__file__).resolve().parents[1] / 'fixtures'
MODEL = '3D/part.model'
CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
CONTENT_TYPES = '''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Default Extension="config" ContentType="application/xml"/>
</Types>'''
RELATIONSHIPS = f'''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="model" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/{MODEL}"/>
</Relationships>'''


def box(object_id, size, origin=(0, 0, 0), *, missing_triangle=False):
    x, y, z = size
    vertices = [(0, 0, 0), (x, 0, 0), (x, y, 0), (0, y, 0),
                (0, 0, z), (x, 0, z), (x, y, z), (0, y, z)]
    # Counterclockwise corners as seen from outside each face.
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    triangles = []
    for a, b, c, d in faces:
        triangles.extend([(a, b, c), (a, c, d)])
    if missing_triangle:
        triangles.pop()

    vertex_xml = ''.join(
        f'<vertex x="{a + origin[0]}" y="{b + origin[1]}" z="{c + origin[2]}"/>'
        for a, b, c in vertices
    )
    triangle_xml = ''.join(
        f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in triangles
    )
    return (
        f'<object id="{object_id}" type="model"><mesh>'
        f'<vertices>{vertex_xml}</vertices><triangles>{triangle_xml}</triangles>'
        '</mesh></object>'
    )


def write_3mf(name, resources, *, item=1, unit='millimeter', extension='', settings=''):
    metadata = ''
    attributes = ''
    if extension:
        attributes = (
            f' xmlns:example="{escape(extension)}" requiredextensions="example"'
        )
    if settings:
        metadata = '<metadata name="Application">3D Converter Benchmark</metadata>'
    model = (
        f'<model xmlns="{CORE}" unit="{unit}"{attributes}>'
        f'{metadata}<resources>{resources}</resources>'
        f'<build><item objectid="{item}"/></build></model>'
    )
    entries = {'[Content_Types].xml': CONTENT_TYPES, '_rels/.rels': RELATIONSHIPS, MODEL: model}
    if settings:
        entries['Metadata/model_settings.config'] = settings

    with ZipFile(FIXTURES / name, 'w') as package:
        for entry, contents in entries.items():
            info = ZipInfo(entry, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            package.writestr(info, contents.encode('utf-8'), compress_type=ZIP_STORED)


def main():
    FIXTURES.mkdir(exist_ok=True)
    write_3mf('inch-box.3mf', box(1, (1, 0.5, 0.25)), unit='inch')
    write_3mf('open-box.3mf', box(1, (12, 10, 8), missing_triangle=True))
    write_3mf(
        'required-extension.3mf', box(1, (12, 10, 8)),
        extension='https://example.org/3mf/benchmark/unknown-extension',
    )

    block = box(1, (12, 10, 8))
    cutter = box(2, (3, 2, 10), (4, 3, -1))
    assembly = '''<object id="3" type="model"><components>
      <component objectid="1"/><component objectid="2"/>
    </components></object>'''
    roles = '''<config><object id="3">
      <part id="1" subtype="normal_part"/><part id="2" subtype="negative_part"/>
    </object></config>'''
    write_3mf('through-hole.3mf', block + cutter + assembly, item=3, settings=roles)


if __name__ == '__main__':
    main()
