#!/usr/bin/env python3
"""Inventory visible, slide-local editability indicators in a PPTX package."""

import argparse
import json
from pathlib import Path, PurePosixPath
import posixpath
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

PACKAGE_RELATIONSHIPS = '{http://schemas.openxmlformats.org/package/2006/relationships}'
NAMESPACE_FAMILIES = (
    ('http://schemas.openxmlformats.org/presentationml/2006/main',
     'http://schemas.openxmlformats.org/drawingml/2006/main',
     'http://schemas.openxmlformats.org/officeDocument/2006/relationships'),
    ('http://purl.oclc.org/ooxml/presentationml/main',
     'http://purl.oclc.org/ooxml/drawingml/main',
     'http://purl.oclc.org/ooxml/officeDocument/relationships'),
)
MAX_XML_BYTES = 16 * 1024 * 1024


def read_xml(archive, part):
    try:
        entry = archive.getinfo(part)
    except KeyError:
        raise ValueError(f'Missing XML package part: {part}') from None
    if entry.file_size > MAX_XML_BYTES:
        raise ValueError(f'XML package part exceeds 16 MiB: {part}')
    data = archive.read(entry)
    upper = data.replace(b'\x00', b'').upper()
    if b'<!DOCTYPE' in upper or b'<!ENTITY' in upper:
        raise ValueError(f'Unsupported DTD or entity declaration: {part}')
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise ValueError(f'Invalid XML in {part}: {exc}') from exc


def related_part(source, relationship):
    if relationship.get('TargetMode') not in (None, 'Internal'):
        raise ValueError('Slide and presentation relationships must use internal targets.')
    target = relationship.get('Target', '')
    url = urlsplit(target)
    path = unquote(url.path)
    if not path or '\\' in path or url.scheme or url.netloc or url.query or url.fragment:
        raise ValueError(f'Invalid internal part target: {target}')
    candidate = path.lstrip('/') if path.startswith('/') else posixpath.join(posixpath.dirname(source), path)
    part = posixpath.normpath(candidate)
    if part in ('.', '..') or part.startswith('../'):
        raise ValueError(f'Internal part target leaves the package: {target}')
    return part


def relationship_elements(archive, part):
    root = read_xml(archive, part)
    if root.tag != PACKAGE_RELATIONSHIPS + 'Relationships':
        raise ValueError(f'Invalid relationship part: {part}')
    return root.findall(PACKAGE_RELATIONSHIPS + 'Relationship')


def presentation_part(archive):
    relationships = relationship_elements(archive, '_rels/.rels')
    accepted_types = {family[2] + '/officeDocument' for family in NAMESPACE_FAMILIES}
    matches = [item for item in relationships if item.get('Type') in accepted_types]
    if len(matches) != 1:
        raise ValueError('Expected exactly one main Office document relationship.')
    return related_part('', matches[0])


def namespaces(presentation):
    for p, a, r in NAMESPACE_FAMILIES:
        if presentation.tag == f'{{{p}}}presentation':
            return f'{{{p}}}', f'{{{a}}}', f'{{{r}}}'
    raise ValueError('The main package part is not a PowerPoint presentation.')


def integer_attribute(node, name):
    try:
        return int(node.attrib[name])
    except (AttributeError, KeyError, ValueError):
        raise ValueError(f'Expected integer {name}.') from None


def slide_parts(archive, part, presentation, p, r):
    entries = presentation.findall(f'{p}sldIdLst/{p}sldId')
    if not entries:
        return []
    directory, name = posixpath.split(part)
    rel_path = posixpath.join(directory, '_rels', name + '.rels')
    relationships = {}
    for item in relationship_elements(archive, rel_path):
        key = item.get('Id')
        if not key or key in relationships:
            raise ValueError(f'Missing or duplicate relationship ID in {rel_path}.')
        relationships[key] = item
    parts = []
    for item in entries:
        key = item.get(r + 'id')
        relationship = relationships.get(key)
        if relationship is None or relationship.get('Type') != r[1:-1] + '/slide':
            raise ValueError(f'Expected slide relationship for {key!r}.')
        parts.append(related_part(part, relationship))
    return parts


CONTENT_TYPES = '{http://schemas.openxmlformats.org/package/2006/content-types}'
RASTER_TYPES = {
    'image/png', 'image/jpeg', 'image/gif', 'image/bmp', 'image/tiff',
    'image/webp', 'image/x-png', 'image/x-ms-bmp',
}
VECTOR_TYPES = {'image/svg+xml', 'image/emf', 'image/wmf', 'image/x-emf', 'image/x-wmf'}
TABLE_NAMESPACES = {
    'http://schemas.openxmlformats.org/drawingml/2006/table',
    'http://purl.oclc.org/ooxml/drawingml/table',
}
CHART_NAMESPACES = {
    'http://schemas.openxmlformats.org/drawingml/2006/chart',
    'http://purl.oclc.org/ooxml/drawingml/chart',
}
FIELDS = ('text', 'shapes', 'tables', 'charts', 'raster_pictures', 'vector_pictures', 'unknown_objects')
CATEGORIES = ('native-indicators', 'mixed', 'raster-only', 'vector-picture-only', 'unknown')


