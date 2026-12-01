import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from check_relations import validate_relations


class RelationContracts(unittest.TestCase):
    def setUp(self):
        self.dictionary=json.loads((ROOT/'corpus/contracts/relation-types.json').read_text())
        self.units={
            'OM.P04':{'kind':'pattern','relations':[{
                'type':'requires_result','target':'OM.P14',
                'note':'Admission uses a prepared next step.',
                'condition':'The next step has not yet been adequately prepared.',
                'result':'A scoped operation, inputs, product and receiving use.',
                'reuse_or_stop':'Reuse a qualified current result; a supplier link is not a mandatory call.'}]},
            'OM.P14':{'kind':'pattern','relations':[]},
            'OM.M11':{'kind':'model','relations':[]},
        }
        self.contracts={'contracts':[{'source':'OM.P14','target':'OM.P04',
            'metadata_edge':{'source':'OM.P04','type':'requires_result','target':'OM.P14'},
            'direction':'target_result_to_source_input'}]}

    def errors(self):
        return validate_relations(self.units,{},self.dictionary,self.contracts)

    def test_published_relation_contracts_declare_public_distribution(self):
        for filename in ('pattern-continuations.json', 'relation-examples.json', 'relation-types.json'):
            with self.subTest(filename=filename):
                contract = json.loads((ROOT / 'corpus/contracts' / filename).read_text())
                self.assertEqual(contract['distribution'], 'public')

    def test_dependency_and_continuation_have_opposite_valid_directions(self):
        self.assertEqual(self.errors(),[])
        wrong=copy.deepcopy(self.contracts)
        wrong['contracts'][0]['direction']='source_result_to_target_input'
        self.assertTrue(validate_relations(self.units,{},self.dictionary,wrong))

    def test_required_input_cannot_lose_its_activation_condition(self):
        del self.units['OM.P04']['relations'][0]['condition']
        self.assertTrue(any('missing condition' in e for e in self.errors()))

    def test_model_is_not_an_alternative_method(self):
        self.contracts={'contracts':[]}
        row=self.units['OM.P04']['relations'][0]
        row.update(type='offers_alternative',target='OM.M11')
        self.assertTrue(any('incompatible' in e for e in self.errors()))

    def test_explanatory_edge_cannot_stand_in_for_receiving_contract(self):
        self.units['OM.P04']['relations'][0]['type']='explains'
        self.contracts['contracts'][0]['metadata_edge']['type']='explains'
        self.assertTrue(any('not this continuation' in e for e in self.errors()))

    def test_unknown_type_and_duplicate_are_reported(self):
        row=self.units['OM.P04']['relations'][0]
        row['type']='next_whatever'
        self.assertTrue(any('unknown relation type' in e for e in self.errors()))
        row['type']='requires_result'
        self.units['OM.P04']['relations'].append(copy.deepcopy(row))
        self.assertTrue(any('duplicate relation' in e for e in self.errors()))


if __name__=='__main__':
    unittest.main()
