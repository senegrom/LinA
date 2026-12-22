"""R743: step G12 and R743's annotations adopted into the current corpus, and what moves, by kind of change. R742's
layer and change log rebuild byte for byte; outside 'r710' exactly the fields that step G12's rows name move, with their
values; the change log gains the G12 rows and moves the rows of step H that the errata module names, and nothing
else; the annotations move in the records R743's tables name; the kinds of change are built from the module's rows
(and a row of no kind stops it), and the path's test layers carry them cumulatively, each differing from the one
before in its kind's fields alone, the last equal to the new layer outside 'r710'; steps_of_move names the kinds, 'the
rest' and a move back; carriers() gives a text kind the text, the sites a reader of the field site and PK Zg 22's
support a class of cult supports, from R742's tables, and says 'not established' where it finds none; the functions
that compare results files, read p-values and hold 'carried forward' against a commit are R742's own, imported (their
controls are in R742's test); four things that those two tables do not see have controls here (lines at another
place; a p printed on a line, and R528's sides by its fractions; a result that a layer lacks; a number from 0 to 1
that the pattern does not read, such as a p in a column of a table); every reader of the current corpus is
classified (R742's 36 and R743's two); R742's adoption stops with a message (its examination's stop is tested in
R742's own test); the snapshot of f6ee3ad reproduces from git and is R742's state.
What only the chain yields is checked against the report where it exists. Its numbers are copied from the report into
three dicts, PINS_AFTER_CHAIN, PINS_P_ACROSS and PINS_DERIVED (such a pin holds the report still and cannot find an
error of the run that wrote it).
Since R746 added step G13, R743's own layer is R710's build without R746 (it rebuilds byte for byte), its R711-R714
values and manifest are those R746 found before regenerating them (reports/r746/before_r746.json), and the scripts
that came after R743's adoption (the three registered ones of R744 and R745, and R746's two) are classified by R746's
adoption round."""
import hashlib
import importlib.util
import inspect
import json
import subprocess
import sys
import types
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r743"
ADOPTION = REPORT / "current_corpus_adoption.json"
RESULTS = ROOT / "analysis" / "r743_current_corpus_adoption_results.txt"
R742_LAYER = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"
R742_LOG = "a6db861b3d6d64389dbdfd48a3d08accd03ef89fdc6436c0c3e0ea0ba8883ae7"
NEW_SCRIPTS = ["analysis/r743_current_corpus_adoption.py", "analysis/r743_petras_first_edition_errata.py"]
# R746's scripts (its errata module and its adoption), which read the layer and are classified by R746's adoption
# round: taken out of the scan here
R746_SCRIPTS = {"analysis/r746_dates_sites_phaistos_errata.py", "analysis/r746_current_corpus_adoption.py"}
# the reports as R743 left them, before R746 regenerated them (before_r746.json): 90fa2d2, by its full hash (R744
# and R745, which lie between, touched neither the layer nor R711-R714)
R746_SNAPSHOT_REV = "90fa2d2686bf54133c9135c778703af38b966698"

