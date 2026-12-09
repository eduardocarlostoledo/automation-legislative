import unittest

from appV2 import assess_match, process_content


class AppV2Tests(unittest.TestCase):
    def test_process_content_detects_a_match_for_repeated_terms(self):
        content = """
EXPTE. 123-A/2024 PROYECTOS DE LEY
A LA COMISIÓN
Se aprueba la ley de salud pública.
PROYECTO DE LEY
La ley de salud pública se aprueba con recursos.
"""

        rows, counts = process_content(content, 0.4, 0.55)

        self.assertTrue(rows)
        self.assertEqual(rows[0].id, '123-A/2024')
        self.assertIn(rows[0].verdict, {'MATCH', 'BORDERLINE'})
        self.assertIn('MATCH', counts)

    def test_assess_match_treats_title_only_overlap_as_borderline(self):
        copete = 'PROYECTO DE LEY Del diputado Arjol, proponiendo modificar varios artículos de la ley.'
        proyecto = 'LA CÁMARA DE REPRESENTANTES SANCIONA CON FUERZA DE LEY.'

        verdict, _, _, _, reasons = assess_match(copete, proyecto, min_ratio=0.4, borderline=0.55)

        self.assertEqual(verdict, 'BORDERLINE')
        self.assertTrue(reasons)


if __name__ == '__main__':
    unittest.main()