def relationship_map(archive, part):
    directory, name = posixpath.split(part)
    rel_path = posixpath.join(directory, '_rels', name + '.rels')
    if rel_path not in archive.namelist():
        return {}
    relationships = {}
    for item in relationship_elements(archive, rel_path):
        key = item.get('Id')
        if not key or key in relationships:
            raise ValueError(f'Missing or duplicate relationship ID in {rel_path}.')
        relationships[key] = item
    return relationships


def content_types(archive):
    root = read_xml(archive, '[Content_Types].xml')
    if root.tag != CONTENT_TYPES + 'Types':
        raise ValueError('Invalid content types part.')
    parts = {unquote(item.get('PartName', '')).lstrip('/'): item.get('ContentType', '')
             for item in root.findall(CONTENT_TYPES + 'Override')}
    extensions = {item.get('Extension', '').casefold(): item.get('ContentType', '')
                  for item in root.findall(CONTENT_TYPES + 'Default')}
    return parts, extensions


def name_of(tag):
    return tag.rsplit('}', 1)[-1]


def hidden(node, p):
    properties = node.find(f'./*/{p}cNvPr')
    return properties is not None and properties.get('hidden') in ('1', 'true')


def directly_off_canvas(node, canvas, p, a):
    transform = node.find(f'{p}spPr/{a}xfrm')
    if transform is None:
        transform = node.find(f'{p}xfrm')
    if transform is None or transform.get('rot', '0') != '0' or canvas is None:
        return False
    try:
        offset, size = transform.find(a + 'off'), transform.find(a + 'ext')
        x, y = integer_attribute(offset, 'x'), integer_attribute(offset, 'y')
        width, height = integer_attribute(size, 'cx'), integer_attribute(size, 'cy')
    except ValueError:
        return False
    return x >= canvas[0] or y >= canvas[1] or x + width <= 0 or y + height <= 0


def paint(fill, a):
    """Return whether an explicitly supplied DrawingML fill is visible, or None."""
    if fill is None:
        return None
    if fill.find(a + 'noFill') is not None:
        return False
    solid = fill.find(a + 'solidFill')
    if solid is not None:
        alpha = [item.get('val') for item in solid.iter(a + 'alpha')]
        return not any(value in ('0', '0%') for value in alpha)
    if any(fill.find(a + name) is not None for name in ('gradFill', 'pattFill', 'blipFill', 'grpFill')):
        return True
    return None


def visible_text(body, a):
    if body is None:
        return False
    for paragraph in body.findall(a + 'p'):
        default = paint(paragraph.find(f'{a}pPr/{a}defRPr'), a)
        for run in paragraph.findall(a + 'r'):
            appearance = paint(run.find(a + 'rPr'), a)
            if appearance is None:
                appearance = default
            if appearance is not False and run.findtext(a + 't', '').strip():
                return True
    return False


def direct_shape(node, p, a):
    props = node.find(p + 'spPr')
    if props is None:
        return False
    fill = paint(props, a)
    line = paint(props.find(a + 'ln'), a)
    if fill is True or line is True:
        return True
    return (fill is None or line is None) and node.find(p + 'style') is not None and (
        props.find(a + 'prstGeom') is not None or props.find(a + 'custGeom') is not None
    )


def internal_target(archive, source, relations, relation_id, kind, r):
    relationship = relations.get(relation_id)
    if relationship is None or relationship.get('Type') != r[1:-1] + '/' + kind:
        return None
    if relationship.get('TargetMode') == 'External':
        return None
    target = related_part(source, relationship)
    return target if target in archive.namelist() else None


def picture_kind(archive, part, blip, relations, types, a, r):
    if blip is None or blip.get(r + 'link') is not None:
        return 'unknown_objects'
    if any(item.get('amt') in ('0', '0%') for item in blip.findall(a + 'alphaModFix')):
        return None
    svg = next((node for node in blip.iter() if name_of(node.tag) == 'svgBlip'), None)
    if svg is not None:
        return ('vector_pictures' if internal_target(archive, part, relations, svg.get(r + 'embed'), 'image', r)
                else 'unknown_objects')
    target = internal_target(archive, part, relations, blip.get(r + 'embed'), 'image', r)
    if target is None:
        return 'unknown_objects'
    overrides, defaults = types
    mime = overrides.get(target, defaults.get(PurePosixPath(target).suffix.lstrip('.').casefold(), '')).casefold()
    if mime in RASTER_TYPES:
        return 'raster_pictures'
    if mime in VECTOR_TYPES:
        return 'vector_pictures'
    return 'unknown_objects'


