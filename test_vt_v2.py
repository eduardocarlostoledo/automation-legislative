import unittest

from vtV2 import assess_match, detect_sanction_type, extract_section, has_sanction_reference, split_entries, DICTAMEN_RE, PROYECTO_RE


class VTV2Tests(unittest.TestCase):
    def test_split_entries_extracts_numbered_items(self):
        content = """
        10 - LEY DE PROTECCIÓN AMBIENTAL
        Algunos párrafos aquí.
        
        11 - DECLARACIÓN SOBRE EDUCACIÓN
        Más contenido aquí.
        """
        entries = split_entries(content)
        
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0][0], '10')
        self.assertEqual(entries[0][1], 'LEY DE PROTECCIÓN AMBIENTAL')
        self.assertEqual(entries[1][0], '11')

    def test_extract_section_finds_dictamen(self):
        content = """DICTAMEN DE COMISIÓN
Se recomienda aprobar el proyecto sobre educación superior con todas sus disposiciones.
Se consideran positivos los impactos esperados.
PROYECTO DE LEY"""
        dictamen = extract_section(content, DICTAMEN_RE)
        
        self.assertTrue(len(dictamen) > 10)
        self.assertIn('recomienda', dictamen.lower())

    def test_detect_sanction_type_recognizes_ley(self):
        content = "Ver LEY VI - N° 365 en Apéndice"
        tipo = detect_sanction_type(content)
        self.assertEqual(tipo, 'LEY')

    def test_detect_sanction_type_recognizes_declaracion(self):
        content = "C.R./D. 359-2026/27 - Declaración"
        tipo = detect_sanction_type(content)
        self.assertEqual(tipo, 'DECLARACION')

    def test_detect_sanction_type_recognizes_resolucion(self):
        content = "C.R./R. 19-2026/27 - Resolución"
        tipo = detect_sanction_type(content)
        self.assertEqual(tipo, 'RESOLUCION')

    def test_has_sanction_reference_detects_pattern(self):
        content = "Ver LEY VI - N° 365 en Apéndice"
        result = has_sanction_reference(content)
        self.assertTrue(result)

    def test_has_sanction_reference_no_false_positive(self):
        content = "Contenido normal sin referencias a apéndices"
        result = has_sanction_reference(content)
        self.assertFalse(result)

    def test_assess_match_detects_strong_overlap(self):
        title = "Ley de Educación Superior"
        dictamen = "Se aprueba la reforma de educación superior."
        proyecto = "El proyecto modifica la ley de educación superior."
        
        verdict, ratio, inter, reasons = assess_match(title, dictamen, proyecto, min_ratio=0.4, borderline=0.55)
        
        self.assertIn(verdict, {'MATCH', 'BORDERLINE'})
        self.assertTrue(len(inter) > 0)

    def test_assess_match_detects_weak_overlap(self):
        title = "Ley especial sobre transportes"
        dictamen = "Se aprueba."
        proyecto = "Proyecto de transportes regulación."
        
        verdict, ratio, inter, reasons = assess_match(title, dictamen, proyecto, min_ratio=0.4, borderline=0.55)
        
        self.assertIn(verdict, {'BORDERLINE', 'MATCH'})


if __name__ == '__main__':
    unittest.main()
