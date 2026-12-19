"""Regression checks for the tables, additional examples and error accounting."""
import unittest
from experiments import read, OUTPUT, SCORES, summarize, probe, Study, heldout, retrieval_checks, audit_sensitivity
from engine import tokens


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.st = Study()
        cls.report = read(OUTPUT)

    def test_confusion(self):
        result = probe(self.st)
        self.assertEqual(result, self.report['probe'])
        self.assertEqual(result['sweep']['0.5']['original'], [18,2,0,6])
        for groups in result['sweep'].values():
            for name,counts in groups.items():
                self.assertEqual(sum(counts),26 if name=='original' else 12)
        original = {tuple(tokens(q['text'])) for q in self.st.questions}
        self.assertTrue(all(tuple(tokens(r['question'])) not in original for r in result['rows']
                            if r['group'].startswith('new_')))

    def test_statistics(self):
        data=read(SCORES)
        for name in ('positive','tuned'):
            self.assertEqual(summarize(data,name=='tuned'),self.report[name])

    def test_checks(self):
        self.assertEqual(heldout(self.st),self.report['heldout'])
        self.assertEqual(audit_sensitivity(),self.report['audit_sensitivity'])

    def test_search(self):
        self.assertEqual(retrieval_checks(self.st),self.report['retrieval'])
        with self.assertRaises(ValueError):
            self.st.search([],penalty=-1)


if __name__=='__main__':
    unittest.main()