# ==================================================================================== PINS THAT ONLY THE CHAIN FILLS
# Filled by the lead from reports/r743/current_corpus_adoption.json after the chain: {dotted key of the report: value}.
# Empty until then.
PINS_AFTER_CHAIN: dict = (
    {'layer_sha256': {'pre_r743': 'dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e',
                      'current': '2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208'},
     'path.layers_sha256': {'pre_r743': 'dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e',
                            'pezb3_groups': '06f6a78933f16fa37f36cec108a7180dc278264be04878080c6f92f07a381111',
                            'pezc4_reading': '110a25efea155614513d87ab98bc1f4f5112fd0a17af9da13b215697b25ef3f2',
                            'sites': '5e5fa350eef8880d936b9d796ec603af782ef5e3566b005c0c0b45c55f120c08',
                            'pkzg22_support': 'e95fb7ea97d0cd2df050fc82d70b8c46c520d898afc64b050528ccdf4e853724',
                            'current': '2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208'},
     'path.steps': ["PE Zb 3's sign groups", "PE Zc 4's one reading", 'the sites', "PK Zg 22's support",
                    'the rest'],
     'invariants.changed_records': ['ANZb1', 'INZb1', 'PEZb3', 'PEZc4', 'PKZg22'],
     'invariants.annotated_records': ['ANZb1', 'CRZg3', 'INZb1', 'PE1', 'PE2', 'PEWy5', 'PEZb3', 'PEZc4', 'PEZg5',
                                      'PHWy42', 'PKZb24', 'PKZg22', 'SAMWe4'],
     'invariants.step_h.gone': [['PEZc4', 2, 'JA-SI', ']JA-SI[']],
     'invariants.step_h.changed': [['PEZc4', 0, 'A-JA', ']A-JA[', 'JA-SI', ']JA-SI[']],
     'invariants.step_h.withheld': [111, 111],
     'invariants.changelog': {'gained': 7,
                              'lost': 2,
                              'gained_by_class': {'G12': 6, 'H': 1},
                              'lost_by_class': {'H': 2},
                              'holds': True},
     'carried_forward': {'r711': {'says_carried_forward': False, 'unborne': False},
                         'r712': {'says_carried_forward': False, 'unborne': False},
                         'r713': {'says_carried_forward': False, 'unborne': False}},
     'kept_from_the_report_on_disk': {'r727': False, 'rescore': False},
     'r711.verdict': ['CURRENT_CORPUS_RUN_FAIL', 'CURRENT_CORPUS_RUN_FAIL'],
     'r711.labels_moved': [],
     'r711.r703_diagnostic_moved': ['moved_p_or_power'],
     'r712.verdict': ['SYNOPSIS_REVISED', 'SYNOPSIS_REVISED'],
     'r712.claims_moved': {'C10': {'status': ['FAILS', 'FAILS'],
                                   'current': [{'types': 1237.0, 'read': 6.8, 'func': 50.5, 'opaque': 19.6},
                                               {'types': 1237.0, 'read': 6.9, 'func': 50.6, 'opaque': 19.6}]}},
     'r712.diagnostics_moved': ['D1_coverage_actual_denominators', 'D2_ceiling', 'D5_lexical_universe',
                                'D6_residue_own_core', 'D8_c12_computed'],
     'r712.other_diagnostics_equal_the_snapshots': {'D3_r520': True, 'D4_r564': True},
     'r712.diagnostics.pre_r743.D1_coverage_actual_denominators': {'types': {'read': 84,
                                                                             'function': 625,
                                                                             'opaque': 243,
                                                                             'total': 952,
                                                                             'shares_pct': [8.8, 65.7, 25.5]},
                                                                   'tokens': {'read': 563,
                                                                              'function': 2024,
                                                                              'opaque': 402,
                                                                              'total': 2989,
                                                                              'shares_pct': [18.8, 67.7, 13.4]}},
     'r712.diagnostics.current.D1_coverage_actual_denominators': {'types': {'read': 85,
                                                                            'function': 626,
                                                                            'opaque': 243,
                                                                            'total': 954,
                                                                            'shares_pct': [8.9, 65.6, 25.5]},
                                                                  'tokens': {'read': 564,
                                                                             'function': 2025,
                                                                             'opaque': 402,
                                                                             'total': 2991,
                                                                             'shares_pct': [18.9, 67.7, 13.4]}},
     'r712.diagnostics.pre_r743.D5_lexical_universe': {'lexical_tokens': 2989,
                                                       'types': 952,
                                                       'numerals': 1665,
                                                       'damaged_lexical_dropped': 626},
     'r712.diagnostics.current.D5_lexical_universe': {'lexical_tokens': 2991,
                                                      'types': 954,
                                                      'numerals': 1665,
                                                      'damaged_lexical_dropped': 625},
     'r712.diagnostics.pre_r743.D6_residue_own_core': {'core_tokens': 250,
                                                       'core_types': 222,
                                                       'core_tokens_r559': 250,
                                                       'oo_moved': 8,
                                                       'everything_written': 4654,
                                                       'residue': 242,
                                                       'residue_pct': 5.2,
                                                       'criterion_met': False,
                                                       'printed_residue': 220,
                                                       'printed_pct': 4.73},
     'r712.diagnostics.current.D6_residue_own_core': {'core_tokens': 250,
                                                      'core_types': 222,
                                                      'core_tokens_r559': 250,
                                                      'oo_moved': 8,
                                                      'everything_written': 4656,
                                                      'residue': 242,
                                                      'residue_pct': 5.2,
                                                      'criterion_met': False,
                                                      'printed_residue': 220,
                                                      'printed_pct': 4.73},
     'r712.diagnostics.pre_r743.D8_c12_computed': {'literal_share': 85.8,
                                                   'literal_read_signs_pct': 41.2,
                                                   'share': 82.7,
                                                   'signs': 306,
                                                   'read_signs': 126,
                                                   'read_signs_pct': 41.2,
                                                   'criterion_met': True,
                                                   'final_line_signs': 291,
                                                   'final_line_read_signs_pct': 43.3},
     'r712.diagnostics.current.D8_c12_computed': {'literal_share': 85.8,
                                                  'literal_read_signs_pct': 41.2,
                                                  'share': 82.7,
                                                  'signs': 307,
                                                  'read_signs': 127,
                                                  'read_signs_pct': 41.4,
                                                  'criterion_met': True,
                                                  'final_line_signs': 291,
                                                  'final_line_read_signs_pct': 43.6},
     'r712.diagnostics.current.D2_ceiling': {'ceiling_types_claimed': 1016,
                                             'current_type_universe': 954,
                                             'valid': False},
     'r713.moved': {'X2_current': [{'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                              'SEAL_TAG=2, SEAL_OTHER=1',
                                    'libation_total': 187.0,
                                    'ledger_total': 200.0},
                                   {'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                              'SEAL_TAG=2, SEAL_OTHER=1',
                                    'libation_total': 186.0,
                                    'ledger_total': 200.0}]},
     'r714.column.moved': ['R476', 'R572'],
     'r714.column.by_marks_alone': [],
     'r714.column.with_values': ['R476', 'R572'],
     'kuro_identical_pre_vs_current': {'r397': True, 'r459': True, 'r533': True, 'r558': True},
     'r525_moves': False,
     'r525_parser_l.c22_under_L': {'pre_r743': 'HOLDS', 'current': 'HOLDS'},
     'r525_parser_l.mark_premise_holds': True,
     'r717_ty2': {'pre_r743': {'84_read': True, '82_gone': True, 'holds': True},
                  'current': {'84_read': True, '82_gone': True, 'holds': True}},
     'r727.vs_r742_rerun.verdict_A': ['UNRELIABLE', 'UNRELIABLE'],
     'r727.vs_r742_rerun.verdict_B': ['DEGREE_NULL_UNPOWERED', 'DEGREE_NULL_UNPOWERED'],
     'r727.vs_r742_rerun.qualifiers': [['CH_LA_INTERMEDIATE'], ['CH_LA_INTERMEDIATE']],
     'r727.vs_r742_rerun.rates_moved': {'C2_deg_fire': [0.0275, 0.0075]},
     'r727.vs_r742_rerun.repo_LA_pairs': [139, 139],
     'r727.vs_r742_rerun.census_linear_a': [{'words': 1335,
                                             'damaged tokens whose lacunae cannot be aligned (dropped)': 5,
                                             'records': 1721},
                                            {'words': 1335,
                                             'damaged tokens whose lacunae cannot be aligned (dropped)': 5,
                                             'records': 1721}],
     'r727.vs_r742_rerun.stage_c_moved': {'C1_LA_LA': {'before': {'draws': 400,
                                                                  'fire_present': 0.8225,
                                                                  'fire_21': 0.975,
                                                                  'deg_fire': 0.025,
                                                                  'deg_p05': 0.03,
                                                                  'zp': {'min': 0.4781982220650542,
                                                                         'p05': 1.3694639158881603,
                                                                         'p25': 2.1728628554358447,
                                                                         'median': 2.745336259542755,
                                                                         'p75': 3.2260905978039442,
                                                                         'p95': 3.8453157725225533,
                                                                         'max': 5.2088820046375774,
                                                                         'mean': 2.695957335531715},
                                                                  'z21': {'min': 1.0348414017081138,
                                                                          'p05': 2.3458132003547614,
                                                                          'p25': 3.042989380504174,
                                                                          'median': 3.4570548910041445,
                                                                          'p75': 3.954843538781391,
                                                                          'p95': 4.491737835880388,
                                                                          'max': 5.2088820046375774,
                                                                          'mean': 3.466182582057109},
                                                                  'z_deg': {'min': -2.919889768550838,
                                                                            'p05': -1.5104598403194431,
                                                                            'p25': -0.5599249858822596,
                                                                            'median': 0.12896814132416476,
                                                                            'p75': 0.7709295361355987,
                                                                            'p95': 1.7006776882012389,
                                                                            'max': 3.3214825239684225,
                                                                            'mean': 0.10232222017982064},
                                                                  'obs': {'min': 24,
                                                                          'p05': 29,
                                                                          'p25': 33,
                                                                          'median': 35,
                                                                          'p75': 38,
                                                                          'p95': 41,
                                                                          'max': 43,
                                                                          'mean': 35.2575},
                                                                  'n_present': {'min': 16,
                                                                                'p05': 17,
                                                                                'p25': 18,
                                                                                'median': 19,
                                                                                'p75': 19,
                                                                                'p95': 20,
                                                                                'max': 21,
                                                                                'mean': 18.5875}},
                                                       'after': {'draws': 400,
                                                                 'fire_present': 0.82,
                                                                 'fire_21': 0.9875,
                                                                 'deg_fire': 0.025,
                                                                 'deg_p05': 0.0425,
                                                                 'zp': {'min': 0.20537785879902629,
                                                                        'p05': 1.282548251147461,
                                                                        'p25': 2.1920438440553776,
                                                                        'median': 2.7027855604881585,
                                                                        'p75': 3.2423012861361213,
                                                                        'p95': 3.8794901875756618,
                                                                        'max': 4.765437515374446,
                                                                        'mean': 2.699435173161385},
                                                                 'z21': {'min': 1.4263687707390926,
                                                                         'p05': 2.3005154249078337,
                                                                         'p25': 3.079081381906937,
                                                                         'median': 3.4752837997679205,
                                                                         'p75': 3.9249439659995757,
                                                                         'p95': 4.533968706668098,
                                                                         'max': 5.331820905138953,
                                                                         'mean': 3.4741012869587307},
                                                                 'z_deg': {'min': -2.634336832046792,
                                                                           'p05': -1.4668003151611886,
                                                                           'p25': -0.5519127304450119,
                                                                           'median': 0.029276358561037847,
                                                                           'p75': 0.7938277933988206,
                                                                           'p95': 1.6975198280817043,
                                                                           'max': 2.4734344319907344,
                                                                           'mean': 0.1096108653193658},
                                                                 'obs': {'min': 25,
                                                                         'p05': 30,
                                                                         'p25': 33,
                                                                         'median': 35,
                                                                         'p75': 38,
                                                                         'p95': 41,
                                                                         'max': 45,
                                                                         'mean': 35.28},
                                                                 'n_present': {'min': 16,
                                                                               'p05': 17,
                                                                               'p25': 18,
                                                                               'median': 19,
                                                                               'p75': 19,
                                                                               'p95': 20,
                                                                               'max': 21,
                                                                               'mean': 18.5475}}},
                                          'C2_LB_LA': {'before': {'draws': 400,
                                                                  'fire_present': 0.0425,
                                                                  'fire_21': 0.375,
                                                                  'deg_fire': 0.0275,
                                                                  'deg_p05': 0.0425,
                                                                  'zp': {'min': -2.421823596223639,
                                                                         'p05': -1.1228637592476083,
                                                                         'p25': -0.11542156756501738,
                                                                         'median': 0.47678496679390764,
                                                                         'p75': 1.0530150276010066,
                                                                         'p95': 1.9474882293139024,
                                                                         'max': 3.141550167526861,
                                                                         'mean': 0.45808901676162056},
                                                                  'z21': {'min': -0.03871758332267546,
                                                                          'p05': 0.6118903809381585,
                                                                          'p25': 1.3660767917554095,
                                                                          'median': 1.791278735557932,
                                                                          'p75': 2.3265993210772575,
                                                                          'p95': 2.9702842344592693,
                                                                          'max': 3.71356021020423,
                                                                          'mean': 1.8243316426462117},
                                                                  'z_deg': {'min': -2.8515475804895054,
                                                                            'p05': -1.641814011914548,
                                                                            'p25': -0.6801375873665798,
                                                                            'median': 0.0,
                                                                            'p75': 0.7219147139697523,
                                                                            'p95': 1.7378260541659543,
                                                                            'max': 2.923363273581407,
                                                                            'mean': 0.010623135092138143},
                                                                  'obs': {'min': 19,
                                                                          'p05': 22,
                                                                          'p25': 26,
                                                                          'median': 28,
                                                                          'p75': 31,
                                                                          'p95': 34,
                                                                          'max': 39,
                                                                          'mean': 28.1875},
                                                                  'n_present': {'min': 13,
                                                                                'p05': 15,
                                                                                'p25': 16,
                                                                                'median': 16,
                                                                                'p75': 17,
                                                                                'p95': 18,
                                                                                'max': 19,
                                                                                'mean': 16.315}},
                                                       'after': {'draws': 400,
                                                                 'fire_present': 0.0425,
                                                                 'fire_21': 0.4075,
                                                                 'deg_fire': 0.0075,
                                                                 'deg_p05': 0.0225,
                                                                 'zp': {'min': -2.19403664612331,
                                                                        'p05': -1.1639344869142092,
                                                                        'p25': -0.20137408300710347,
                                                                        'median': 0.4096445443985625,
                                                                        'p75': 1.0468433664745174,
                                                                        'p95': 1.8625697587618582,
                                                                        'max': 3.197839072200746,
                                                                        'mean': 0.428886576338633},
                                                                 'z21': {'min': -0.20337228064494417,
                                                                         'p05': 0.5872239558359529,
                                                                         'p25': 1.355550792093188,
                                                                         'median': 1.8036993377241743,
                                                                         'p75': 2.2937830775303376,
                                                                         'p95': 2.9477822335724526,
                                                                         'max': 3.8732834268548877,
                                                                         'mean': 1.8130938883588619},
                                                                 'z_deg': {'min': -3.0166217850801753,
                                                                           'p05': -1.7153901120097779,
                                                                           'p25': -0.6268875794632606,
                                                                           'median': 0.06226033368197158,
                                                                           'p75': 0.7409207853793411,
                                                                           'p95': 1.422256437450147,
                                                                           'max': 2.8976856748874864,
                                                                           'mean': -0.015953860301178947},
                                                                 'obs': {'min': 18,
                                                                         'p05': 22,
                                                                         'p25': 26,
                                                                         'median': 28,
                                                                         'p75': 31,
                                                                         'p95': 34,
                                                                         'max': 40,
                                                                         'mean': 28.155},
                                                                 'n_present': {'min': 13,
                                                                               'p05': 15,
                                                                               'p25': 16,
                                                                               'median': 16,
                                                                               'p75': 17,
                                                                               'p95': 18,
                                                                               'max': 19,
                                                                               'mean': 16.315}}}},
     'r727.path': {'summary': "PE Zc 4's one reading",
                   'rates': "PE Zc 4's one reading",
                   'stage_c': "PE Zc 4's one reading"},
     'r727.pairs': {},
     'r727.census_words_along_the_path': {'values': [1335, 1336, 1335, 1335, 1335, 1335],
                                          'steps': "PE Zb 3's sign groups + PE Zc 4's one reading (moves back)"},
     'rescore.gold_changed': {},
     'rescore.steps': {'v1+v3': 'unchanged', 'v1+v2': 'unchanged', 'default': 'unchanged'},
     'word_census.standard.types': [591, 593],
     'word_census.standard.tokens': [848, 850],
     'word_census.standard.types_gained': ['A-KA-RA', 'KI-TA-NA-SI-JA-SE'],
     'word_census.r705.types': [591, 593],
     'word_census.r705.tokens': [848, 850],
     'changed_words.files': 38,
     'changed_words.files_that_differ': ['r711 r687', 'r711 r689', 'r711 r690', 'r711 r692', 'r711 r693',
                                         'r711 r694', 'r711 r695', 'r711 r696', 'r711 r697', 'r711 r698',
                                         'r711 r699', 'r711 r701', 'r711 r704', 'r711 r705', 'r711 r706',
                                         'r711 r707', 'r712 r458_diachronic_axis', 'r712 r489_robustness_audit',
                                         'r712 r522_calendar_temporal_test', 'r712 r528_vowel_harmony_ocp',
                                         'r712 r532_number_agreement_test',
                                         'r712 r538_orthographic_standardization',
                                         'r712 r547_damage_survivorship_audit',
                                         'r712 r552_survivorship_corrected_economy',
                                         'r712 r555_khania_tablet_archive', 'r712 r559_formulaicity_index',
                                         'r712 r572_coverage_v3', 'r713 r476_document_genre_typology'],
     'changed_words.files_that_differ_in_hashes_alone': ['r711 r693', 'r711 r695', 'r711 r697'],
     'changed_words.files_with_changed_words': ['r711 r687', 'r712 r572_coverage_v3',
                                                'r713 r476_document_genre_typology'],
     'changed_words.not_compared': {'r711 r703': "R703 does not run on the current corpus (R711's verdict "
                                                 'CURRENT_CORPUS_RUN_FAIL is its)',
                                    'r712 r564_target_309family': "R564's run on the current corpus ends in an "
                                                                  "error (R712's C28 stands unverified)"},
     'p_values_across.compared': {'r711 r687': 12,
                                  'r711 r689': 9,
                                  'r711 r690': 2,
                                  'r711 r692': 10,
                                  'r711 r694': 3,
                                  'r711 r696': 1,
                                  'r711 r698': 5,
                                  'r711 r701': 1,
                                  'r711 r705': 4,
                                  'r711 r706': 2,
                                  'r711 r707': 2,
                                  'r712 r458_diachronic_axis': 1,
                                  'r712 r528_vowel_harmony_ocp': 430,
                                  'r712 r547_damage_survivorship_audit': 1,
                                  'r712 r559_formulaicity_index': 1},
     'p_values_across.pairs_skipped': 0,
     'p_values_across.lines': [0.05, 0.01],
     'p_values_across.grids': {'r712 r528_vowel_harmony_ocp': 2001},
     'translated_words_readers.n_scripts': 46,
     'translated_words_readers.read_translatedWords': {},
     'annotation_readers': {},
     'sources_of_moves.moves_at_the_rest': [],
     'r711.numbers_moved.r687.n_moved': [18, 18],
     'r711.numbers_moved.r689.n_moved': [13, 13],
     'r711.numbers_moved.r690.n_moved': [7, 7],
     'r711.numbers_moved.r692.n_moved': [20, 20],
     'r711.numbers_moved.r694.n_moved': [4, 4],
     'r711.numbers_moved.r696.n_moved': [1, 2],
     'r711.numbers_moved.r698.n_moved': [5, 5],
     'r711.numbers_moved.r701.n_moved': [5, 5],
     'r711.numbers_moved.r704.n_moved': [4, 4],
     'r711.numbers_moved.r705.n_moved': [7, 7],
     'r711.numbers_moved.r706.n_moved': [5, 5],
     'r711.numbers_moved.r707.n_moved': [6, 6]}
)
# The p-values across a line that the chain's report holds: {file: [[before, after, the steps of the path or None]]}
PINS_P_ACROSS: dict = (
    {'r712 r528_vowel_harmony_ocp': [[0.0535, 0.046, "PE Zb 3's sign groups"],
                                     [0.011, 0.006, "PE Zb 3's sign groups"],
                                     [0.01, 0.006, "PE Zb 3's sign groups"],
                                     [0.0105, 0.009, "PE Zb 3's sign groups"]]}
)
# What the documents state of the moves and no other test computes, each read from the report by derived() below:
# the steps at which every followed value moves, the lines of the changed words, the lines at another place, the
# p-values printed on a line and those across a line by the source's fractions, and the numbers that the pattern
# does not read (those across a line, how many were compared, those printed on a line). Copies of the report, like
# the rest.
PINS_DERIVED: dict = (
    {"steps of R711's rounds": {'r687': ["PE Zb 3's sign groups"],
                                'r689': ["PE Zb 3's sign groups"],
                                'r690': ["PE Zb 3's sign groups"],
                                'r692': ["PE Zb 3's sign groups"],
                                'r694': ["PE Zb 3's sign groups"],
                                'r696': ["PE Zb 3's sign groups"],
                                'r698': ["PE Zb 3's sign groups"],
                                'r701': ["PE Zb 3's sign groups"],
                                'r704': ["PE Zb 3's sign groups"],
                                'r705': ["PE Zb 3's sign groups"],
                                'r706': ["PE Zb 3's sign groups"],
                                'r707': ["PE Zb 3's sign groups"]},
     "steps of R711's diagnostic on R703": ["PE Zb 3's sign groups"],
     'steps of R712': {'claims': {'C10': ["PE Zb 3's sign groups"]},
                       'diagnostics': {'D1_coverage_actual_denominators': ["PE Zb 3's sign groups"],
                                       'D2_ceiling': ["PE Zb 3's sign groups"],
                                       'D5_lexical_universe': ["PE Zb 3's sign groups + PE Zc 4's one reading"],
                                       'D6_residue_own_core': ["PE Zb 3's sign groups"],
                                       'D8_c12_computed': ["PE Zb 3's sign groups"]},
                       'last_layer_failed': ['r564_target_309family'],
                       'sources_on_earlier_layers': ['r559_formulaicity_index', 'r572_coverage_v3']},
     'steps of R713': ["PK Zg 22's support"],
     'changed words, by file': {'r711 r687': [['.contributions.top_sign_pairs[7][1] = I',
                                               '.contributions.top_sign_pairs[8][1] = I'],
                                              ['.contributions.top_sign_pairs[1][0] = RA',
                                               '.contributions.top_sign_pairs[1][0] = RA'],
                                              ['.contributions.top_sign_pairs[9][1] = RU',
                                               '.contributions.top_sign_pairs[3][1] = RU'],
                                              ['.contributions.top_sign_pairs[2][1] = U',
                                               '.contributions.top_sign_pairs[2][1] = U']],
                                'r712 r572_coverage_v3': [['off-bench row: ANZb1          Zb  (none)', None],
                                                          [None, 'off-bench row: ANZb1          Zb  Anemospilia']],
                                'r713 r476_document_genre_typology': [[None,
                                                                       'LABEL_TAG       (N=8): DRAZg1, KYZg1, '
                                                                       'PEZg6, PKZg22, TROZg1, TROZg2, TYZg1, '
                                                                       'ZAZg35'],
                                                                      ['LABEL_TAG       (N=7): DRAZg1, KYZg1, '
                                                                       'PEZg6, TROZg1, TROZg2, TYZg1, ZAZg35',
                                                                       None],
                                                                      ['Palaikastro          N=25    LIBATION=23, '
                                                                       'LEDGER=2',
                                                                       None],
                                                                      [None,
                                                                       'Palaikastro          N=25    LIBATION=22, '
                                                                       'LEDGER=2, LABEL_TAG=1']]},
     'lines at another place, by file': {'r711 r687': ['.contributions.top_sign_pairs[#][#] = #'],
                                         'r712 r528_vowel_harmony_ocp': ['TA-NA #', 'd # # # #']},
     'p printed on a line': {'r712 r528_vowel_harmony_ocp': [[0.0145, 0.01, [0.01], []],
                                                             [0.01, 0.006, [0.01], [0.01]]]},
     'p across by the fractions': {'r712 r528_vowel_harmony_ocp': {'off_grid': 0,
                                                                   'found': [[['29/2001', '20/2001'], [0.01],
                                                                              "PE Zb 3's sign groups"],
                                                                             [['107/2001', '92/2001'], [0.05],
                                                                              "PE Zb 3's sign groups"],
                                                                             [['22/2001', '12/2001'], [0.01],
                                                                              "PE Zb 3's sign groups"],
                                                                             [['21/2001', '18/2001'], [0.01],
                                                                              "PE Zb 3's sign groups"]],
                                                                   'printed_and_not_exact': [['20/2001',
                                                                                              '12/2001']]}},
     'unread numbers across': {'r711 r704': [[0.02, 0.056666666666666664, [0.05], 'another name', 'power', False,
                                              None, None, None],
                                             [0.009, 0.014, [0.01], 'another name', 'fpr', False, None, None,
                                              None]],
                               'r712 r528_vowel_harmony_ocp': [[0.08, 0.01, [0.05], 'another name', 'z', False,
                                                                None, None, None],
                                                               [0.01, 0.0, [0.01], 'another name', 'z', False, None,
                                                                None, None],
                                                               [0.064, 0.041, [0.05], 'no name', None, True,
                                                                ['128/2001', '82/2001'], [0.05],
                                                                "PE Zb 3's sign groups"]],
                               'r712 r559_formulaicity_index': [[0.0505, 0.0485, [0.05], 'no name', None, True,
                                                                 ['101/2001', '97/2001'], [0.05],
                                                                 "PE Zb 3's sign groups"]]},
     'unread numbers compared': [760, 19],
     'unread numbers printed on a line': {'r712 r489_robustness_audit': [[0.06, 0.05, [0.05], [], 'no name', None,
                                                                          False, None, None]],
                                          'r712 r528_vowel_harmony_ocp': [[0.08, 0.01, [0.01], [0.05],
                                                                           'another name', 'z', False, None, None],
                                                                          [0.01, 0.0, [0.01], [0.01],
                                                                           'another name', 'z', False, None,
                                                                           None]]}}
)
PINS_FILLED = True                     # filled by the lead from the report of the adoption's last run, of 2026-12-13


