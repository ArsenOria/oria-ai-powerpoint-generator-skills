import copy
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'examples'
AUDIT_PATH = ROOT / 'skills/pptx-editability-audit/scripts/audit_pptx.py'
COMPARE_PATH = ROOT / 'skills/powerpoint-export-comparison/scripts/compare_exports.py'
AUDIT = runpy.run_path(str(AUDIT_PATH))
COMPARE = runpy.run_path(str(COMPARE_PATH))
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
PKG = '{http://schemas.openxmlformats.org/package/2006/relationships}'
CT = '{http://schemas.openxmlformats.org/package/2006/content-types}'


def change_deck(directory, filename, replacements):
    target = Path(directory) / filename
    with zipfile.ZipFile(EXAMPLES / filename) as source, zipfile.ZipFile(target, 'w') as destination:
        for entry in source.infolist():
            data = source.read(entry)
            if entry.filename in replacements:
                content = ET.fromstring(data)
                replacements[entry.filename](content)
                data = ET.tostring(content)
            destination.writestr(entry, data)
    return target


def second_slide(tree):
    return tree.find(f'{P}cSld/{P}spTree')


class AuditTests(unittest.TestCase):
    def test_examples_are_exact_and_original_is_read_only(self):
        for kind in ('native', 'mixed'):
            with self.subTest(kind=kind):
                path = EXAMPLES / f'shorebird-{kind}.pptx'
                before = hashlib.sha256(path.read_bytes()).digest()
                run = subprocess.run([sys.executable, '-B', str(AUDIT_PATH), str(path)],
                                     check=True, stdout=subprocess.PIPE)
                expected = (EXAMPLES / f'shorebird-{kind}-audit.json').read_bytes()
                self.assertEqual(run.stdout, expected)
                self.assertEqual(hashlib.sha256(path.read_bytes()).digest(), before)

    def test_native_table_chart_and_mixed_slide(self):
        native = AUDIT['audit'](EXAMPLES / 'shorebird-native.pptx')
        mixed = AUDIT['audit'](EXAMPLES / 'shorebird-mixed.pptx')
        self.assertEqual(native['slides'][1]['tables'], 1)
        self.assertEqual(native['slides'][2]['charts'], 1)
        self.assertEqual([item['category'] for item in mixed['slides']],
                         ['native-indicators', 'raster-only', 'mixed'])

    def test_deck_order_uses_presentation_relationships(self):
        def place_picture_first(root):
            slides = root.find(P + 'sldIdLst')
            middle = slides[1]
            slides.remove(middle)
            slides.insert(0, middle)

        with tempfile.TemporaryDirectory() as directory:
            altered = change_deck(directory, 'shorebird-mixed.pptx', {'ppt/presentation.xml': place_picture_first})
            result = AUDIT['audit'](altered)
        self.assertEqual(result['slides'][0]['category'], 'raster-only')

    def test_raster_inside_shape_fill(self):
        def make_picture_a_shape(root):
            tree = second_slide(root)
            picture = tree.find(P + 'pic')
            shape = ET.SubElement(tree, P + 'sp')
            props = ET.SubElement(shape, P + 'spPr')
            fill = copy.deepcopy(picture.find(P + 'blipFill'))
            fill.tag = A + 'blipFill'
            props.append(fill)
            tree.remove(picture)

        with tempfile.TemporaryDirectory() as directory:
            altered = change_deck(directory, 'shorebird-mixed.pptx', {'ppt/slides/slide2.xml': make_picture_a_shape})
            result = AUDIT['audit'](altered)
        self.assertEqual(result['slides'][1]['category'], 'raster-only')
        self.assertEqual(result['slides'][1]['shapes'], 0)

    def test_hidden_and_transparent_text_on_raster_slide(self):
        def add_text(root):
            for hidden in ('0', '1'):
                shape = ET.SubElement(second_slide(root), P + 'sp')
                nv = ET.SubElement(shape, P + 'nvSpPr')
                ET.SubElement(nv, P + 'cNvPr', {'hidden': hidden})
                body = ET.SubElement(shape, P + 'txBody')
                run = ET.SubElement(ET.SubElement(body, A + 'p'), A + 'r')
                ET.SubElement(run, A + 't').text = 'Unseen native text'
                if hidden == '0':
                    fill = ET.SubElement(ET.SubElement(run, A + 'rPr'), A + 'solidFill')
                    ET.SubElement(ET.SubElement(fill, A + 'srgbClr'), A + 'alpha', {'val': '0'})

        with tempfile.TemporaryDirectory() as directory:
            altered = change_deck(directory, 'shorebird-mixed.pptx', {'ppt/slides/slide2.xml': add_text})
            result = AUDIT['audit'](altered)
        self.assertEqual(result['slides'][1]['category'], 'raster-only')
        self.assertEqual(result['slides'][1]['text'], 0)

    def test_external_reference_is_unknown(self):
        def make_external(root):
            image = next(item for item in root if item.get('Type', '').endswith('/image'))
            image.set('TargetMode', 'External')
            image.set('Target', 'https://example.com/image.png')

        with tempfile.TemporaryDirectory() as directory:
            altered = change_deck(directory, 'shorebird-mixed.pptx', {
                'ppt/slides/_rels/slide2.xml.rels': make_external,
            })
            result = AUDIT['audit'](altered)
        self.assertEqual(result['slides'][1]['category'], 'unknown')
        self.assertEqual(result['slides'][1]['raster_pictures'], 0)

    def test_vector_content_type_not_raster(self):
        def mark_vector(root):
            ET.SubElement(root, CT + 'Override', {
                'PartName': '/ppt/media/image-2-1.png', 'ContentType': 'image/svg+xml',
            })

        with zipfile.ZipFile(EXAMPLES / 'shorebird-mixed.pptx') as source:
            relations = ET.fromstring(source.read('ppt/slides/_rels/slide2.xml.rels'))
        picture = next(item for item in relations if item.get('Type', '').endswith('/image'))
        self.assertEqual(picture.get('Target'), '../media/image-2-1.png')
        with tempfile.TemporaryDirectory() as directory:
            altered = change_deck(directory, 'shorebird-mixed.pptx', {'[Content_Types].xml': mark_vector})
            result = AUDIT['audit'](altered)
        self.assertEqual(result['slides'][1]['category'], 'vector-picture-only')


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.review = json.loads((EXAMPLES / 'shorebird-review.json').read_text(encoding='utf-8'))

    def compare_in_temp(self, mod_audit=None):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for path in EXAMPLES.glob('*-audit.json'):
                (work / path.name).write_bytes(path.read_bytes())
            if mod_audit:
                mod_audit(work / 'shorebird-mixed-audit.json')
            review = work / 'review.json'
            review.write_text(json.dumps(self.review), encoding='utf-8')
            return COMPARE['compare'](review)

    def test_expected_comparison_and_exact_weighting(self):
        expected = (EXAMPLES / 'shorebird-comparison.md').read_text(encoding='utf-8')
        self.assertEqual(self.compare_in_temp() + '\n', expected)
        self.assertIn('Native candidate: 100.0/100', expected)
        self.assertIn('Mixed candidate: 60.0/100', expected)

    def test_missing_grade_is_pending_and_keeps_real_zero(self):
        del self.review['candidates'][1]['scores']['layout']
        output = self.compare_in_temp()
        self.assertIn('Mixed candidate: Pending (1 unscored)', output)
        self.assertIn('| Mixed candidate | Table and chart editability | 0/5 |', output)
        self.assertNotIn('Mixed candidate: 60.0/100', output)

    def test_brief_revision_mismatch_rejected(self):
        self.review['candidates'][1]['brief_id'] = 'another-revision'
        with self.assertRaisesRegex(ValueError, 'shared brief revision'):
            self.compare_in_temp()

    def test_weight_and_manual_evidence_bounds(self):
        self.review['criteria'][0]['weight'] = 1
        with self.assertRaisesRegex(ValueError, 'total exactly 100'):
            self.compare_in_temp()
        self.review['criteria'][0]['weight'] = 40
        self.review['candidates'][0]['scores']['facts']['slides'] = [4]
        with self.assertRaisesRegex(ValueError, 'slide number'):
            self.compare_in_temp()

    def test_failed_inventory_integrity_blocks_comparison(self):
        def tamper(path):
            audit = json.loads(path.read_text(encoding='utf-8'))
            audit['summary']['mixed'] = 0
            path.write_text(json.dumps(audit), encoding='utf-8')

        with self.assertRaisesRegex(ValueError, 'do not reconcile'):
            self.compare_in_temp(tamper)

    def test_inventory_path_is_sibling_only(self):
        self.review['candidates'][0]['inventory'] = '../other.json'
        with self.assertRaisesRegex(ValueError, 'sibling JSON'):
            self.compare_in_temp()


if __name__ == '__main__':
    unittest.main()