def graphic_kind(archive, part, node, relations, a, r):
    data = node.find(f'{a}graphic/{a}graphicData')
    if data is not None and data.get('uri') in TABLE_NAMESPACES and data.find(a + 'tbl') is not None:
        return 'tables'
    if data is not None and data.get('uri') in CHART_NAMESPACES:
        chart = data.find(f"{{{data.get('uri')}}}chart")
        if chart is not None and internal_target(archive, part, relations, chart.get(r + 'id'), 'chart', r):
            return 'charts'
    return 'unknown_objects'


def category(counts):
    native = any(counts[key] for key in ('text', 'shapes', 'tables', 'charts'))
    pictures = counts['raster_pictures'] + counts['vector_pictures']
    if native and (pictures or counts['unknown_objects']):
        return 'mixed'
    if native:
        return 'native-indicators'
    if counts['unknown_objects']:
        return 'unknown'
    if counts['raster_pictures'] and not counts['vector_pictures']:
        return 'raster-only'
    if counts['vector_pictures'] and not counts['raster_pictures']:
        return 'vector-picture-only'
    return 'unknown'


def count_shapes(archive, part, tree, relations, types, canvas, p, a, r, counts):
    for node in tree:
        if node.tag in (p + 'nvGrpSpPr', p + 'grpSpPr', p + 'extLst'):
            continue
        if hidden(node, p) or directly_off_canvas(node, canvas, p, a):
            continue
        if node.tag == p + 'grpSp':
            count_shapes(archive, part, node, relations, types, None, p, a, r, counts)
            continue
        if node.tag == p + 'sp':
            if visible_text(node.find(p + 'txBody'), a):
                counts['text'] += 1
            picture_fill = node.find(f'{p}spPr/{a}blipFill')
            if picture_fill is not None:
                key = picture_kind(archive, part, picture_fill.find(a + 'blip'), relations, types, a, r)
                if key is not None:
                    counts[key] += 1
                if paint(node.find(f'{p}spPr/{a}ln'), a) is True:
                    counts['shapes'] += 1
            elif direct_shape(node, p, a):
                counts['shapes'] += 1
            continue
        if node.tag == p + 'graphicFrame':
            key = graphic_kind(archive, part, node, relations, a, r)
        elif node.tag == p + 'pic':
            blip = node.find(f'{p}blipFill/{a}blip')
            key = picture_kind(archive, part, blip, relations, types, a, r)
        elif node.tag == p + 'cxnSp':
            key = 'shapes' if direct_shape(node, p, a) else None
        else:
            key = 'unknown_objects'
        if key is not None:
            counts[key] += 1


def inspect_slide(archive, part, number, types, canvas, p, a, r):
    slide = read_xml(archive, part)
    if slide.tag != p + 'sld':
        raise ValueError(f'Invalid slide part: {part}')
    tree = slide.find(f'{p}cSld/{p}spTree')
    if tree is None:
        raise ValueError(f'Missing shape tree in {part}.')
    relations = relationship_map(archive, part)
    counts = dict.fromkeys(FIELDS, 0)
    count_shapes(archive, part, tree, relations, types, canvas, p, a, r, counts)
    background = slide.find(f'{p}cSld/{p}bg/{p}bgPr/{a}blipFill/{a}blip')
    if background is not None:
        key = picture_kind(archive, part, background, relations, types, a, r)
        if key is not None:
            counts[key] += 1
    return {'number': number, 'part': part, 'category': category(counts), **counts}


def audit(path):
    if path.suffix.casefold() != '.pptx':
        raise ValueError('Supply a .pptx file.')
    with ZipFile(path) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('The ZIP contains duplicate package part names.')
        part = presentation_part(archive)
        presentation = read_xml(archive, part)
        p, a, r = namespaces(presentation)
        slide_size = presentation.find(p + 'sldSz')
        canvas = None
        if slide_size is not None:
            canvas = integer_attribute(slide_size, 'cx'), integer_attribute(slide_size, 'cy')
            if min(canvas) <= 0:
                raise ValueError('Slide canvas dimensions must be positive.')
        types = content_types(archive)
        slides = [inspect_slide(archive, target, number, types, canvas, p, a, r)
                  for number, target in enumerate(slide_parts(archive, part, presentation, p, r), 1)]
    summary = {key: sum(item['category'] == key for item in slides) for key in CATEGORIES}
    return {'schema': 'pptx-editability-v1', 'file': path.name, 'slide_count': len(slides),
            'summary': summary, 'slides': slides}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.deck), indent=2, ensure_ascii=False))
    except (OSError, ValueError, UnicodeError, BadZipFile, RuntimeError) as error:
        parser.exit(2, f'Error: {error}\n')


if __name__ == '__main__':
    main()