def steps_in(node) -> list:
    """Every 'steps' string under a node of the report, sorted and once each."""
    out = set()
    if isinstance(node, dict):
        if isinstance(node.get("steps"), str):
            out.add(node["steps"])
        for v in node.values():
            out |= set(steps_in(v))
    elif isinstance(node, list):
        for v in node:
            out |= set(steps_in(v))
    return sorted(out)


def derived(d: dict) -> dict:
    """The digest of the report that PINS_DERIVED holds (the lead's script that fills the pins builds the same)."""
    src, cw, pa = d["sources_of_moves"], d["changed_words"], d["p_values_across"]
    return {
        "steps of R711's rounds": {rnd: [s for s in steps_in(v) if s != "unchanged"]
                                   for rnd, v in sorted(src.get("r711", {}).items())},
        "steps of R711's diagnostic on R703": steps_in(src.get("r711_r703_diagnostic", {})),
        "steps of R712": {part: ({k: steps_in(v) for k, v in sorted(sub.items())} if isinstance(sub, dict) else sub)
                          for part, sub in sorted(src.get("r712", {}).items())},
        "steps of R713": steps_in(src.get("r713", {})),
        "changed words, by file": {f: [[x["before"], x["after"]] for x in v] for f, v in sorted(cw["lines"].items())},
        "lines at another place, by file": {f: [x["masked"] for x in v]
                                            for f, v in sorted(cw["lines_in_another_order"].items())},
        "p printed on a line": {f: [[x["before"], x["after"], x["on"], x["across_as_printed"]] for x in v]
                                for f, v in sorted(pa["printed_on_a_line"].items())},
        "p across by the fractions": {f: {"off_grid": ex["off_grid"],
                                          "found": [[x["exact"], x["across"], x.get("path", {}).get("steps")]
                                                    for x in ex["found"]],
                                          "printed_and_not_exact": [x["exact"] for x in ex["printed_and_not_exact"]]}
                                      for f, ex in sorted(pa["exact"].items())},
        # the numbers from 0 to 1 that the pattern does not read: those across a line, and [compared, in files]
        "unread numbers across": {
            f: [[x["before"], x["after"], x["across"], x["kind"], x["name"], x["p"], x.get("exact"),
                 x.get("across_by_the_fractions"), x.get("path", {}).get("steps")] for x in v]
            for f, v in sorted(pa["unread"]["found"].items())},
        "unread numbers compared": [sum(pa["unread"]["compared"].values()), len(pa["unread"]["compared"])],
        "unread numbers printed on a line": {
            f: [[x["before"], x["after"], x["on"], x["across"], x["kind"], x["name"], x["p"], x.get("exact"),
                 x.get("across_by_the_fractions")] for x in v]
            for f, v in sorted(pa["unread"]["printed_on_a_line"].items())},
    }


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R743CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r743_adoption_test", "analysis/r743_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r743_adoption_test", "analysis/r710_current_corpus.py")
        cls.r743, cls.r742 = cls.r710.r743, cls.r710.r742
        cls.prev = json.loads((REPORT / "before_r743.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8")) if ADOPTION.exists() else None
        cls.errata = json.loads((REPORT / "petras_first_edition_errata.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r743=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r746=False)          # R743's layer (R746 came later)
        cls.prev746 = json.loads((ROOT / "reports" / "r746" / "before_r746.json").read_text(encoding="utf-8"))
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r743,
                                     cls.r710.r732.EDGE_REF, cls.r710.r735)
        cls.texts = cls.mod.path_layers(cls.before, cls.after, cls.r743)

    def need_report(self):
        if self.data is None:
            self.skipTest("the adoption has not run yet (reports/r743/current_corpus_adoption.json is absent)")

    def test_pre_r743_layer_and_change_log_rebuild_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R743_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R743_LOG_SHA)
        self.assertEqual((self.mod.PRE_R743_SHA, self.mod.PRE_R743_LOG_SHA), (R742_LAYER, R742_LOG))
        self.assertEqual((self.r743.PRE_R743_SHA256, self.r743.PRE_R743_LOG_SHA256), (R742_LAYER, R742_LOG))
        self.assertEqual((self.errata["layer"]["r742_sha256"], self.errata["layer"]["r742_changelog_sha256"]),
                         (R742_LAYER, R742_LOG))
        self.assertEqual((self.prev["layer"]["sha256"], self.prev["layer"]["changelog_sha256"]), (R742_LAYER, R742_LOG))
        new = hashlib.sha256(self.mod.layer_text(self.after).encode("utf-8")).hexdigest()
        self.assertEqual(self.mod.POST_R743_SHA, new)                               # R743's layer, rebuilt
        self.assertEqual(self.prev746["layer"]["sha256"], new)                      # ... as committed at 90fa2d2
        self.assertEqual(self.errata["layer"]["sha256"], new)
        self.assertNotEqual(new, R742_LAYER)

    def test_text_fields_annotations_and_change_log_move_as_expected(self):
        inv, m = self.inv, self.r743
        self.assertTrue(inv["fields_move_as_declared"])
        self.assertEqual(inv["changed_records"], sorted(m.TEXT))
        self.assertEqual(inv["records_whose_text_moves"], sorted(r for r, s in m.TEXT.items() if s.get("edits")))
        self.assertEqual(inv["other_fields"], {r: {x[1]: [x[2], x[3]] for x in s["metadata"]}
                                               for r, s in m.TEXT.items() if s.get("metadata")})
        self.assertTrue(inv["annotations_move_as_named"])
        self.assertEqual(inv["annotated_records"], sorted(m._named()))
        h = inv["step_h"]
        # written out: six rows of G12 and PE Zc 4's one changed row of H come, PE Zc 4's two rows of H go
        self.assertEqual(inv["changelog"], {"gained": 7, "lost": 2, "gained_by_class": {"G12": 6, "H": 1},
                                            "lost_by_class": {"H": 2}, "holds": True})
        self.assertEqual(sum(1 for r in self.after_log.rows if r[1] == "G12"), 6)
        self.assertEqual((h["gone"], h["added"], h["changed"]), ([list(x) for x in m.H_GONE],
                                                                  [list(x) for x in m.H_ADDED],
                                                                  [list(x) for x in m.H_CHANGED]))
        self.assertTrue(h["as_recorded"] and h["withheld_equal"])
        self.assertEqual(h["r743_rows"], h["r742_rows"] - len(h["gone"]) + len(h["added"]))
        self.assertEqual(inv["r710_key_dropped"], [])
        # the rows of every step before G12 are R742's, in their order
        early = [r for r in self.after_log.rows if r[1] not in ("G12", "H")]
        self.assertEqual(early, [r for r in self.before_log.rows if r[1] != "H"])
        # controls of the change log's check: a gained row of another class fails it, and so does a lost one
        row = ("HT1", "G11", "support_metadata", "support", "a", "b", "planted")

        def log(src, extra):
            return types.SimpleNamespace(rows=list(src.rows) + extra, held=src.held, by_rec=src.by_rec)
        args = (self.r743, self.r710.r732.EDGE_REF, self.r710.r735)
        gained = self.mod.invariants(self.before, self.after, self.before_log, log(self.after_log, [row]), *args)
        self.assertEqual((gained["changelog"]["holds"], gained["changelog"]["gained_by_class"].get("G11")), (False, 1))
        lost = self.mod.invariants(self.before, self.after, log(self.before_log, [row]), self.after_log, *args)
        self.assertEqual((lost["changelog"]["holds"], lost["changelog"]["lost_by_class"]),
                         (False, {"G11": 1, "H": len(h["gone"]) + len(h["changed"])}))

    def test_kinds_and_the_path(self):
        m = self.mod
        k = m.kinds(self.r743)
        self.assertEqual({t: sorted({r for r, _ in v}) for t, v in k.items()},
                         {t: sorted(recs) for t, _, recs in m.KIND_ORDER})
        self.assertEqual(sorted({r for v in k.values() for r, _ in v}), sorted(self.r743.TEXT))   # every record, once
        self.assertEqual(sum(len({r for r, _ in v}) for v in k.values()), len(self.r743.TEXT))
        self.assertEqual(list(m.PATH), ["pre_r743"] + [t for t, _, _ in m.KIND_ORDER] + ["current"])
        self.assertEqual(len(m.STEPS), len(m.PATH) - 1)
        self.assertEqual(m.STEPS[-1], "the rest")
        self.assertEqual(sorted(m.KIND_SELECTIONS), sorted(m.STEPS[:-1]))
        lays = [self.before] + [json.loads(self.texts[t]) for t, _, _ in m.KIND_ORDER]
        for (tag, _, _), a, b in zip(m.KIND_ORDER, lays, lays[1:]):
            moved = sorted((r, f) for r in b for f in b[r] if a[r].get(f) != b[r].get(f))
            self.assertLessEqual(set(moved), set(k[tag]), tag)                      # its kind's fields alone
            self.assertEqual(sorted({r for r, _ in moved}), sorted({r for r, _ in k[tag]}), tag)
            for r, f in k[tag]:
                self.assertEqual(b[r][f], self.after[r][f], (tag, r, f))
            self.assertEqual([list(b[r]) for r in b], [list(self.before[r]) for r in self.before], tag)   # key order
        last = lays[-1]
        self.assertEqual({r: m.content(last[r]) for r in last}, {r: m.content(self.after[r]) for r in self.after})
        self.assertEqual({r: last[r].get("r710") for r in last}, {r: self.before[r].get("r710") for r in self.before})
        fake = type("T", (), {"TEXT": {**self.r743.TEXT, "HT1": {"metadata": [("support_metadata", "support", "a",
                                                                                 "b", "x")]}},
                              "TEXT_FIELDS": self.r743.TEXT_FIELDS})
        with self.assertRaises(AssertionError):                                     # a support row of no kind
            m.kinds(fake)
        fake.TEXT = {r: s for r, s in self.r743.TEXT.items() if r != "INZb1"}
        with self.assertRaises(AssertionError):                                     # a kind without its records
            m.kinds(fake)
        if self.data is not None:
            self.assertEqual(self.data["path"]["layers_sha256"], {
                **{"pre_r743": R742_LAYER, "current": m.POST_R743_SHA},     # R743's layer (R746 came later)
                **{t: hashlib.sha256(x.encode("utf-8")).hexdigest() for t, x in self.texts.items()}})
            self.assertEqual((self.data["path"]["layers"], self.data["path"]["steps"]), (list(m.PATH), list(m.STEPS)))

    def test_steps_of_move_names_the_kinds_and_the_rest(self):
        m = self.mod
        s, n = m.steps_of_move, len(m.PATH)
        self.assertEqual(s(*[1] + [2] * (n - 1)), m.STEPS[0])
        self.assertEqual(s(*[1] * (n - 1) + [2]), "the rest")
        self.assertEqual(s(*[1] * (n - 2) + [2, 2]), m.STEPS[-2])
        self.assertEqual(s(*[1, 2, 2] + [1] * (n - 3)), f"{m.STEPS[0]} + {m.STEPS[2]} (moves back)")
        self.assertEqual(s(*[1, 2] + [3] * (n - 2)), f"{m.STEPS[0]} + {m.STEPS[1]}")
        self.assertEqual(s(*[0] * n), "unchanged")
        with self.assertRaises(TypeError):
            m.follow()
        self.assertEqual(m.follow([1] * (n - 1) + [2]), {"values": [1] * (n - 1) + [2], "steps": "the rest"})
        src = inspect.getsource(m.main)
        self.assertIn("raise SystemExit(\"R743's adoption stops: a value moves at 'the rest'", src)
        self.assertLess(src.index("if rest_moves:"), src.index("OUT_JSON.write_text("))     # it stops before writing
        self.assertLess(src.index("note(f\"the p of {f} at"), src.index("if rest_moves:"))  # the p's steps reach it

    def test_the_comparisons_are_r742s_functions(self):
        """The functions that compare results files once the numbers are masked, read the p-values that a line prints,
        hold 'carried forward' against a commit and keep a value from the report on disk are R742's adoption's own
        objects (their positive and negative controls are R742's test's), and R741's library is the same instance in
        both, with its run cache and test-layer folder pointed at this round's."""
        m = self.mod
        self.assertEqual(m._B.__file__, str(ROOT / "analysis" / "r742_current_corpus_adoption.py"))
        self.assertIs(m._A, m._B._A)
        self.assertEqual((m._A.RUNS, m._B.RUNS, m._A.TEST_LAYERS), (m.RUNS, m.RUNS, m.TEST_LAYERS))
        self.assertEqual(m._A.R525_LAYERS, ("pre_r743", "current"))
        self.assertEqual(m.TEST_LAYERS, ROOT / "data" / "intake" / "local" / "r743_layers")
        src = inspect.getsource(m.main)
        for name in ("_B.changed_words(", "_B.p_across(", "_B.p_at(", "_B.carried_forward(", "_B.kept_from_disk(",
                     "_B.r712_sources_run(", "_B.r727_rerun(", "_B.r703_diagnostic_on(", "_B.r711_seed0("):
            self.assertIn(name, src, name)
        self.assertEqual(src.count('_B.kept_from_disk(prev_out, "r727", sha(CURRENT))'), 1)
        self.assertEqual(src.count('_B.kept_from_disk(prev_out, "rescore", sha(CURRENT))'), 1)
        self.assertEqual((m.D_SOURCES, m.P_LINES), (m._B.D_SOURCES, m._B.P_LINES))
        # neither library's main() is called: both stop with a message since the layer moved on
        self.assertNotIn("_B.main(", inspect.getsource(m))
        self.assertNotIn("_A.main(", inspect.getsource(m))

    def test_what_r742s_two_tables_do_not_see(self):
        """Controls of the additions that the round's second review led to. (1) lines_in_another_order(): two lines
        that change places are found, where R742's changed_lines() finds nothing (it counts lines); numbers alone and
        a changed word are not an order. (2) p_on_a_line() and p_across_exact(): R742's p_across() takes a p printed
        on a line as not below it; on R528's grid, (1 + k) / 2001, a printed 0.0100 is 20/2001, below 0.01, so that
        0.0100 -> 0.0060 is across as printed and not by the fractions, and 0.0145 -> 0.0100 the other way round. The
        grid is R528's own code. (3) not_compared_of(): a result that neither layer has is named with its reason; one
        that a single layer lacks, or that the table does not name, raises. And the copy of R742's layer is written
        inside the repository, where R689 runs. (4) numbers_unread_across(): R742's p_across() reads a p where its
        name stands beside it; a p in a column of a table, a number under another name and a number with no name are
        found here where they stand on opposite sides of a line, a p that the pattern reads is not found a second
        time, a bare 0 or 1 is no such number; classify_unread() takes no such number on trust: one under a name
        must be in NAMED_NUMBERS by its file and name, one without a name in UNNAMED_NUMBERS by its file, line and
        place, and a number that its table lacks raises; a p of either table gets its fractions of the grid, which
        for R559 is its own code's as for R528. numbers_unread_on_a_line(): that list too takes a value printed on a
        line as not below it, so a p in a column printed 0.0500 -> 0.0510 (100/2001 -> 102/2001) is across by the
        fractions and not as printed; such a number is listed apart, with its fractions, and a number under a name
        printed on a line likewise. A number with a minus sign directly before it is not seen; one with a plus
        sign is."""
        m, b = self.mod, self.mod._B
        # (1)
        a_text = "head\nrow d  1.0\nrow n  2.0\ntail 3\n"
        swapped = "head\nrow n  2.5\nrow d  1.5\ntail 3\n"
        self.assertEqual(b.changed_lines(a_text, swapped), [])                 # the table of changed words: nothing
        moved = m.lines_in_another_order(a_text, swapped)
        self.assertEqual(len(moved), 1)
        self.assertIn(moved[0]["masked"], ("row d #", "row n #"))
        self.assertTrue(moved[0]["before"] and moved[0]["after"])
        self.assertEqual(m.lines_in_another_order(a_text, a_text.replace("1.0", "9.9")), [])     # numbers alone
        changed = a_text.replace("row n", "row x")                             # a changed word is no order
        self.assertEqual(m.lines_in_another_order(a_text, changed), [])
        self.assertEqual(len(b.changed_lines(a_text, changed)), 2)
        saved, m.ORDER_LIMIT = m.ORDER_LIMIT, 2                                # above the limit: the places that differ
        try:
            self.assertEqual([x["masked"] for x in m.lines_in_another_order(a_text, swapped)], ["row d #", "row n #"])
        finally:
            m.ORDER_LIMIT = saved
        # (2)
        before = ("NULL-3  V height match   obs=0.3333  p_hi=0.9905  p_lo=0.0100  (n=1080)\n"
                  "NULL-2  C same place     obs=0.4120  p_hi=0.9860  p_lo=0.0145  (n=1034)\n")
        after = ("NULL-3  V height match   obs=0.3333  p_hi=0.9945  p_lo=0.0060  (n=1080)\n"
                 "NULL-2  C same place     obs=0.4115  p_hi=0.9905  p_lo=0.0100  (n=1040)\n")
        found, compared, skipped = b.p_across(before, after)
        self.assertEqual(([(x["before"], x["after"]) for x in found], compared, skipped), ([(0.01, 0.006)], 4, 0))
        self.assertEqual([(x["before"], x["after"], x["on"], x["across_as_printed"])
                          for x in m.p_on_a_line(before, after)],
                         [(0.0145, 0.01, [0.01], []), (0.01, 0.006, [0.01], [0.01])])
        self.assertEqual(m.p_on_a_line(before, before), [])
        self.assertEqual((m.on_grid(0.01, 2001), m.on_grid(0.0145, 2001), m.on_grid(0.006, 2001),
                          m.on_grid(1.0, 2001), m.on_grid(0.05, 2001)),
                         (Fraction(20, 2001), Fraction(29, 2001), Fraction(12, 2001), Fraction(1),
                          Fraction(100, 2001)))
        self.assertIsNone(m.on_grid(0.0102, 2001))                # no whole number of parts of 1/2001 prints so
        ex = m.p_across_exact(before, after, 2001)
        self.assertEqual((ex["grid"], ex["off_grid"]), (2001, 0))
        self.assertEqual([(x["exact"], x["across"]) for x in ex["found"]], [(["29/2001", "20/2001"], [0.01])])
        self.assertEqual([x["exact"] for x in ex["not_in_the_printed_table"]], [["29/2001", "20/2001"]])
        self.assertEqual([x["exact"] for x in ex["printed_and_not_exact"]], [["20/2001", "12/2001"]])
        off = m.p_across_exact(before.replace("p_lo=0.0145", "p_lo=0.0102"), after, 2001)
        self.assertEqual(off["off_grid"], 1)                      # a value off the grid is counted ...
        self.assertEqual([(x["exact"], x["across"], x["across_as_printed"]) for x in off["found"]],
                         [(["0.0102", "20/2001"], [0.01], [])])   # ... and taken as printed, against a fraction
        src = (ROOT / "analysis" / "r528_vowel_harmony_ocp.py").read_text(encoding="utf-8")
        for line in ("R_PERM = 2000 ", "p_hi = (1 + nhi) / (R + 1)", "p_lo = (1 + nlo) / (R + 1)", "if phi < alpha:",
                     "if plo < alpha:"):
            self.assertIn(line, src, line)
        self.assertEqual(m.P_GRIDS, {"r712 r528_vowel_harmony_ocp": 2000 + 1})
        # (3)
        both = ["pre_r743", "current"]
        self.assertEqual(m.not_compared_of({"r711 r703": both, "r712 r564_target_309family": both[::-1]}),
                         m.NOT_COMPARED)
        self.assertEqual(m.not_compared_of({}), {})
        with self.assertRaises(RuntimeError) as cm:               # how R689 fell out of R742's tables without a word
            m.not_compared_of({"r711 r689": ["pre_r743"]})
        self.assertIn("r711 r689 has a result on one layer and none on ['pre_r743']", str(cm.exception))
        with self.assertRaises(RuntimeError) as cm:
            m.not_compared_of({"r711 r689": both})
        self.assertIn("NOT_COMPARED does not say why", str(cm.exception))
        src = inspect.getsource(m.main)
        self.assertIn('pre = _A.write_layer("pre_r743", layer_text(before))', src)
        self.assertNotIn('RUNS / "linear_a_current_pre_r743.json"', src)
        self.assertIn("CORPUS.relative_to(ROOT)", (ROOT / "analysis" / "r689_alternation_series_prediction.py")
                      .read_text(encoding="utf-8"))               # why: R689 prints its corpus's path so
        # (4)
        t_before = ("site  words  vid  N1 p_hi  N2 p_lo\n"
                    "PH  26  0.1852  0.8766  0.0640 (low N)\n"
                    "KN  29  0.3580  0.7636  0.6817 (low N)\n"
                    "C onset  obs=0.0677  z= +0.08  p_lo=0.0510  (n=1034)\n"
                    "share 3.5% | 0.5 +- 0.3 | 0.0505\n")
        t_after = ("site  words  vid  N1 p_hi  N2 p_lo\n"
                   "PH  26  0.1852  0.8721  0.0410 (low N)\n"
                   "KN  29  0.3580  0.7531  0.6902 (low N)\n"
                   "C onset  obs=0.0673  z= +0.01  p_lo=0.0490  (n=1040)\n"
                   "share 3.5% | 0.5 +- 0.3 | 0.0485\n")
        named, _, _ = b.p_across(t_before, t_after)                # R742's table: the one p with a name, no column
        self.assertEqual([(x["before"], x["after"]) for x in named], [(0.051, 0.049)])
        found, compared = m.numbers_unread_across(t_before, t_after)
        self.assertEqual(compared, 11)                             # 3 + 3 in the two rows, obs and z, 3 in the last
        self.assertEqual([(x["masked"], x["number_index"], x["before"], x["after"], x["across"], x["name"])
                          for x in found],
                         [("C onset obs=# z= # p_lo=# (n=#)", 1, 0.08, 0.01, [0.05], "z"),
                          ("PH # # # # (low N)", 3, 0.064, 0.041, [0.05], None),
                          ("share #% | # +- # | #", 3, 0.0505, 0.0485, [0.05], None)])
        self.assertEqual(m.numbers_unread_across(t_before, t_before), ([], 0))
        self.assertEqual(m.unit_numbers("n 1 of 0.5 +-0.2 and 1e-05 at 1,000"),
                         [(1, 0.5, None, False), (3, 1e-05, None, False)])     # no bare 1, no signed -0.2, no 1,000
        self.assertEqual(m.unit_numbers(".c1.curve[0].power = 0.02"), [(2, 0.02, "power", False)])
        self.assertEqual(m.unit_numbers("x  p_lo=0.0510"), [(0, 0.051, "p_lo", True)])
        z, ph, share = found
        self.assertEqual(m.number_at(t_after, ph["masked"], 0, 3), 0.041)
        self.assertIsNone(m.number_at(t_after, ph["masked"], 1, 3))            # no second such line
        self.assertIsNone(m.number_at(t_after, ph["masked"], 0, 0))            # 26 is no number from 0 to 1
        saved, m.UNNAMED_NUMBERS = m.UNNAMED_NUMBERS, {
            ("f", ph["masked"], 0, 3): {"p": True, "grid": 2001, "what": "a planted p in a column"},
            ("f", share["masked"], 0, 3): {"p": False, "what": "a planted share"}}
        saved_named, m.NAMED_NUMBERS = m.NAMED_NUMBERS, {
            ("f", "z"): {"p": False, "what": "a planted z-score"},
            ("h", "z"): {"p": True, "grid": 2001, "what": "a planted p under a name that the pattern does not read"}}
        try:
            got = [m.classify_unread("f", x) for x in found]
            self.assertEqual([(x["kind"], x["p"], x["what"], x.get("exact"), x.get("across_by_the_fractions"),
                               x.get("off_grid")) for x in got],
                             [("another name", False, "a planted z-score", None, None, None),
                              ("no name", True, "a planted p in a column", ["128/2001", "82/2001"],
                               [0.05], 0),
                              ("no name", False, "a planted share", None, None, None)])
            with self.assertRaises(RuntimeError) as cm:           # a number without a name that the table lacks
                m.classify_unread("g", ph)
            self.assertIn("UNNAMED_NUMBERS does not say what it is", str(cm.exception))
            with self.assertRaises(RuntimeError) as cm:           # a name that the table lacks: no name is taken on
                m.classify_unread("g", z)                         # trust as no p's ('p-value = ', 'p_values[3] = ')
            self.assertIn("a number named 'z'", str(cm.exception))
            self.assertIn("NAMED_NUMBERS does not say what it is", str(cm.exception))
            as_p = m.classify_unread("h", z)                      # a p under such a name gets its fractions too
            self.assertEqual((as_p["kind"], as_p["p"], as_p["off_grid"], as_p["exact"], as_p["across"],
                              as_p["across_by_the_fractions"]),
                             ("another name", True, 0, ["160/2001", "20/2001"], [0.05], [0.05, 0.01]))
        finally:
            m.UNNAMED_NUMBERS, m.NAMED_NUMBERS = saved, saved_named
        # the pattern does not read 'p-value = ' or an indexed name, and the list takes neither for a number that
        # is known: each has a name ('value', 'p_values') that must be in NAMED_NUMBERS
        self.assertEqual(b.p_values("p-value = 0.0300 and p_values[3] = 0.0400"), [])
        self.assertEqual(m.unit_numbers("p-value = 0.0300 and p_values[3] = 0.0400"),
                         [(0, 0.03, "value", False), (2, 0.04, "p_values", False)])
        src559 = (ROOT / "analysis" / "r559_formulaicity_index.py").read_text(encoding="utf-8")
        for line in ("N_PERM = 2000", "(1 + ge[r]) / (N_PERM + 1.0)"):
            self.assertIn(line, src559, line)
        self.assertEqual({k[0]: v["grid"] for k, v in m.UNNAMED_NUMBERS.items() if v["p"]},
                         {"r712 r528_vowel_harmony_ocp": 2000 + 1, "r712 r559_formulaicity_index": 2000 + 1})
        # a number printed on a line: across by the fractions and not as printed, so in the second list alone
        o_before = "KH  24  0.3214  0.0500 (low N)\nx  err=0.06  sd=+-0.0100  z= +0.08\n"
        o_after = "KH  24  0.3214  0.0510 (low N)\nx  err=0.05  sd=+-0.0600  z= +0.07\n"
        self.assertEqual(m.numbers_unread_across(o_before, o_after), ([], 4))      # KH's two, err and z: none across
        on = m.numbers_unread_on_a_line(o_before, o_after)
        self.assertEqual([(x["masked"], x["number_index"], x["before"], x["after"], x["on"], x["across"], x["name"])
                          for x in on],
                         [("KH # # # (low N)", 2, 0.05, 0.051, [0.05], [], None),
                          ("x err=# sd=+# z= #", 0, 0.06, 0.05, [0.05], [], "err")])
        self.assertEqual(m.numbers_unread_on_a_line(o_before, o_before), [])
        self.assertEqual(m.unit_numbers("x  err=0.06  sd=+-0.0100  z= +0.08"),      # the sd after '+-' is not seen
                         [(0, 0.06, "err", False), (2, 0.08, "z", False)])
        saved, m.UNNAMED_NUMBERS = m.UNNAMED_NUMBERS, {
            ("f", "KH # # # (low N)", 0, 2): {"p": True, "grid": 2001, "what": "a planted p printed on a line"}}
        saved_named, m.NAMED_NUMBERS = m.NAMED_NUMBERS, {("f", "err"): {"p": False, "what": "a planted error"}}
        try:
            kh, err = (m.classify_unread("f", x) for x in on)
            self.assertEqual((kh["kind"], kh["p"], kh["exact"], kh["across"], kh["across_by_the_fractions"]),
                             ("no name", True, ["100/2001", "102/2001"], [], [0.05]))
            self.assertEqual((err["kind"], err["p"], err["what"]), ("another name", False, "a planted error"))
            with self.assertRaises(RuntimeError) as cm:           # printed on a line and in no table: the run stops
                m.classify_unread("g", on[0])
            self.assertIn("across no line as printed and printed on [0.05]", str(cm.exception))
        finally:
            m.UNNAMED_NUMBERS, m.NAMED_NUMBERS = saved, saved_named

    def test_carriers(self):
        m, t = self.mod, self.r742
        text = [s for s, v in m.KIND_SELECTIONS.items() if v == (m.TEXT_OF,)]
        self.assertEqual(text, [s for (_, s, recs) in m.KIND_ORDER if set(recs) <= set(m.TEXT_KIND)])
        for step in text:                                            # a text kind is carried by the text, in any script
            self.assertEqual(m.carriers("analysis/r572_coverage_v3.py", step, t), {step: [m.TEXT_OF]})
            self.assertEqual(m.carriers("analysis/no_such_script.py", step, t), {step: [m.TEXT_OF]})
        self.assertEqual(m.carriers("analysis/r458_diachronic_axis.py", "the sites", t), {"the sites": ["site"]})
        self.assertEqual(m.carriers("analysis/r489_robustness_audit.py", "the sites", t),      # reads no site
                         {"the sites": "not established"})
        self.assertEqual(m.carriers("analysis/r476_document_genre_typology.py", "PK Zg 22's support", t),
                         {"PK Zg 22's support": ["cult supports"]})
        self.assertEqual(m.carriers("analysis/r489_robustness_audit.py", "PK Zg 22's support", t),
                         {"PK Zg 22's support": "not established"})
        both = m.carriers("analysis/r458_diachronic_axis.py", "the sites + PK Zg 22's support", t)
        self.assertEqual(both, {"the sites": ["site"], "PK Zg 22's support": ["cult supports"]})
        self.assertEqual(m.carriers("analysis/r458_diachronic_axis.py", "unchanged", t), {})
        self.assertEqual(m.carriers("analysis/r458_diachronic_axis.py", "the rest", t), {})

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        # R744's two scripts and R745's came after this round: they read the layer as R743 left it and pin its
        # sha256. R746's adoption round, the next one, classifies them with its own two scripts. All five are taken
        # out of the scan here.
        later = {"analysis/r744_dating_table.py", "analysis/r744_commodity_mix_by_date.py",
                 "analysis/r745_synopsis_on_computed_quantities.py"} | R746_SCRIPTS
        cons = {k: [f for f in v if f not in later] for k, v in self.mod.consumers().items()}
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        r742 = self.mod._B
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r742.CONSUMERS)), NEW_SCRIPTS)
        self.assertEqual(len(cons["found"]), len(r742.CONSUMERS) + 2)
        self.assertEqual(len(cons["found"]), 38)
        self.assertIn("with_r743=False", self.mod.CONSUMERS["analysis/r742_current_corpus_adoption.py"])
        self.assertIn("not re-run after R743", self.mod.CONSUMERS["analysis/r742_metadata_errata.py"])
        self.assertIn("stops with a message", self.mod.CONSUMERS["analysis/r742_claims_examined.py"])
        self.assertIn("build(with_r743)", self.mod.CONSUMERS["analysis/r710_current_corpus.py"])
        self.need_report()
        self.assertEqual(self.data["consumers"], cons)

    def test_r742_adoption_stops_with_a_message(self):
        """R742's adoption script stops with a message before it builds or writes anything, and builds R742's layer with
        build(with_r743=False) where it would run (R742's change to R741's)."""
        r742 = _load("r742_adoption_stop_for_r743_test", "analysis/r742_current_corpus_adoption.py")
        self.assertEqual(r742.POST_R742_SHA, self.mod.PRE_R743_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r742.POST_R742_SHA)
        src = inspect.getsource(r742.main)
        stop = src.index("if sha(CURRENT) != POST_R742_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertLess(stop, src.index(".mkdir("))
        self.assertIn("_, after, log_after, *_ = r710.build(with_r743=False)", src)
        with self.assertRaises(SystemExit) as cm:
            r742.main()
        self.assertIn("the current corpus has moved on since R742", str(cm.exception))

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(self.mod.SNAPSHOT_REV, "f6ee3add6721b6699a8dbae1671356ccb1e90d0b")     # the full hash
        self.assertEqual(snap, self.prev)

    def test_snapshot_before_is_r742s_state(self):
        """The values before this round are R742's: its layer and change log, the manifest's G11 22 rows and H 607, no
        G12; R714 refreshed by r742 with its one mark; the reports' input hashes name R742's layer; R712's snapshot
        holds the six diagnostics that the path follows, D1, D2 and D5 to D8 (nothing is added beside it in this
        round)."""
        p = self.prev
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G11"], lay["corrections"]["H"], lay["changed_records"],
                          lay["open_variants"], lay["open_variant_records"], lay["resolved_variant_records"]),
                         (22, 607, 471, 209, 158, 17))
        self.assertNotIn("G12", lay["corrections"])
        self.assertEqual(sum(lay["corrections"].values()), 1307)
        self.assertEqual(p["r714"]["corrections_refreshed_by"], "r742")
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        for rep in ("r711", "r712", "r713"):
            self.assertEqual(p[rep]["input_hashes"]["current"], R742_LAYER, rep)
        self.assertLessEqual(set(self.mod.D_SOURCES), set(p["r712"]["post_hoc"]))
        self.assertEqual(sorted(p), ["layer", "r711", "r712", "r713", "r714", "source"])

    def test_report_records(self):
        """The report (after the chain): the kinds, the invariants, no move at 'the rest', every recorded step the one
        its values give, the input hashes. Of the p-values across a line, 'across' is recomputed here from the
        report's own printed values (that holds the record together; it does not test the print: a value printed on a
        line counts as not below it). The values printed on a line and R528's by its fractions are held to what
        p_on_a_line() and p_across_exact() say of the recorded lines, and the numbers that the pattern does not read
        to numbers_unread_across(), numbers_unread_on_a_line() and classify_unread(); the two tables of such numbers
        name what the two lists hold, and no more."""
        self.need_report()
        d = self.data
        self.assertEqual(d["kinds"], {t: [list(x) for x in v] for t, v in self.mod.kinds(self.r743).items()})
        self.assertEqual(d["invariants"], json.loads(json.dumps(self.inv)))
        self.assertEqual(d["sources_of_moves"]["moves_at_the_rest"], [])
        self.assertEqual(d["layer_sha256"], {"pre_r743": R742_LAYER, "current": self.mod.POST_R743_SHA})
        self.assertEqual(d["decisions"], json.loads(json.dumps(self.r743.DECISIONS)))
        self.assertEqual(d["adopted"], "r743_petras_first_edition_errata")
        n = len(self.mod.PATH)
        for rnd, v in d["sources_of_moves"].get("r711", {}).items():
            self.assertEqual(v["labels"]["steps"], self.mod.steps_of_move(*v["labels"]["values"]), rnd)
            for p, x in v["values"].items():
                self.assertEqual(len(x["values"]), n, (rnd, p))
                self.assertEqual(x["steps"], self.mod.steps_of_move(*x["values"]), (rnd, p))
            self.assertTrue(all(v["last_equals_new"].values()), rnd)       # the last path layer gives the new layer's
        for cid, v in d["sources_of_moves"].get("r712", {}).get("claims", {}).items():
            for q, x in v.items():
                self.assertEqual(x["steps"], self.mod.steps_of_move(*x["values"]), (cid, q))
                self.assertEqual(len(x["values"]), n, (cid, q))
        for w, v in d["words_along_the_path"].items():
            for t, x in v.items():
                self.assertEqual(x["steps"], self.mod.steps_of_move(*x["values"]), (w, t))
                self.assertNotIn("the rest", x["steps"], (w, t))
        pa = d["p_values_across"]
        self.assertEqual((pa["lines"], pa["pattern"]), (list(self.mod.P_LINES), self.mod.P_RX.pattern))
        self.assertLessEqual(set(pa["found"]), set(pa["compared"]))
        for f, found in pa["found"].items():
            for x in found:
                self.assertEqual(x["across"], [t for t in self.mod.P_LINES if (x["before"] < t) != (x["after"] < t)], f)
                self.assertEqual(self.mod._B.masked(x["text_before"]), self.mod._B.masked(x["text_after"]), f)
                if f.startswith("r712 "):                   # followed along the path, from R742's layer to the new one
                    self.assertEqual(x["path"]["steps"], self.mod.steps_of_move(*x["path"]["values"]), f)
                    self.assertEqual((x["path"]["values"][0], x["path"]["values"][-1]), (x["before"], x["after"]), f)
        # what R742's two tables do not see: the results that neither layer has, the values printed on a line (each
        # recorded line gives the recorded row again), and the sides by the fractions for a source on a grid
        self.assertEqual(d["changed_words"]["not_compared"], self.mod.NOT_COMPARED)
        self.assertLessEqual(set(d["changed_words"]["lines_in_another_order"]),
                             set(d["changed_words"]["files_that_differ"]))
        self.assertEqual(pa["grids"], self.mod.P_GRIDS)
        self.assertEqual(sorted(pa["exact"]), sorted(f for f in pa["grids"] if f in pa["compared"]))
        for f, on in pa["printed_on_a_line"].items():
            for x in on:
                self.assertTrue(x["before"] in x["on"] or x["after"] in x["on"], f)
                (again,) = [y for y in self.mod.p_on_a_line(x["text_before"], x["text_after"])
                            if y["p_index"] == x["p_index"]]
                self.assertEqual((again["before"], again["after"], again["on"], again["across_as_printed"]),
                                 (x["before"], x["after"], x["on"], x["across_as_printed"]), f)
        for f, ex in pa["exact"].items():
            self.assertEqual((ex["grid"], ex["off_grid"]), (self.mod.P_GRIDS[f], 0), f)
            printed = {(x["masked"], x["occurrence"], x["p_index"]) for x in pa["found"].get(f, [])}
            exact = {(x["masked"], x["occurrence"], x["p_index"]) for x in ex["found"]}
            self.assertEqual(exact - printed, {(x["masked"], x["occurrence"], x["p_index"])
                                               for x in ex["not_in_the_printed_table"]}, f)
            self.assertEqual(printed - exact, {(x["masked"], x["occurrence"], x["p_index"])
                                               for x in ex["printed_and_not_exact"]}, f)
            for x in ex["found"] + ex["printed_and_not_exact"]:
                (again,) = [y for y in (self.mod.p_across_exact(x["text_before"], x["text_after"], ex["grid"])["found"]
                                        + self.mod.p_across_exact(x["text_before"], x["text_after"],
                                                                  ex["grid"])["printed_and_not_exact"])
                            if y["p_index"] == x["p_index"]]
                self.assertEqual((again["exact"], again["across"]), (x["exact"], x["across"]), f)
        # the numbers that the pattern does not read: each recorded pair of lines gives the recorded number again, a
        # number under a name is in NAMED_NUMBERS and one without a name in UNNAMED_NUMBERS, and a p among them is
        # followed along the path
        un = pa["unread"]
        self.assertLessEqual(set(un["found"]), set(un["compared"]))
        self.assertLessEqual(set(un["printed_on_a_line"]), set(un["compared"]))
        keys, names = set(), set()
        both = ([(f, v, self.mod.numbers_unread_across) for f, v in un["found"].items()]
                + [(f, v, self.mod.numbers_unread_on_a_line) for f, v in un["printed_on_a_line"].items()])
        for f, items, fn in both:
            for x in items:
                got = fn(x["text_before"], x["text_after"])
                (again,) = [y for y in (got if isinstance(got, list) else got[0])
                            if y["number_index"] == x["number_index"]]
                self.assertEqual((again["before"], again["after"], again["across"], again["name"]),
                                 (x["before"], x["after"], x["across"], x["name"]), f)
                if "on" in x:                               # printed on a line on one of the two layers
                    self.assertTrue(x["before"] in x["on"] or x["after"] in x["on"], f)
                    self.assertEqual(again["on"], x["on"], f)
                again = {**again, "occurrence": x["occurrence"]}   # which line of its form it is, the file alone says
                self.assertEqual(json.loads(json.dumps(self.mod.classify_unread(f, again))),
                                 {k: v for k, v in x.items() if k != "path"}, f)
                self.assertEqual(x["kind"], "another name" if x["name"] else "no name", f)
                if x["name"] is None:
                    keys.add((f, x["masked"], x["occurrence"], x["number_index"]))
                else:
                    names.add((f, x["name"]))
                if x["p"]:
                    self.assertEqual(x["off_grid"], 0, f)
                    if f.startswith("r712 "):
                        self.assertEqual(x["path"]["steps"], self.mod.steps_of_move(*x["path"]["values"]), f)
                        self.assertEqual((x["path"]["values"][0], x["path"]["values"][-1]),
                                         (x["before"], x["after"]), f)
        self.assertEqual(keys, set(self.mod.UNNAMED_NUMBERS))       # the tables name what the run found, and no more
        self.assertEqual(names, set(self.mod.NAMED_NUMBERS))
        for name, path in (("before_r743.json", REPORT / "before_r743.json"),
                           ("r743_module", ROOT / "analysis" / "r743_petras_first_edition_errata.py")):
            self.assertEqual(d["input_hashes"][name], self.mod.text_sha(path), name)
        # the manifest as R743 left it, before R746 regenerated it
        self.assertEqual(d["input_hashes"]["manifest"], self.prev746["layer"]["manifest_text_sha256"])
        self.assertEqual(sorted(d["input_hashes"]), ["before_r743.json", "manifest", "r743_module"])

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are the committed reports' of R743 (regenerated on R743's layer, R714
        by --refresh-corrections r743), and before it the snapshot's; the moved sets are recomputed from the one
        against the other; R714 keeps its one mark, and its code does not change in this round. Since R746
        regenerated the four reports, the values as R743 left them are read from R746's snapshot of the commit
        before it (reports/r746/before_r746.json: the labels, the seed-0 values, the claims, the diagnostics, the X
        values, R714's counts, marks and input hashes); the two reports that R714 was refreshed from are held to
        git."""
        self.need_report()
        d, prev, now = self.data, self.prev, self.prev746
        r711, r712, r713, r714 = now["r711"], now["r712"], now["r713"], now["r714"]      # as R743 left them
        self.assertEqual(d["r711"]["verdict"], [prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(d["r712"]["verdict"], [prev["r712"]["verdict"], r712["verdict"]])
        for rep in (r711, r712, r713):
            self.assertEqual(rep["input_hashes"]["current"], d["layer_sha256"]["current"])
        lab_now = r711["labels_current"]
        self.assertEqual(sorted(lab_now), sorted(r711["moved_p_or_power"]))
        self.assertEqual(d["r711"]["labels_moved"],
                         sorted(x for x, v in lab_now.items() if prev["r711"]["labels_current"].get(x) != v))
        for rnd in lab_now:
            old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            new = {p: b for p, _, b in r711["moved_p_or_power"][rnd]}
            vals = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
            n = [prev["r711"]["n_moved"].get(rnd), r711["n_moved"][rnd]]
            self.assertEqual(d["r711"]["numbers_moved"].get(rnd),
                             {"n_moved": n, "values": vals} if vals or n[0] != n[1] else None, rnd)
        self.assertNotEqual(r711["fingerprint"], prev["r711"]["fingerprint"])      # it moves with the layer
        rows = r712["claims"]                                    # {claim: its status and its values on the layer}
        self.assertEqual(sorted(c for c in rows if rows[c] != prev["r712"]["claims"].get(c)),
                         sorted(d["r712"]["claims_moved"]))
        for cid, m in d["r712"]["claims_moved"].items():
            self.assertEqual(m["status"], [prev["r712"]["claims"][cid]["status"], rows[cid]["status"]], cid)
            self.assertEqual(m["current"], [prev["r712"]["claims"][cid]["current"], rows[cid]["current"]], cid)
        # the diagnostics that the documents quote (D1, D2, D5 to D8) are R712's committed report's, and before the
        # round the snapshot's
        self.assertEqual(sorted(d["r712"]["diagnostics"]["current"]), sorted(self.mod.D_SOURCES))
        for key in self.mod.D_SOURCES:
            whole = key in ("D1_coverage_actual_denominators", "D2_ceiling")
            for side, rep in (("current", r712), ("pre_r743", prev["r712"])):
                self.assertEqual(d["r712"]["diagnostics"][side][key],
                                 rep["post_hoc"][key] if whole else rep["post_hoc"][key]["current"], (side, key))
        self.assertEqual(d["r712"]["diagnostics_moved"],
                         sorted(k for k in self.mod.D_SOURCES if d["r712"]["diagnostics"]["pre_r743"][k]
                                != d["r712"]["diagnostics"]["current"][k]))
        now713 = {x: r713[x] for x in ("X1_w_findspot_0", "X2_current", "X3_current")}
        self.assertEqual(d["r713"]["moved"],
                         {x: [prev["r713"][x], v] for x, v in now713.items() if prev["r713"][x] != v})
        self.assertEqual(prev["r713"]["X1_w_findspot_0"], now713["X1_w_findspot_0"])      # X1 runs on the baseline
        self.assertEqual(r714["corrections_refreshed_by"], "r743")
        rec = d["r714"]
        self.assertEqual(rec["marks"], r714["downgrades_marked"])
        self.assertTrue(rec["marks_as_before"])
        self.assertEqual([x["round"] for x in rec["marks"]], ["R525"])
        self.assertEqual(rec["counts"]["important_results_that_hold"],
                         [prev["r714"]["important_results_that_hold"], r714["important_results_that_hold"]])
        self.assertEqual(rec["counts"]["downgraded"], [prev["r714"]["downgraded"], r714["downgraded"]])
        col = rec["column"]
        self.assertEqual(sorted(col["by_marks_alone"] + col["with_values"]), col["moved"])
        # R714's code is the committed one: the column's moves are the layer's (R712's and R713's values) or the mark's;
        # and R714 was refreshed from R712's and R713's reports as R743 left them (the commit before R746)
        refreshed_from = ("reports/r712/synopsis_recheck.json", "reports/r713/inventory_corrections.json")

        def show(rev: str, rel: str) -> bytes:
            return subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{rel}"], capture_output=True,
                                  check=True).stdout.replace(b"\r\n", b"\n")
        try:
            committed = show(self.mod.SNAPSHOT_REV, self.mod.R714)
            reports = {rel: show(R746_SNAPSHOT_REV, rel) for rel in refreshed_from}
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        for rel, blob in reports.items():
            self.assertEqual(r714["input_hashes"][rel], hashlib.sha256(blob).hexdigest(), rel)   # refreshed from these
            self.assertEqual(json.loads(blob)["input_hashes"]["current"], d["layer_sha256"]["current"], rel)
        code_now = (ROOT / self.mod.R714).read_bytes().replace(b"\r\n", b"\n")
        code = [x for x in code_now.split(b'"""', 2)[2:]]                 # everything after the module's docstring
        self.assertEqual(code, [x for x in committed.split(b'"""', 2)[2:]])

    def test_carried_forward_and_what_is_kept(self):
        """The adoption's record: none of R711's, R712's and R713's reports says 'carried forward' (each is written
        by its own run on the new layer), so no commit is named; both local inputs were on the machine, so nothing is
        kept from a report on disk; the tree as it stands is held against HEAD."""
        self.need_report()
        quiet = {"says_carried_forward": False, "unborne": False}
        said_nowhere = {k: quiet for k in ("r711", "r712", "r713")}
        self.assertEqual(self.data["carried_forward"], said_nowhere)
        self.assertIsNone(self.data["carried_forward_held_against_the_commit"])
        results = RESULTS.read_text(encoding="utf-8")
        self.assertEqual(results.count(self.mod._B.carried_line(said_nowhere, None) + "\n"), 1)
        self.assertEqual(results.count("CARRIED  "), 1)
        self.assertEqual(self.data["kept_from_the_report_on_disk"], {"r727": False, "rescore": False})
        self.assertIsNotNone(self.data["r727"])
        self.assertIsNotNone(self.data["rescore"])
        files = self.mod._B.CARRIED
        on_disk = {k: json.loads((ROOT / rep).read_text(encoding="utf-8")) for k, (rep, _res) in files.items()}
        try:
            at_head = self.mod._B.committed_fingerprints()
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("git is not available")
        now = self.mod._B.carried_forward(
            on_disk, {k: (ROOT / res).read_text(encoding="utf-8") for k, (_rep, res) in files.items()}, at_head)
        self.assertEqual([k for k, v in now.items() if v["unborne"]], [])

    def test_results_text_prints_what_the_report_holds(self):
        """The adoption's results file says what its report holds: the path, each moved value with its steps, the
        KU-RO rounds, R727, the rescoring, every line of the changed words, the counts of the table of p-values, the
        values printed on a line, R528's fractions, and the two lists of the numbers that the pattern does not read
        (each line is built again from the report's row by the script's own unread_line())."""
        self.need_report()
        text, d = RESULTS.read_text(encoding="utf-8"), self.data
        self.assertIn("PATH     " + " | ".join(f"{t} {s[:12]}..." for t, s in d["path"]["layers_sha256"].items()), text)
        for p, v in d["sources_of_moves"].get("r711_r703_diagnostic", {}).items():
            self.assertIn(f"  R711's diagnostic on R703 {p}: ", text)
            self.assertIn(f"-> {v['steps']}", text)
        self.assertIn("KU-RO    results files identical on R742's layer and on the new one: "
                      + ", ".join(f"{rnd.upper()} {'yes' if same else 'NO'}"
                                  for rnd, same in d["kuro_identical_pre_vs_current"].items()), text)
        if d["kept_from_the_report_on_disk"] == {"r727": False, "rescore": False}:
            self.assertIn("R727     against R742's re-run: verdict A ", text)
            self.assertIn("RESCORE  held-out documents whose gold moves with R743: ", text)
            cw727 = d["r727"]["census_words_along_the_path"]        # the same count need not be the same words
            self.assertIn("         R727's census of Linear A words along the path: "
                          + " | ".join(str(v) for v in cw727["values"]) + f" ({cw727['steps']})", text)
            self.assertEqual(cw727["steps"], self.mod.steps_of_move(*cw727["values"]))
            self.assertEqual(len(cw727["values"]), len(self.mod.PATH))
        for f, v in d["changed_words"]["lines"].items():
            for x in v:
                want = (f"  {f}: on the new layer alone: '{x['after']}'" if x["before"] is None else
                        f"  {f}: on R742's layer alone: '{x['before']}'" if x["after"] is None else
                        f"  {f}: '{x['before']}' -> '{x['after']}'")
                self.assertIn(want, text)
        self.assertNotIn("-> 'None'", text)
        self.assertNotIn("'None' ->", text)
        self.assertNotIn("STOP     ", text)
        self.assertIn("         not compared, having no result on either layer: "
                      + "; ".join(f"{f} ({why})" for f, why in d["changed_words"]["not_compared"].items()), text)
        for f, v in d["changed_words"]["lines_in_another_order"].items():
            self.assertIn(f"{f} ({len(v)} lines)", text)
            for x in v:
                self.assertIn(f"  {f}: at another place: '{(x['after'] or x['before'])[:110]}'", text)
        pa = d["p_values_across"]
        self.assertIn("printed on a line on one of the two layers", text)
        for f, on in pa["printed_on_a_line"].items():
            for x in on:
                self.assertIn(f"  {f}: {x['before']} -> {x['after']}, across as printed: "
                              f"{x['across_as_printed'] or 'no'} ", text)
        for f, ex in pa["exact"].items():
            self.assertIn(f"         {f}: its p stands on the grid k/{ex['grid']} (values off the grid: "
                          f"{ex['off_grid']}); across a line by the exact fractions: {len(ex['found'])}, of them not "
                          f"in the table as printed: {len(ex['not_in_the_printed_table'])}; in the table as printed "
                          f"and not across by the fractions: {len(ex['printed_and_not_exact'])}", text)
            for x in ex["found"]:
                self.assertIn(f"  {f}: {x['exact'][0]} -> {x['exact'][1]} (printed {x['before']} -> {x['after']})",
                              text)
        self.assertIn(f"{sum(len(v) for v in pa['found'].values())} in {len(pa['found'])} files, of "
                      f"{sum(pa['compared'].values())} values that the pattern reads as a p (a name with p, q or P), "
                      f"compared in {len(pa['compared'])} files; pairs skipped: {pa['pairs_skipped']}", text)
        un = pa["unread"]                                # the numbers that the pattern does not read
        self.assertIn(f"and that stand on opposite sides of a line: {sum(len(v) for v in un['found'].values())} in "
                      f"{len(un['found'])} files, of {sum(un['compared'].values())} such numbers compared in "
                      f"{len(un['compared'])} files; of them p-values: "
                      f"{sum(x['p'] for v in un['found'].values() for x in v)} ", text)
        self.assertIn(f"takes it as not below): {sum(len(v) for v in un['printed_on_a_line'].values())} in "
                      f"{len(un['printed_on_a_line'])} files; of them p-values: "
                      f"{sum(x['p'] for v in un['printed_on_a_line'].values() for x in v)}", text)
        for f, items in un["found"].items():
            for x in items:
                self.assertIn(self.mod.unread_line(f, x), text)
                self.assertIn(x["what"], self.mod.unread_line(f, x))
        for f, items in un["printed_on_a_line"].items():
            for x in items:
                self.assertIn(self.mod.unread_line(f, x) + f"; across as printed: {x['across'] or 'no'}", text)

    def test_p_values_across_pins(self):
        """The p-values across a line that the chain's report holds, each with the steps at which it moves."""
        if not PINS_FILLED:
            self.skipTest("PINS_P_ACROSS is not filled until the lead fills it from the report after the chain")
        self.need_report()
        got = {f: [[x["before"], x["after"], x.get("path", {}).get("steps")] for x in found]
               for f, found in self.data["p_values_across"]["found"].items()}
        self.assertEqual(got, PINS_P_ACROSS)

    def test_pins_after_chain(self):
        """The numbers that only the chain yields, against the report (a dotted key of the report -> value)."""
        if not PINS_FILLED:
            self.skipTest("PINS_AFTER_CHAIN is not filled until the lead fills it from the report after the chain")
        self.need_report()
        for key, want in PINS_AFTER_CHAIN.items():
            got = self.data
            for part in key.split("."):
                got = got[part]
            self.assertEqual(got, want, key)

    def test_pins_derived(self):
        """The steps of every followed move, the lines of the changed words, the lines at another place, the p-values
        printed on a line and R528's by its fractions, and the numbers that the pattern does not read (across a
        line; compared; printed on a line), as the documents state them: the report's, by derived()."""
        if not PINS_FILLED or not PINS_DERIVED:
            self.skipTest("PINS_DERIVED is not filled until the lead fills it from the report after the chain")
        self.need_report()
        got = json.loads(json.dumps(derived(self.data), ensure_ascii=False))
        self.assertEqual(sorted(got), sorted(PINS_DERIVED))
        for key, want in PINS_DERIVED.items():
            self.assertEqual(got[key], json.loads(json.dumps(want, ensure_ascii=False)), key)
        # controls of steps_in(): it reads every 'steps' string below a node, once each
        self.assertEqual(steps_in({"a": {"steps": "x", "values": [1, 2]}, "b": [{"steps": "y"}, {"steps": "x"}],
                                   "steps": ["not a string"]}), ["x", "y"])


if __name__ == "__main__":
    unittest.main()
