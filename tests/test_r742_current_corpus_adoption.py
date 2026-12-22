"""R742: step G11 and R742's annotations adopted into the current corpus, and what moves, by kind of change. R741's
layer and change log rebuild byte for byte; outside 'r710' exactly the fields that step G11's rows name move, with their
values; the change log gains the G11 rows alone (step H unchanged); the annotations move in the records R742's tables
name; the five kinds of change are built from the module's rows (and a row of no kind stops it), and the path's test
layers carry them cumulatively, each differing from the one before in its kind's fields alone, the last equal to the
new layer outside 'r710'; steps_of_move names the kinds, 'the rest' and a move back; the changed-words table finds a
planted label, an order within a line and a name and ignores numbers and blank lines (positive and negative
controls); the table of
p-values across a line reads the p-values that a line prints by name and finds a planted p on opposite sides of 0.05 or
of 0.01 in a line whose words are the same (positive and negative controls); carriers()
reads the selections from the scripts' code and says 'not established' where it finds none; R714's column is classed
by four states, R714's code (committed at R741, or present) by the reports that it reads (R741's, or the new ones), on
synthetic columns with every case of the rule and on the reports from git, where the committed code on the committed
reports must give the committed column; 'carried forward' is held against the reports that a commit holds, on planted
reports (the record speaks of a commit only where the sentence is said), in the transcript's two wordings, in the
three scripts' own line, in the record as committed and in the tree as it stands (against HEAD), and the reader of
the committed reports against the snapshot; what is kept from the report on disk where a local input is missing, on
planted reports; R476's classes record by record against numbers written out; the results text holds what the report
holds;
the recorded D6 to D8 have the present report's keys; every reader of the current corpus is classified (R741's 33 and
R742's three); R741's adoption stops with a message; the snapshot of 8202301 reproduces from git and is R741's state.
What only the chain yields is checked against the report where it exists. Its numbers are copied from the report into
two dicts, PINS_AFTER_CHAIN and PINS_P_ACROSS (such a pin holds the report still and cannot find an error of the run
that wrote it), and the tests named above hold a few more values of the report in their own lines.
Since R743 added step G12, R742's own layer is R710's build without R743 (it rebuilds byte for byte), its R711-R714
values and manifest are those R743 found before regenerating them (reports/r743/before_r743.json), and the scripts that
R743 added are classified by R743's adoption round."""
import csv
import hashlib
import importlib.util
import inspect
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r742"
ADOPTION = REPORT / "current_corpus_adoption.json"
R741_LAYER = "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1"
R741_LOG = "193313f3682ae4d4248ec36b635ba93f1725c8df856487bc0d35f14672dc66d8"
NEW_SCRIPTS = ["analysis/r742_claims_examined.py", "analysis/r742_current_corpus_adoption.py",
               "analysis/r742_metadata_errata.py"]
# R743's scripts (its errata module and its adoption), which read the layer and are classified by R743's adoption
# round: taken out of the scan here
R743_SCRIPTS = {"analysis/r743_petras_first_edition_errata.py", "analysis/r743_current_corpus_adoption.py"}
# R744's two scripts (its dating table and its test of the commodity mix by date) read the layer as R743 left it;
# R746's adoption round classifies them: taken out of the scan here
R744_SCRIPTS = {"analysis/r744_dating_table.py", "analysis/r744_commodity_mix_by_date.py"}
# R745's script (the synopsis on computed quantities) reads the layer as R743 left it, through R712's sandbox and,
# for R525 under parser L, directly; R746's adoption round classifies it: taken out of the scan here
R745_SCRIPTS = {"analysis/r745_synopsis_on_computed_quantities.py"}
# R746's scripts (its errata module and its adoption), classified by R746's adoption round: taken out too
R746_SCRIPTS = {"analysis/r746_dates_sites_phaistos_errata.py", "analysis/r746_current_corpus_adoption.py"}
# the reports as R742 left them, before R743 regenerated them (before_r743.json): f6ee3ad, by its full hash
R743_SNAPSHOT_REV = "f6ee3add6721b6699a8dbae1671356ccb1e90d0b"

# ==================================================================================== PINS THAT ONLY THE CHAIN FILLS
# Filled by the lead from reports/r742/current_corpus_adoption.json after the chain: {dotted key of the report: value}
# (e.g. "r712.claims_moved", "r711.labels_moved", "changed_words.files_with_changed_words",
# "sources_of_moves.r712.claims", "examination.cores", "r714.classification.with_the_layer"). Empty until then.
PINS_AFTER_CHAIN: dict = {'r711.verdict': ['CURRENT_CORPUS_RUN_FAIL', 'CURRENT_CORPUS_RUN_FAIL'],
 'r711.labels_moved': [],
 'r711.numbers_moved': {},
 'r711.r703_diagnostic_moved': ['moved_p_or_power'],
 'r712.verdict': ['SYNOPSIS_REVISED', 'SYNOPSIS_REVISED'],
 'r712.claims_moved': {'C02': {'status': ['HOLDS', 'HOLDS'],
                               'current': [{'acc': 99.2, 'random': 47.4}, {'acc': 99.2, 'random': 47.1}]},
                       'C09': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                               'current': [{'Q': 0.15, 'label': 'FRAGILE / WIDE'},
                                           {'Q': 0.11, 'label': 'FRAGILE / WIDE'}]},
                       'C16': {'status': ['HOLDS_MOVED', 'FAILS'],
                               'current': [{'place_chi2': 144.4,
                                            'time_chi2': 25.75,
                                            'time_perm_p': 0.0718,
                                            'label': 'FLAT/null'},
                                           {'place_chi2': 144.4,
                                            'time_chi2': 29.68,
                                            'time_perm_p': 0.0371,
                                            'label': 'weak'}]},
                       'C25': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                               'current': [{'expected': 20.3, 'observed': 2.0},
                                           {'expected': 20.0, 'observed': 2.0}]}},
 'r712.diagnostics_moved': ['D7_r552_archive_order'],
 'r713.moved': {'X2_current': [{'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                          'SEAL_TAG=2, SEAL_OTHER=1',
                                'libation_total': 194.0,
                                'ledger_total': 200.0},
                               {'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                          'SEAL_TAG=2, SEAL_OTHER=1',
                                'libation_total': 187.0,
                                'ledger_total': 200.0}]},
 'r714.classification.moved': ['R458', 'R476', 'R489', 'R547', 'R552', 'R572'],
 'r714.classification.by_r714_alone': ['R572'],
 'r714.classification.with_the_layer': ['R458', 'R476', 'R489', 'R547', 'R552'],
 'r714.classification.by_r714s_own_change': ['R458', 'R476', 'R552', 'R572'],
 'r714.classification.both': ['R458', 'R476', 'R552'],
 'r714.classification.with_the_layer_alone': ['R489', 'R547'],
 'r714.classification.own_change_shows_on_the_new_reports_alone': ['R458'],
 'r714.classification.control_committed_code_on_committed_reports_gives_the_committed_column': True,
 'r712.other_diagnostics_equal_the_snapshots': {'D3_r520': True, 'D4_r564': True},
 'carried_forward': {'r711': {'says_carried_forward': False, 'unborne': False},
                     'r712': {'says_carried_forward': False, 'unborne': False},
                     'r713': {'says_carried_forward': False, 'unborne': False}},
 'r714.classification.by_either_alone': [],
 'r476_by_record': {'libation_total': {'baseline': 238, 'pre_r742': 194, 'current': 187},
                    'zakros': {'records': 53,
                               'stone_vessel_on_the_baseline_and_tablet_now': 44,
                               'of_them_libation_on_the_baseline': 42,
                               'of_them_not_libation_on_the_baseline': {'ZA17': 'UNCLASSIFIABLE',
                                                                        'ZA25': 'UNCLASSIFIABLE'},
                               'libation_on_the_baseline': 45,
                               'libation_now': ['ZAZb3', 'ZAZb34', 'ZAZg34'],
                               'left_libation': 42,
                               'every_one_that_left_is_such_a_ledger': True},
                    'other_sites': {'baseline_to_current': {'leave': {'DRAZg1': 'LABEL_TAG',
                                                                      'FOZc1': 'UNCLASSIFIABLE',
                                                                      'KYZg1': 'LABEL_TAG',
                                                                      'MYZf1': 'UNCLASSIFIABLE',
                                                                      'PEZg5': 'UNCLASSIFIABLE',
                                                                      'PEZg6': 'LABEL_TAG',
                                                                      'THEZg5': 'UNCLASSIFIABLE',
                                                                      'TROZg1': 'LABEL_TAG',
                                                                      'TROZg2': 'LABEL_TAG',
                                                                      'TYZg1': 'LABEL_TAG'},
                                                            'enter': {'KNZg57b': 'UNCLASSIFIABLE'}},
                                    'pre_r742_to_current': {'leave': {'DRAZg1': 'LABEL_TAG',
                                                                      'KYZg1': 'LABEL_TAG',
                                                                      'PEZg6': 'LABEL_TAG',
                                                                      'THEZg5': 'UNCLASSIFIABLE',
                                                                      'TROZg1': 'LABEL_TAG',
                                                                      'TROZg2': 'LABEL_TAG',
                                                                      'TYZg1': 'LABEL_TAG'},
                                                            'enter': {}}}},
 'kept_from_the_report_on_disk': {'r727': False, 'rescore': False},
 'changed_words.files_that_differ_in_hashes_alone': ['r711 r687', 'r711 r690', 'r711 r692', 'r711 r693',
                                                     'r711 r694', 'r711 r695', 'r711 r696', 'r711 r697',
                                                     'r711 r698', 'r711 r699', 'r711 r701', 'r711 r704',
                                                     'r711 r705', 'r711 r706', 'r711 r707'],
 'sources_of_moves.kuro.r397.diff': {'removed': 2,
                                     'added': 2,
                                     'blocks': [{'op': 'replace',
                                                 'before_from': 7,
                                                 'after_from': 7,
                                                 'before': ['All GRA-bearing admin tablets (with or without '
                                                            'KU-RO): 74'],
                                                 'after': ['All GRA-bearing admin tablets (with or without KU-RO): '
                                                           '73']},
                                                {'op': 'replace',
                                                 'before_from': 571,
                                                 'after_from': 571,
                                                 'before': ['GRA admin tablets in corpus (total, includes those '
                                                            'without KU-RO): 74'],
                                                 'after': ['GRA admin tablets in corpus (total, includes those '
                                                           'without KU-RO): 73']}]},
 'sources_of_moves.r711_r703_diagnostic': {'.L2_architecture.p_corrected': {'values': [0.0016525872662639825,
                                                                                       0.0016525872662639825,
                                                                                       0.001739565543435771,
                                                                                       0.001739565543435771,
                                                                                       0.001739565543435771,
                                                                                       0.001739565543435771,
                                                                                       0.001739565543435771],
                                                                            'steps': 'the Zg supports'}},
 'changed_words.lines.r712 r458_diachronic_axis': [{'masked': 'A. commodity-mix (tablet) | FLAT/null | perm p=# '
                                                              '(asymp chi#=# p=# INVALID at N=#)',
                                                    'count': [1, 0],
                                                    'before': 'A. commodity-mix (tablet)     | FLAT/null     | '
                                                              'perm p=0.0718 (asymp chi2=25.7 p=2.48e-04 INVALID '
                                                              'at N=17)',
                                                    'after': None},
                                                   {'masked': 'A. commodity-mix (tablet) | weak | perm p=# (asymp '
                                                              'chi#=# p=# INVALID at N=#)',
                                                    'count': [0, 1],
                                                    'before': None,
                                                    'after': 'A. commodity-mix (tablet)     | weak          | perm '
                                                             'p=0.0371 (asymp chi2=29.7 p=4.52e-05 INVALID at '
                                                             'N=15)'},
                                                   {'masked': 'EARLY(PH+PE) (n_comm= #): VIR=#%, GRA=#%, HIDE=#%, '
                                                              'FIC=#%, VIN=#%, CAP=#%',
                                                    'count': [1, 0],
                                                    'before': 'EARLY(PH+PE)   (n_comm=  17): VIR=24%, GRA=18%, '
                                                              'HIDE=18%, FIC=12%, VIN=12%, CAP=12%',
                                                    'after': None},
                                                   {'masked': 'EARLY(PH+PE) (n_comm= #): VIR=#%, HIDE=#%, GRA=#%, '
                                                              'FIC=#%, CAP=#%, CYP=#%',
                                                    'count': [0, 1],
                                                    'before': None,
                                                    'after': 'EARLY(PH+PE)   (n_comm=  15): VIR=27%, HIDE=20%, '
                                                             'GRA=13%, FIC=13%, CAP=13%, CYP=7%'},
                                                   {'masked': 'EARLY-tablet closers (n=#): NI(#), HIDE+[?](#), '
                                                              'GRA+PA(#), TO-*#-RE(#), ≈ ¹⁄#(#), SE-SA-PA#(#), '
                                                              ']PA[(#), ]SI(#), I-DA-PA#-I-SA-RI(#), '
                                                              ']JA-SI-DA-RA[(#)',
                                                    'count': [0, 1],
                                                    'before': None,
                                                    'after': 'EARLY-tablet closers (n=41): NI(2), HIDE+[?](2), '
                                                             'GRA+PA(1), TO-*49-RE(1), ≈ ¹⁄6(1), SE-SA-PA3(1), '
                                                             ']PA[(1), ]SI(1), I-DA-PA3-I-SA-RI(1), '
                                                             ']JA-SI-DA-RA[(1)'},
                                                   {'masked': 'EARLY-tablet closers (n=#): NI(#), HIDE+[?](#), '
                                                              'VIN(#), GRA+PA(#), TO-*#-RE(#), GRA+TI+E(#), ≈ '
                                                              '¹⁄#(#), SE-SA-PA#(#), ]PA[(#), ]SI(#)',
                                                    'count': [1, 0],
                                                    'before': 'EARLY-tablet closers (n=43): NI(2), HIDE+[?](2), '
                                                              'VIN(2), GRA+PA(1), TO-*49-RE(1), GRA+TI+E(1), ≈ '
                                                              '¹⁄6(1), SE-SA-PA3(1), ]PA[(1), ]SI(1)',
                                                    'after': None},
                                                   {'masked': 'EARLY-tablet openers (n=#): U-KA-RE(#), '
                                                              'RU-PI-[?]-*#-MI(#), ]DI-RA-DI-NA(#), [?]-NA(#), '
                                                              'A-SE-TU-*#F(#), *#(#), ]MI+JA(#), I-NA-WA(#), '
                                                              ']DI-PA-JA[(#), ]TA(#)',
                                                    'count': [0, 1],
                                                    'before': None,
                                                    'after': 'EARLY-tablet openers (n=41): U-KA-RE(1), '
                                                             'RU-PI-[?]-*305-MI(1), ]DI-RA-DI-NA(1), [?]-NA(1), '
                                                             'A-SE-TU-*21F(1), *556(1), ]MI+JA(1), I-NA-WA(1), '
                                                             ']DI-PA-JA[(1), ]TA(1)'},
                                                   {'masked': 'EARLY-tablet openers (n=#): VIN(#), U-KA-RE(#), '
                                                              'RU-PI-[?]-*#-MI(#), GRA+TI+E(#), ]DI-RA-DI-NA(#), '
                                                              '[?]-NA(#), A-SE-TU-*#F(#), *#(#), ]MI+JA(#), '
                                                              'I-NA-WA(#)',
                                                    'count': [1, 0],
                                                    'before': 'EARLY-tablet openers (n=43): VIN(2), U-KA-RE(1), '
                                                              'RU-PI-[?]-*305-MI(1), GRA+TI+E(1), ]DI-RA-DI-NA(1), '
                                                              '[?]-NA(1), A-SE-TU-*21F(1), *556(1), ]MI+JA(1), '
                                                              'I-NA-WA(1)',
                                                    'after': None},
                                                   {'masked': 'EARLY: ADMIN=# CULT=# SEAL=#',
                                                    'count': [1, 0],
                                                    'before': 'EARLY: ADMIN=59, CULT=10, SEAL=9',
                                                    'after': None},
                                                   {'masked': 'EARLY: ADMIN=# SEAL=# CULT=# OTHER=#',
                                                    'count': [0, 1],
                                                    'before': None,
                                                    'after': 'EARLY: ADMIN=56, SEAL=11, CULT=9, OTHER=1'},
                                                   {'masked': 'EARLY: Tablet=# Lames (short thin tablet)=# Clay '
                                                              'vessel=# Roundel=# Nodule=# Sealing=# Inked '
                                                              'inscription=# Stone object=#',
                                                    'count': [0, 1],
                                                    'before': None,
                                                    'after': 'EARLY: Tablet=33, Lames (short thin tablet)=14, Clay '
                                                             'vessel=8, Roundel=8, Nodule=6, Sealing=5, Inked '
                                                             'inscription=1, Stone object=1'},
                                                   {'masked': 'EARLY: Tablet=# Lames (short thin tablet)=# '
                                                              'Roundel=# Clay vessel=# Sealing=# Nodule=# Stone '
                                                              'object=# Inked inscription=#',
                                                    'count': [1, 0],
                                                    'before': 'EARLY: Tablet=35, Lames (short thin tablet)=14, '
                                                              'Roundel=9, Clay vessel=8, Sealing=5, Nodule=4, '
                                                              'Stone object=2, Inked inscription=1',
                                                    'after': None}],
 'changed_words.lines.r712 r538_orthographic_standardization': [{'masked': 'raw support tags (records): Nodule:# '
                                                                           'Tablet:# Roundel:# Clay vessel:# Stone '
                                                                           'vessel:# Metal object:# Lames (short '
                                                                           'thin tablet):# Sealing:# Stone '
                                                                           'object:# Inked inscription:# Clay '
                                                                           'object:# Architecture:#',
                                                                 'count': [0, 1],
                                                                 'before': None,
                                                                 'after': 'raw support tags (records): Nodule:893, '
                                                                          'Tablet:432, Roundel:151, Clay '
                                                                          'vessel:77, Stone vessel:60, Metal '
                                                                          'object:23, Lames (short thin '
                                                                          'tablet):18, Sealing:12, Stone '
                                                                          'object:12, Inked inscription:9, Clay '
                                                                          'object:7, Architecture:6'},
                                                                {'masked': 'raw support tags (records): Nodule:# '
                                                                           'Tablet:# Roundel:# Clay vessel:# Stone '
                                                                           'vessel:# Metal object:# Stone object:# '
                                                                           'Lames (short thin tablet):# Sealing:# '
                                                                           'Inked inscription:# Architecture:# '
                                                                           '#-sided bar:#',
                                                                 'count': [1, 0],
                                                                 'before': 'raw support tags (records): '
                                                                           'Nodule:891, Tablet:434, Roundel:151, '
                                                                           'Clay vessel:77, Stone vessel:60, Metal '
                                                                           'object:23, Stone object:19, Lames '
                                                                           '(short thin tablet):18, Sealing:12, '
                                                                           'Inked inscription:9, Architecture:6, '
                                                                           '3-sided bar:5',
                                                                 'after': None}],
 'changed_words.lines.r713 r476_document_genre_typology': [{'masked': '(# small sites) N=# LIBATION=# '
                                                                      'UNCLASSIFIABLE=# LABEL_TAG=# SEAL_TAG=# '
                                                                      'LEDGER=# SEAL_WHAT=#',
                                                            'count': [0, 1],
                                                            'before': None,
                                                            'after': '(41 small sites)     N=69    LIBATION=49, '
                                                                     'UNCLASSIFIABLE=11, LABEL_TAG=4, SEAL_TAG=3, '
                                                                     'LEDGER=1, SEAL_WHAT=1'},
                                                           {'masked': '(# small sites) N=# LIBATION=# '
                                                                      'UNCLASSIFIABLE=# SEAL_TAG=# LEDGER=# '
                                                                      'SEAL_WHAT=#',
                                                            'count': [1, 0],
                                                            'before': '(38 small sites)     N=68    LIBATION=53, '
                                                                      'UNCLASSIFIABLE=10, SEAL_TAG=3, LEDGER=1, '
                                                                      'SEAL_WHAT=1',
                                                            'after': None},
                                                           {'masked': 'Clay object N=# LABEL_TAG=# '
                                                                      'UNCLASSIFIABLE=#',
                                                            'count': [0, 1],
                                                            'before': None,
                                                            'after': 'Clay object                  N=7     '
                                                                     'LABEL_TAG=6, UNCLASSIFIABLE=1'},
                                                           {'masked': 'LABEL_TAG (N=#): DRAZg# KYZg# PEZg# TROZg# '
                                                                      'TROZg# TYZg# ZAZg#',
                                                            'count': [0, 1],
                                                            'before': None,
                                                            'after': 'LABEL_TAG       (N=7): DRAZg1, KYZg1, PEZg6, '
                                                                     'TROZg1, TROZg2, TYZg1, ZAZg35'},
                                                           {'masked': 'LABEL_TAG (N=#): ZAZg#',
                                                            'count': [1, 0],
                                                            'before': 'LABEL_TAG       (N=1): ZAZg35',
                                                            'after': None},
                                                           {'masked': 'Petras # #',
                                                            'count': [0, 1],
                                                            'before': None,
                                                            'after': 'Petras                    0        2'},
                                                           {'masked': 'Petras N=# LIBATION=# SEAL_WHAT=# '
                                                                      'NAMED_ALLOC=# LEDGER=# UNCLASSIFIABLE=# '
                                                                      'LABEL_TAG=#',
                                                            'count': [0, 1],
                                                            'before': None,
                                                            'after': 'Petras               N=11    LIBATION=5, '
                                                                     'SEAL_WHAT=2, NAMED_ALLOC=1, LEDGER=1, '
                                                                     'UNCLASSIFIABLE=1, LABEL_TAG=1'},
                                                           {'masked': 'Petras N=# LIBATION=# UNCLASSIFIABLE=# '
                                                                      'NAMED_ALLOC=# LEDGER=# SEAL_WHAT=#',
                                                            'count': [1, 0],
                                                            'before': 'Petras               N=12    LIBATION=6, '
                                                                      'UNCLASSIFIABLE=3, NAMED_ALLOC=1, LEDGER=1, '
                                                                      'SEAL_WHAT=1',
                                                            'after': None},
                                                           {'masked': 'Pyrgos # #',
                                                            'count': [1, 0],
                                                            'before': 'Pyrgos                    0        1',
                                                            'after': None},
                                                           {'masked': 'Tylissos N=# NAMED_ALLOC=# LEDGER=# '
                                                                      'SEAL_WHAT=# LIBATION=# LABEL_TAG=#',
                                                            'count': [0, 1],
                                                            'before': None,
                                                            'after': 'Tylissos             N=6     NAMED_ALLOC=2, '
                                                                     'LEDGER=1, SEAL_WHAT=1, LIBATION=1, '
                                                                     'LABEL_TAG=1'},
                                                           {'masked': 'Tylissos N=# NAMED_ALLOC=# LIBATION=# '
                                                                      'LEDGER=# SEAL_WHAT=#',
                                                            'count': [1, 0],
                                                            'before': 'Tylissos             N=6     NAMED_ALLOC=2, '
                                                                      'LIBATION=2, LEDGER=1, SEAL_WHAT=1',
                                                            'after': None}],
 'r714.counts': {'important_results_that_hold': [136, 136],
                 'downgraded': [['R433', 'R450', 'R476', 'R479', 'R480', 'R525', 'R564', 'R572'],
                                ['R433', 'R450', 'R458', 'R476', 'R479', 'R480', 'R525', 'R564', 'R572']],
                 'corrected_rounds': [23, 24]},
 'r714.marks_as_before': True,
 'kuro_identical_pre_vs_current': {'r397': False, 'r459': True, 'r533': True, 'r558': True},
 'r525_moves': False,
 'r525_parser_l.c22_under_L': {'pre_r742': 'HOLDS', 'current': 'HOLDS'},
 'word_census.standard.types': [591, 591],
 'word_census.standard.tokens': [848, 848],
 'changed_words.files': 37,
 'changed_words.files_that_differ': ['r711 r687', 'r711 r690', 'r711 r692', 'r711 r693', 'r711 r694', 'r711 r695',
                                     'r711 r696', 'r711 r697', 'r711 r698', 'r711 r699', 'r711 r701', 'r711 r704',
                                     'r711 r705', 'r711 r706', 'r711 r707', 'r712 r458_diachronic_axis',
                                     'r712 r485_predictive_validation', 'r712 r489_robustness_audit',
                                     'r712 r520_cross_document_linkage', 'r712 r522_calendar_temporal_test',
                                     'r712 r528_vowel_harmony_ocp', 'r712 r538_orthographic_standardization',
                                     'r712 r547_damage_survivorship_audit',
                                     'r712 r552_survivorship_corrected_economy', 'r712 r555_khania_tablet_archive',
                                     'r712 r559_formulaicity_index', 'r712 r572_coverage_v3',
                                     'r713 r476_document_genre_typology'],
 'changed_words.files_with_changed_words': ['r712 r458_diachronic_axis', 'r712 r485_predictive_validation',
                                            'r712 r528_vowel_harmony_ocp', 'r712 r538_orthographic_standardization',
                                            'r712 r547_damage_survivorship_audit',
                                            'r713 r476_document_genre_typology'],
 'p_values_across.compared': {'r712 r458_diachronic_axis': 9,
                              'r712 r528_vowel_harmony_ocp': 163,
                              'r712 r547_damage_survivorship_audit': 4,
                              'r712 r552_survivorship_corrected_economy': 1},
 'p_values_across.pairs_skipped': 0,
 'sources_of_moves.r712.sources_on_earlier_layers': ['r458_diachronic_axis', 'r485_predictive_validation',
                                                     'r489_robustness_audit', 'r547_damage_survivorship_audit',
                                                     'r552_survivorship_corrected_economy'],
 'sources_of_moves.r712.last_layer_failed': ['r564_target_309family'],
 'sources_of_moves.r713.X2_current.libation_total.values': [194.0, 194.0, 187.0, 187.0, 187.0, 187.0, 187.0],
 'sources_of_moves.r713.X2_current.libation_total.steps': 'the Zg supports',
 'sources_of_moves.kuro.r397.steps': 'the W supports',
 'sources_of_moves.moves_at_the_rest': [],
 'examination.cores.current.core_tokens': 250,
 'examination.cores.current.residue_pct': 5.2,
 'examination.read_share_pct': {'pre_r742': 82.7, 'current': 82.7},
 'examination.report_names_the_new_layer': True,
 'translated_words_readers.n_scripts': 46,
 'translated_words_readers.read_translatedWords': {},
 'annotation_readers': {},
 'consumers.unclassified': [],
 'sources_of_moves.r712.claims.C02.random.steps': 'the W supports',
 'sources_of_moves.r712.claims.C02.random.values': [47.4, 47.1, 47.1, 47.1, 47.1, 47.1, 47.1],
 'sources_of_moves.r712.claims.C09.Q.steps': 'the W supports',
 'sources_of_moves.r712.claims.C09.Q.values': [0.15, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11],
 'sources_of_moves.r712.claims.C16.label.steps': 'the W supports',
 'sources_of_moves.r712.claims.C16.label.values': ['FLAT/null', 'weak', 'weak', 'weak', 'weak', 'weak', 'weak'],
 'sources_of_moves.r712.claims.C16.time_chi2.steps': 'the W supports',
 'sources_of_moves.r712.claims.C16.time_chi2.values': [25.75, 29.68, 29.68, 29.68, 29.68, 29.68, 29.68],
 'sources_of_moves.r712.claims.C16.time_perm_p.steps': 'the W supports',
 'sources_of_moves.r712.claims.C16.time_perm_p.values': [0.0718, 0.0371, 0.0371, 0.0371, 0.0371, 0.0371, 0.0371],
 'sources_of_moves.r712.claims.C25.expected.steps': 'the W supports',
 'sources_of_moves.r712.claims.C25.expected.values': [20.3, 20.0, 20.0, 20.0, 20.0, 20.0, 20.0],
 'sources_of_moves.r712.diagnostics.D7_r552_archive_order.steps': 'the W supports'}
# The p-values across a line that the chain's report holds: {file: [[before, after, the steps of the path or None]]}
PINS_P_ACROSS: dict = {'r712 r458_diachronic_axis': [[0.0718, 0.0371, 'the W supports']],
 'r712 r528_vowel_harmony_ocp': [[0.07, 0.0285, 'the Zg supports'], [0.0665, 0.0235, 'the Zg supports'],
                                 [0.013, 0.007, 'the Zg supports']]}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R742CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r742_adoption_test", "analysis/r742_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r742_adoption_test", "analysis/r710_current_corpus.py")
        cls.r742 = cls.r710.r742
        cls.prev = json.loads((REPORT / "before_r742.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8")) if ADOPTION.exists() else None
        cls.errata = json.loads((REPORT / "metadata_errata.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r742=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r743=False)          # R742's layer (R743 came later)
        cls.prev743 = json.loads((ROOT / "reports" / "r743" / "before_r743.json").read_text(encoding="utf-8"))
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r742)
        cls.texts = cls.mod.path_layers(cls.before, cls.after, cls.r742)

    def need_report(self):
        if self.data is None:
            self.skipTest("the adoption has not run yet (reports/r742/current_corpus_adoption.json is absent)")

    def test_pre_r742_layer_and_change_log_rebuild_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R742_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R742_LOG_SHA)
        self.assertEqual((self.mod.PRE_R742_SHA, self.mod.PRE_R742_LOG_SHA), (R741_LAYER, R741_LOG))
        self.assertEqual((self.r742.PRE_R742_SHA256, self.r742.PRE_R742_LOG_SHA256), (R741_LAYER, R741_LOG))
        self.assertEqual((self.errata["layer"]["r741_sha256"], self.errata["layer"]["r741_changelog_sha256"]),
                         (R741_LAYER, R741_LOG))
        self.assertEqual((self.prev["layer"]["sha256"], self.prev["layer"]["changelog_sha256"]), (R741_LAYER, R741_LOG))
        new = hashlib.sha256(self.mod.layer_text(self.after).encode("utf-8")).hexdigest()
        self.assertEqual(self.mod.POST_R742_SHA, new)                               # R742's layer, rebuilt
        self.assertEqual(self.prev743["layer"]["sha256"], new)                      # ... as committed at f6ee3ad
        self.assertEqual(self.errata["layer"]["sha256"], new)

    def test_text_fields_annotations_and_change_log_move_as_expected(self):
        inv = self.inv
        self.assertTrue(inv["fields_move_as_declared"])
        self.assertEqual(inv["changed_records"], sorted(self.r742.TEXT))
        self.assertEqual({r: sorted(f) for r, f in inv["fields"].items()},
                         {r: sorted({m[1] for m in s.get("metadata", [])} | ({"translatedWords"} if s.get("edits")
                                                                           else set()))
                          for r, s in self.r742.TEXT.items()})
        self.assertTrue(inv["annotations_move_as_named"])
        self.assertEqual(inv["changelog"], {"gained": 22, "lost": 0, "gained_by_class": {"G11": 22}, "holds": True})
        self.assertEqual(inv["r710_key_dropped"], [])
        self.assertEqual([r for r in self.before_log.rows if r[1] == "H"],
                         [r for r in self.after_log.rows if r[1] == "H"])

    def test_kinds_and_the_path(self):
        m = self.mod
        k = m.kinds(self.r742)
        self.assertEqual({t: sorted({r for r, _ in v}) for t, v in k.items()},
                         {t: sorted(recs) for t, _, recs in m.KIND_ORDER})
        self.assertEqual(sum(len(v) for v in k.values()), 22)                      # every G11 row, once
        self.assertEqual(list(m.PATH), ["pre_r742", "w_supports", "zg_supports", "contexts", "sites", "glosses",
                                        "current"])
        self.assertEqual(len(m.STEPS), len(m.PATH) - 1)
        lays = [self.before] + [json.loads(self.texts[t]) for t, _, _ in m.KIND_ORDER]
        for (tag, _, _), a, b in zip(m.KIND_ORDER, lays, lays[1:]):
            moved = sorted((r, f) for r in b for f in b[r] if a[r].get(f) != b[r].get(f))
            self.assertEqual(moved, sorted(k[tag]), tag)                            # its kind's fields alone
            for r, f in moved:
                self.assertEqual(b[r][f], self.after[r][f], (tag, r, f))
            self.assertEqual([list(b[r]) for r in b], [list(self.before[r]) for r in self.before], tag)   # key order
        last = lays[-1]
        self.assertEqual({r: m.content(last[r]) for r in last}, {r: m.content(self.after[r]) for r in self.after})
        self.assertEqual({r: last[r].get("r710") for r in last}, {r: self.before[r].get("r710") for r in self.before})
        fake = type("T", (), {"TEXT": {**self.r742.TEXT, "HT1": {"metadata": [("support_metadata", "support", "a",
                                                                                 "b", "x")]}}})
        with self.assertRaises(AssertionError):                                     # a support row of no kind
            m.kinds(fake)
        fake.TEXT = {r: s for r, s in self.r742.TEXT.items() if r != "PEWs"}
        with self.assertRaises(AssertionError):                                     # a kind without its records
            m.kinds(fake)
        if self.data is not None:
            self.assertEqual(self.data["path"]["layers_sha256"], {
                **{"pre_r742": R741_LAYER, "current": m.POST_R742_SHA},     # R742's layer (R743 came later)
                **{t: hashlib.sha256(x.encode("utf-8")).hexdigest() for t, x in self.texts.items()}})

    def test_steps_of_move_names_the_kinds_and_the_rest(self):
        s = self.mod.steps_of_move
        self.assertEqual(s(1, 2, 2, 2, 2, 2, 2), "the W supports")
        self.assertEqual(s(1, 1, 1, 1, 1, 2, 2), "the glosses")
        self.assertEqual(s(1, 1, 1, 1, 1, 1, 2), "the rest")
        self.assertEqual(s(1, 1, 2, 2, 1, 1, 1), "the Zg supports + the sites (moves back)")
        self.assertEqual(s(1, 2, 3, 3, 3, 3, 3), "the W supports + the Zg supports")
        self.assertEqual(s(*[0] * 7), "unchanged")
        src = inspect.getsource(self.mod.main)
        self.assertIn("raise SystemExit(\"R742's adoption stops: a value moves at 'the rest'", src)
        self.assertLess(src.index("if rest_moves:"), src.index("OUT_JSON.write_text("))     # it stops before writing

    def test_changed_words_finds_a_planted_label(self):
        """Positive and negative controls of the changed-words table: numbers alone and blank lines are not changed
        words; a planted label, an order within a line and a name are found, with both lines."""
        m = self.mod
        a = "VERDICT: HOLDS (p = 0.031)\n\nKH  12  0.5\norder: HT > MA > KH\n"
        self.assertEqual(m.changed_lines(a, a.replace("0.031", "0.044").replace("12", "13") + "\n\n"), [])
        got = m.changed_lines(a, a.replace("HOLDS", "FAILS"))
        self.assertEqual([(x["before"], x["after"]) for x in got if x["before"]],
                         [("VERDICT: HOLDS (p = 0.031)", None)])
        self.assertEqual([x["after"] for x in got if x["after"]], ["VERDICT: FAILS (p = 0.031)"])
        self.assertTrue(m.changed_lines(a, a.replace("HT > MA > KH", "HT > KH > MA")))      # within a line
        self.assertTrue(m.changed_lines(a, a.replace("KH  12", "ZA  12")))                   # a name
        h1, h2 = "da06a0b3" * 8, "813caded" * 8                      # a hash of an input is masked as a number is
        self.assertEqual(m.changed_lines(f".input_hashes.corpus = {h1}\n", f".input_hashes.corpus = {h2}\n"), [])
        self.assertTrue(m.changed_lines(f"x = {h1[:31]}g\n", f"x = {h2[:31]}g\n"))   # a shorter string is not
        self.assertTrue(m.changed_lines(f"layer {h1} HOLDS\n", f"layer {h2} FAILS\n"))  # a word beside one is found
        ha, hb = f"corpus {h1}\nVERDICT: HOLDS (p = 0.031)\n", f"corpus {h2}\nVERDICT: HOLDS (p = 0.031)\n"
        cw = m.changed_words({"f1": (a, a.replace("0.031", "0.05")), "f2": (a, a.replace("HOLDS", "FAILS")),
                              "f3": (a, a), "f4": (ha, hb), "f5": (ha, hb.replace("0.031", "0.05"))})
        self.assertEqual((cw["files"], cw["files_that_differ"], cw["files_with_changed_words"]),
                         (5, ["f1", "f2", "f4", "f5"], ["f2"]))
        # a file that differs in a hash of an input alone is told apart; one where a number differs too is not
        self.assertEqual(cw["files_that_differ_in_hashes_alone"], ["f4"])
        self.assertEqual(m.flat({"b": [1, {"c": "x"}], "a": 2}), [".a = 2", ".b[0] = 1", ".b[1].c = x"])

    def test_p_across_finds_a_planted_p(self):
        """Positive and negative controls of the table of p-values across a line: the pattern reads the p-values that
        a line prints by name and nothing else; a p on opposite sides of 0.05 or of 0.01 in a line whose words are the
        same is found, with the lines it crosses; a p that stays on one side, a line whose words change (the other
        table's) and an unchanged line are not; a pair that prints a different number of p-values is counted."""
        m = self.mod
        for line, want in (("perm p=0.0718 (asymp chi2=25.7 p=1.2e-04 INVALID at N=17)", [0.0718, 1.2e-04]),
                           ("p_hi=0.9720  p_lo=0.0285  (n=191)", [0.9720, 0.0285]),
                           ("permutation p (two-sided, 2000x) = 0.0005", [0.0005]),
                           (".rows[3].perm_p = 0.031", [0.031]), (".x.p_corrected = 0.00174", [0.00174]),
                           ("Poisson-binomial P(X <= 2) = 7.30e-09", [7.30e-09]),
                           ("two-sided p=0.0070", [0.0070]), ("pvalue: 0.2  pval=0.3", [0.2, 0.3]),
                           ("n_perm = 2000  step = 3  top = 0.5  phi(GRA,OLE) = +0.286  exp = 0.4", []),
                           ("modularity Q = 0.1539", []), ("p = 12  q = 3.5", [])):
            self.assertEqual(m.p_values(line), want, line)
        a = "row A  p=0.07  n=10\nrow B  p=0.20\nlabel FLAT p=0.06\nrow A  p=0.30  n=10\nrow C  p=0.011\n"
        b = "row A  p=0.03  n=9\nrow B  p=0.21\nlabel weak p=0.04\nrow A  p=0.008  n=10\nrow C  p=0.011\n"
        found, compared, skipped = m.p_across(a, b)
        self.assertEqual([(x["occurrence"], x["p_index"], x["before"], x["after"], x["across"]) for x in found],
                         [(0, 0, 0.07, 0.03, [0.05]), (1, 0, 0.30, 0.008, [0.05, 0.01])])
        self.assertEqual((found[0]["text_before"], found[0]["text_after"]),
                         ("row A  p=0.07  n=10", "row A  p=0.03  n=9"))
        self.assertEqual((compared, skipped), (3, 0))      # rows A, B, A; the label's line is the other table's
        self.assertEqual(m.p_across(a, a), ([], 0, 0))
        self.assertEqual(len(m.p_across(a, a.replace("0.20", "0.049"))[0]), 1)          # row B alone
        self.assertEqual(m.p_across("x p=0.05\n", "x p=0.06\n"), ([], 1, 0))             # 0.05 is not below 0.05
        self.assertEqual(m.p_across("x p=0.5 q=2\n", "x p=0.4 q=0.5\n"), ([], 0, 1))     # one p against two
        form = found[1]["masked"]
        self.assertEqual((m.p_at(b, form, 0, 0), m.p_at(b, form, 1, 0)), (0.03, 0.008))
        self.assertIsNone(m.p_at(b, form, 2, 0))
        self.assertIsNone(m.p_at(b, form, 0, 1))
        self.assertIsNone(m.p_at(b, "no such line", 0, 0))
        src = inspect.getsource(m.main)                    # the p's steps reach the stop at 'the rest'
        self.assertLess(src.index("note(f\"the p of {f} at"), src.index("if rest_moves:"))

    def test_carriers_read_the_scripts_code(self):
        m, t = self.mod, self.r742
        sel = m.selections_of("analysis/r458_diachronic_axis.py", t)
        self.assertLessEqual({"tablets", "cult supports", "context", "site", "sealing class"}, set(sel))
        self.assertIn("EARLY_SITES", sel["site"])
        self.assertEqual(m.carriers("analysis/r458_diachronic_axis.py", "the sites", t), {"the sites": ["site"]})
        self.assertIn("(not read)", m.selections_of("analysis/r559_formulaicity_index.py", t)["site"])
        self.assertEqual(m.carriers("analysis/r489_robustness_audit.py", "the sites", t),      # reads no site
                         {"the sites": "not established"})
        self.assertEqual(m.carriers("analysis/r458_diachronic_axis.py", "the W supports + the contexts", t),
                         {"the W supports": ["tablets", "sealing class"], "the contexts": ["context"]})
        self.assertEqual(m.carriers("analysis/r476_document_genre_typology.py", "the Zg supports", t),
                         {"the Zg supports": ["cult supports"]})
        self.assertIn("administrative supports",                                   # the errata module's ADMIN_NODULE
                      m.carriers("analysis/r459_total_hierarchy_arithmetic.py", "the W supports", t)["the W supports"])
        self.assertEqual(m.carriers("analysis/r476_document_genre_typology.py", "the glosses", t),
                         {"the glosses": "not established"})
        self.assertEqual(m.carriers("analysis/no_such_script.py", "the sites", t), {"the sites": "not established"})

    def test_r714_classify(self):
        """R714's column is classed by four states: R714's code (as committed at R741, or present) by the reports
        that it reads (those committed at R741, or the new ones). The rule asks what a moved row's PRESENT text owes
        to each change: R714's own change where the committed code would not write it on the new reports; the layer
        where the present code would not write it on R741's reports. One synthetic row for every case: the layer
        alone (R489); R714's change alone (R572); both (R552, R476; and R458, where the change of the code shows on
        the new reports alone, because it acts only where a claim fails); either change alone gives the present
        text (R600); a change of the code that shows on R741's reports alone, which is not R714's own here, since
        the committed code writes the present text on the new reports (R601); and a move that the committed code
        alone shows, which is not the layer's (R602)."""
        committed = {"R458": "C16 holds; p 0.12 -> 0.10", "R552": "", "R572": "C13 holds", "R476": "X2 (238 -> 194)",
                     "R489": "Q 0.21 -> 0.15", "R433": "X1", "R600": "x", "R601": "p", "R602": "p"}
        new_old = {"R458": "C16 holds; p 0.12 -> 0.10", "R552": "D7: REST - KH -79.1", "R572": "C13 holds; D6: 242",
                   "R476": "X2 reworded (238 -> 194)", "R489": "Q 0.21 -> 0.15", "R433": "X1",
                   "R999": "a round that the table does not hold", "R600": "y", "R601": "q", "R602": "r"}
        old_new = {"R458": "C16 fails (label)", "R552": "", "R572": "C13 holds", "R476": "X2 (238 -> 187)",
                   "R489": "Q 0.21 -> 0.11", "R433": "X1", "R600": "y", "R601": "r", "R602": "q"}
        after = {"R458": "C16 fails (label, p 0.12 -> 0.04)", "R552": "D7: REST - KH -60.8",
                 "R572": "C13 holds; D6: 242", "R476": "X2 reworded (238 -> 187)", "R489": "Q 0.21 -> 0.11",
                 "R433": "X1", "R600": "y", "R601": "r", "R602": "r"}
        got = self.mod.r714_classify(committed, new_old, old_new, after)
        self.assertEqual(got["moved"], ["R458", "R476", "R489", "R552", "R572", "R600", "R601", "R602"])
        self.assertEqual(got["by_r714s_own_change"], ["R458", "R476", "R552", "R572", "R602"])
        self.assertEqual(got["with_the_layer"], ["R458", "R476", "R489", "R552", "R601"])
        self.assertEqual((got["by_r714_alone"], got["with_the_layer_alone"], got["both"], got["by_either_alone"]),
                         (["R572", "R602"], ["R489", "R601"], ["R458", "R476", "R552"], ["R600"]))
        self.assertEqual(got["own_change_shows_on_the_new_reports_alone"], ["R458"])
        self.assertEqual(got["rows"]["R552"], {
            "committed": "", "new_code_on_r741s_reports": "D7: REST - KH -79.1",
            "committed_code_on_the_new_reports": "", "after": "D7: REST - KH -60.8"})
        # every moved row falls into exactly one of the four classes
        four = got["by_r714_alone"] + got["with_the_layer_alone"] + got["both"] + got["by_either_alone"]
        self.assertEqual(sorted(four), got["moved"])
        # controls: were the two codes the same, nothing would be R714's own; were the reports the same, nothing
        # would move with the layer
        self.assertEqual(self.mod.r714_classify(committed, committed, after, after)["by_r714s_own_change"], [])
        self.assertEqual(self.mod.r714_classify(committed, after, committed, after)["with_the_layer"], [])

    def test_r714_columns_from_git(self):
        """The four states on the real reports. Control: R714's code as committed at R741, executed on the reports
        committed there, gives the column that was committed, row for row. Then: its present code on those reports
        has R552's D7 text with R741's margin, -79.1 (-60.8 on the new layer) and leaves R458's row as committed;
        the committed code on the new reports writes R458's failing C16 with the label alone, where the present
        code names the numbers too, and knows no D7; and the report's classification is these four states'.
        The new reports are R742's: R712's and R713's as committed with R742 (R743 regenerated them since), and
        the column as R742 left it (before_r743.json)."""
        r712_now = self.prev743["r712"]                  # R712 as R742 left it: its D6 to D8, baseline halves
        committed = self.prev["r714"]["corrected_by_r712_r713"]
        try:
            control = self.mod.r714_column_of_committed_code(self.mod.SNAPSHOT_REV, on_committed_reports=True)
            mid = self.mod.r714_column_on_r741s_layer(self.mod.SNAPSHOT_REV, self.prev["r712_new_diagnostics"],
                                                      r712_now)
            old_new = self.mod.r714_column_of_committed_code(self.mod.SNAPSHOT_REV, reports_rev=R743_SNAPSHOT_REV)
        except subprocess.CalledProcessError:
            self.skipTest("git history not available")
        self.assertEqual(len(committed), 136)
        for rnd, text in committed.items():
            self.assertEqual(control.get(rnd) or "", text or "", rnd)
        cur = self.prev743["r714"]["corrected_by_r712_r713"]          # the column as R742 left it
        self.assertEqual(self.prev743["r714"]["corrections_refreshed_by"], "r742")
        self.assertIn("REST - KH -79.1 notational units", mid["R552"])
        self.assertIn("REST - KH -60.8 notational units", cur["R552"])
        self.assertEqual((committed.get("R552") or "", old_new.get("R552") or ""), ("", ""))
        self.assertEqual(mid["R572"], cur["R572"])
        self.assertNotEqual(mid["R572"], committed["R572"])
        self.assertEqual(old_new["R572"], committed["R572"])
        self.assertEqual(mid["R458"], committed["R458"])
        self.assertEqual(old_new["R458"],
                         "R712 C16 fails as registered on the current corpus (label FLAT/null -> weak)")
        self.assertEqual(cur["R458"], "R712 C16 fails as registered on the current corpus (label FLAT/null -> weak, "
                                      "place_chi2 147.9 -> 144.4, time_chi2 19.78 -> 29.68, time_perm_p 0.1587 -> "
                                      "0.0371)")
        cls = self.mod.r714_classify(committed, mid, old_new, cur)
        rep = self.data["r714"]["classification"]
        self.assertEqual({k: rep[k] for k in cls}, cls)
        self.assertIs(rep["control_committed_code_on_committed_reports_gives_the_committed_column"], True)
        self.assertEqual(cls["moved"], ["R458", "R476", "R489", "R547", "R552", "R572"])
        self.assertEqual(cls["by_r714s_own_change"], ["R458", "R476", "R552", "R572"])
        self.assertEqual(cls["with_the_layer"], ["R458", "R476", "R489", "R547", "R552"])
        self.assertEqual((cls["by_r714_alone"], cls["with_the_layer_alone"], cls["both"], cls["by_either_alone"]),
                         (["R572"], ["R489", "R547"], ["R458", "R476", "R552"], []))
        self.assertEqual(cls["own_change_shows_on_the_new_reports_alone"], ["R458"])

    def test_carried_forward(self):
        """R711, R712 and R713 carry their rows forward from the report that they find, and say 'the committed rows
        are carried forward': borne where that report has the fingerprint of the one that a commit holds, unborne
        where an earlier run of the same round wrote it. Planted reports and results texts: where the sentence is
        not said, the record does not speak of fingerprints, whatever the commit holds (the verdict owes nothing to
        a commit then, and is the same whenever the adoption runs); where it is said, the record has whether the
        commit holds the rows. The transcript's line in its two wordings, the second of which no run of this round
        takes. The line that the check looks for stands once in each of the three scripts. The adoption's record as
        committed: none of the three says the sentence, and no commit is named. The reader of the committed reports
        raises on a revision that does not exist (read as a commit without reports, it would make a true 'carried
        forward' unborne) and gives the snapshot's fingerprints at the snapshot's revision; and the tree as it
        stands is held against HEAD (which catches a run of one of the three after the adoption)."""
        f = self.mod.carried_forward
        line = "inputs unchanged (fingerprint 33e543d65d00947f...): the committed rows are carried forward"
        self.assertIn(self.mod.CARRIED_LINE, line)
        key = "fingerprint_is_that_of_the_report_in_that_commit"
        quiet = {"says_carried_forward": False, "unborne": False}
        reports = {"r711": {"fingerprint": "new", "carried_forward": False}, "r712": {"fingerprint": "new"},
                   "r713": {"fingerprint": "same"}}
        texts = {"r711": "RE-RUNS (own code ...)\n  [job] r703\n", "r712": line + "\n",
                 "r713": line.replace("rows", "re-runs") + "\n"}
        self.assertEqual([self.mod.says_carried_forward(reports[k], texts[k]) for k in ("r711", "r712", "r713")],
                         [False, True, True])
        got = f(reports, texts, {"r711": "old", "r712": "old", "r713": "same"})
        self.assertEqual(got["r711"], quiet)                               # not said: no word of a fingerprint
        self.assertEqual(got["r712"], {"says_carried_forward": True, key: False, "unborne": True})
        self.assertEqual(got["r713"], {"says_carried_forward": True, key: True, "unborne": False})    # borne
        # not said: the same record whatever the commit holds, the report's own fingerprint or none at all
        for at_commit in ({"r711": "new"}, {"r711": None}, {}):
            self.assertEqual(f({"r711": reports["r711"]}, {"r711": texts["r711"]}, at_commit), {"r711": quiet})
        flag = f({"r711": {"fingerprint": "new", "carried_forward": True}}, {"r711": ""}, {"r711": "old"})
        self.assertEqual(flag["r711"], {"says_carried_forward": True, key: False, "unborne": True})   # R711's own key
        none = f({"r712": {"fingerprint": None}}, {"r712": line}, {"r712": None})
        self.assertIs(none["r712"]["unborne"], True)                       # a commit without the report bears nothing
        self.assertIs(f({"r712": {"fingerprint": "new"}}, {"r712": line}, {})["r712"]["unborne"], True)
        # the transcript's line: no commit where the sentence is not said, the commit where it is
        said_nowhere = {k: quiet for k in ("r711", "r712", "r713")}
        self.assertEqual(self.mod.carried_line(said_nowhere, None),
                         "CARRIED  none of R711's, R712's and R713's reports and results texts says 'carried "
                         "forward': each is written by its own run")
        self.assertEqual(self.mod.carried_line({"r711": quiet, "r713": got["r713"]}, "abcdef0123456789"),
                         "CARRIED  held against the commit that HEAD names at this run (abcdef0): R711 written by "
                         "its own run, R713 carried forward from the report in that commit, which holds its rows")
        # the line stands once in each script, in the branch that carries the rows forward
        self.assertEqual(sorted(self.mod.CARRIED), ["r711", "r712", "r713"])
        for k, script in (("r711", "r711_current_corpus_reruns.py"), ("r712", "r712_synopsis_recheck.py"),
                          ("r713", "r713_inventory_corrections.py")):
            src = (ROOT / "analysis" / script).read_text(encoding="utf-8")
            self.assertEqual(src.count(self.mod.CARRIED_LINE), 1, script)
            rep, res = self.mod.CARRIED[k]
            self.assertTrue((ROOT / rep).exists() and (ROOT / res).exists(), k)
        # the adoption's record as committed: none of the three says the sentence, so no commit is named, and the
        # transcript has the first wording. A run of the adoption alone writes this record whenever it is made
        self.assertEqual(self.data["carried_forward"], said_nowhere)
        self.assertIsNone(self.data["carried_forward_held_against_the_commit"])
        results = (ROOT / "analysis" / "r742_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertEqual(results.count(self.mod.carried_line(said_nowhere, None) + "\n"), 1)
        self.assertEqual(results.count("CARRIED  "), 1)
        self.assertEqual(self.data["r712"]["other_diagnostics_equal_the_snapshots"],
                         {"D3_r520": True, "D4_r564": True})
        files = self.mod.CARRIED
        on_disk = {k: json.loads((ROOT / rep).read_text(encoding="utf-8")) for k, (rep, _res) in files.items()}
        try:
            head = self.mod.commit_of()
            at_head = self.mod.committed_fingerprints()
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("git is not available")
        self.assertRegex(head, r"^[0-9a-f]{40}$")
        # the tree as it stands: no report or results file says 'carried forward' of rows that HEAD does not hold
        now = f(on_disk, {k: (ROOT / res).read_text(encoding="utf-8") for k, (_rep, res) in files.items()}, at_head)
        self.assertEqual([k for k, v in now.items() if v["unborne"]], [])
        # the reader: a revision that does not exist raises, and is not read as a commit without the reports
        with self.assertRaises(subprocess.CalledProcessError):
            self.mod.committed_fingerprints("0" * 40)
        with self.assertRaises(subprocess.CalledProcessError):
            self.mod.commit_of("no-such-revision-of-r742")
        # ... and at the snapshot's revision it gives the fingerprints that the snapshot holds
        try:
            at_snapshot = self.mod.committed_fingerprints(self.mod.SNAPSHOT_REV)
        except subprocess.CalledProcessError:
            self.skipTest("git history not available")
        self.assertEqual(at_snapshot, {k: self.prev[k]["fingerprint"] for k in files})
        self.assertTrue(all(isinstance(v, str) and len(v) == 64 for v in at_snapshot.values()), at_snapshot)

    def test_kept_from_disk(self):
        """Where a local input of R727 or of the rescoring is missing, the adoption keeps the value of its own
        report as found on disk only if that report was made on the same layer, and says why where it keeps nothing.
        Planted reports, one for each case: kept; no report on disk; a report made on another layer; a report of
        this layer without the value. The record of the run itself: both inputs were there, and nothing was kept."""
        f = self.mod.kept_from_disk
        here, there = "a" * 64, "b" * 64
        on_disk = {"layer_sha256": {"pre_r742": "p", "current": here}, "r727": {"vs_r741_rerun": 1}, "rescore": None}
        self.assertEqual(f(on_disk, "r727", here), ({"vs_r741_rerun": 1}, self.mod.KEPT))
        self.assertEqual(f({}, "r727", here), (None, "there is no report of this script on disk"))
        self.assertEqual(f(on_disk, "r727", there), (None, "the report on disk was made on another layer"))
        self.assertEqual(f({"r727": 1}, "r727", here), (None, "the report on disk was made on another layer"))
        self.assertEqual(f(on_disk, "rescore", here), (None, "the report on disk, made on this layer, holds none"))
        self.assertEqual(f(on_disk, "no such key", here), (None, "the report on disk, made on this layer, holds none"))
        reasons = {f(d, k, s)[1] for d, k, s in (({}, "r727", here), (on_disk, "r727", there),
                                                 (on_disk, "rescore", here))}
        self.assertEqual(len(reasons), 3)                                   # a reason of its own for each case
        self.assertNotIn(self.mod.KEPT, reasons)
        # the record: both local inputs were on the machine, so nothing was kept, and both values are the run's
        self.assertEqual(self.data["kept_from_the_report_on_disk"], {"r727": False, "rescore": False})
        self.assertIsNotNone(self.data["r727"])
        self.assertIsNotNone(self.data["rescore"])
        src = (ROOT / "analysis" / "r742_current_corpus_adoption.py").read_text(encoding="utf-8")
        self.assertEqual(src.count('kept_from_disk(prev_out, "r727", sha(CURRENT))'), 1)
        self.assertEqual(src.count('kept_from_disk(prev_out, "rescore", sha(CURRENT))'), 1)

    def test_r476_by_record(self):
        """R476's classes record by record (the adoption's count with R476's own classifier), against numbers
        written out, which are those that the documents state: of Zakros's 53 records 44 are 'Stone vessel' on the
        baseline and 'Tablet' now, 42 of them LIBATION on the baseline (ZA 17 and ZA 25 unclassifiable); LIBATION at
        Zakros 45 -> 3 (ZA Zb 3, ZA Zb 34, ZA Zg 34); at the other sites ten records leave LIBATION and one enters
        (baseline to the new layer), the seven clay objects from R741's layer to the new one; the totals are
        R713's: 238, 194, 187 = 238 - 42 - 10 + 1."""
        d = self.data["r476_by_record"]
        self.assertEqual(d["libation_total"], {"baseline": 238, "pre_r742": 194, "current": 187})
        z = d["zakros"]
        self.assertEqual((z["records"], z["stone_vessel_on_the_baseline_and_tablet_now"],
                          z["of_them_libation_on_the_baseline"], z["libation_on_the_baseline"], z["left_libation"]),
                         (53, 44, 42, 45, 42))
        self.assertEqual(z["of_them_not_libation_on_the_baseline"],
                         {"ZA17": "UNCLASSIFIABLE", "ZA25": "UNCLASSIFIABLE"})
        self.assertEqual(z["libation_now"], ["ZAZb3", "ZAZb34", "ZAZg34"])
        self.assertIs(z["every_one_that_left_is_such_a_ledger"], True)
        o = d["other_sites"]
        self.assertEqual(sorted(o["baseline_to_current"]["leave"]),
                         ["DRAZg1", "FOZc1", "KYZg1", "MYZf1", "PEZg5", "PEZg6", "THEZg5", "TROZg1", "TROZg2", "TYZg1"])
        self.assertEqual(sorted(o["baseline_to_current"]["enter"]), ["KNZg57b"])
        self.assertEqual(o["pre_r742_to_current"]["leave"], {
            "DRAZg1": "LABEL_TAG", "KYZg1": "LABEL_TAG", "PEZg6": "LABEL_TAG", "THEZg5": "UNCLASSIFIABLE",
            "TROZg1": "LABEL_TAG", "TROZg2": "LABEL_TAG", "TYZg1": "LABEL_TAG"})
        self.assertEqual(o["pre_r742_to_current"]["enter"], {})
        self.assertEqual(d["libation_total"]["baseline"] - z["left_libation"]
                         - len(o["baseline_to_current"]["leave"]) + len(o["baseline_to_current"]["enter"]),
                         d["libation_total"]["current"])

    def test_results_text_prints_what_the_report_holds(self):
        """The adoption's results file says what its report holds: the move of R711's diagnostic on R703 with its
        values, where R713's value moves, the KU-RO rounds with R397's two lines, R727, the rescoring, and every
        line of the changed words (it printed six a file, with no mark)."""
        text = (ROOT / "analysis" / "r742_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        d = self.data
        self.assertIn("parts of its post-hoc diagnostic on R703 that move: ['moved_p_or_power']", text)
        for p, v in d["sources_of_moves"]["r711_r703_diagnostic"].items():
            self.assertIn(f"  R711's diagnostic on R703 {p}: ", text)
            self.assertIn(f"-> {v['steps']}", text)
        self.assertIn("  R713 X2_current libation_total: 194 | 194 | 187 | 187 | 187 | 187 | 187 -> the Zg supports",
                      text)
        self.assertIn("KU-RO    results files identical on R741's layer and on the new one: R397 NO, R459 yes, "
                      "R533 yes, R558 yes", text)
        for blk in d["sources_of_moves"]["kuro"]["r397"]["diff"]["blocks"]:
            for x, y in zip(blk["before"], blk["after"]):
                self.assertIn(f"    '{x}' -> '{y}'", text)
        self.assertIn("R727     against R741's re-run: verdict A ", text)
        self.assertIn("RESCORE  held-out documents whose gold moves with R742: none", text)
        lines = [x for f, v in d["changed_words"]["lines"].items() for x in v]
        self.assertGreater(len(lines), 30)
        for f, v in d["changed_words"]["lines"].items():
            for x in v:
                want = (f"  {f}: on the new layer alone: '{x['after']}'" if x["before"] is None else
                        f"  {f}: on R741's layer alone: '{x['before']}'" if x["after"] is None else
                        f"  {f}: '{x['before']}' -> '{x['after']}'")
                self.assertIn(want, text)
        self.assertNotIn("-> 'None'", text)
        self.assertNotIn("'None' ->", text)

    def test_recorded_diagnostics_have_the_present_form(self):
        """R712's D6 to D8 on R741's layer, recorded beside the snapshot, have the keys that the present report has
        for the new layer: a diagnostic that gains a key is recorded again, and cannot pass for a move. The present
        report is R712's as R742 left it (before_r743.json)."""
        r712_now = self.prev743["r712"]
        pre = self.prev["r712_new_diagnostics"]
        self.assertEqual(sorted(pre), sorted(self.mod.NEW_DIAGNOSTICS))
        for k in self.mod.NEW_DIAGNOSTICS:
            self.assertEqual(sorted(pre[k]), sorted(r712_now["post_hoc"][k]["current"]), k)
        self.assertEqual(self.data["r712"]["diagnostics_moved"], ["D7_r552_archive_order"])
        self.assertEqual(pre["D6_residue_own_core"], r712_now["post_hoc"]["D6_residue_own_core"]["current"])
        self.assertEqual(pre["D8_c12_computed"], r712_now["post_hoc"]["D8_c12_computed"]["current"])

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        # R743's: its own adoption round; R744's, R745's and R746's: R746's
        later = R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        cons = {k: [f for f in v if f not in later] for k, v in self.mod.consumers().items()}
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        r741 = _load("r741_adoption_for_r742_test", "analysis/r741_current_corpus_adoption.py")
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r741.CONSUMERS)), NEW_SCRIPTS)
        self.assertEqual(len(cons["found"]), len(r741.CONSUMERS) + 3)
        self.assertIn("with_r742=False", self.mod.CONSUMERS["analysis/r741_current_corpus_adoption.py"])
        self.assertIn("not re-run after R742", self.mod.CONSUMERS["analysis/r741_first_editions_errata.py"])
        self.assertIn("build(with_r742)", self.mod.CONSUMERS["analysis/r710_current_corpus.py"])
        self.need_report()
        self.assertEqual(self.data["consumers"], cons)

    def test_r741_adoption_stops_with_a_message(self):
        """R741's adoption script stops with a message before it builds or writes anything, and builds R741's layer with
        build(with_r742=False) where it would run (R741's change to R740's)."""
        r741 = _load("r741_adoption_stop_for_r742_test", "analysis/r741_current_corpus_adoption.py")
        self.assertEqual(r741.POST_R741_SHA, self.mod.PRE_R742_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r741.POST_R741_SHA)
        src = inspect.getsource(r741.main)
        stop = src.index("if sha(CURRENT) != POST_R741_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertLess(stop, src.index(".mkdir("))
        self.assertIn("_, after, log_after, *_ = r710.build(with_r742=False)", src)
        with self.assertRaises(SystemExit) as cm:
            r741.main()
        self.assertIn("the current corpus has moved on since R741", str(cm.exception))

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(self.mod.SNAPSHOT_REV, "820230160d042826d09e0790de5b91c79c04409f")     # the full hash
        self.assertEqual(snap, {k: v for k, v in self.prev.items() if k != "r712_new_diagnostics"})

    def test_snapshot_before_is_r741s_state(self):
        """The values before this round are R741's: its layer and change log, the manifest's G10 14 rows and H 607, no
        G11; R714 refreshed by r741 with its one mark; the reports' input hashes name R741's layer; R712's snapshot has
        no D6, D7 or D8 (they are new with this round, added beside it by the adoption)."""
        p = self.prev
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G10"], lay["corrections"]["H"], lay["changed_records"],
                          lay["open_variants"], lay["open_variant_records"], lay["resolved_variant_records"]),
                         (14, 607, 465, 208, 157, 17))
        self.assertNotIn("G11", lay["corrections"])
        self.assertEqual(p["r714"]["corrections_refreshed_by"], "r741")
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        for rep in ("r711", "r712", "r713"):
            self.assertEqual(p[rep]["input_hashes"]["current"], R741_LAYER, rep)
        self.assertFalse(set(self.mod.NEW_DIAGNOSTICS) & set(p["r712"]["post_hoc"]))
        if "r712_new_diagnostics" in p:
            self.assertEqual(sorted(p["r712_new_diagnostics"]), sorted(self.mod.NEW_DIAGNOSTICS))

    def test_report_records(self):
        """The report (after the chain): the kinds, the invariants, no move at 'the rest', every recorded step the one
        its values give, the examination made from the new layer, the input hashes."""
        self.need_report()
        d = self.data
        self.assertEqual(d["kinds"], {t: [list(x) for x in v] for t, v in self.mod.kinds(self.r742).items()})
        self.assertEqual(d["invariants"], json.loads(json.dumps(self.inv)))
        self.assertEqual(d["sources_of_moves"]["moves_at_the_rest"], [])
        self.assertTrue(d["examination"]["report_names_the_new_layer"])
        self.assertEqual(d["layer_sha256"], {"pre_r742": R741_LAYER, "current": self.mod.POST_R742_SHA})
        for rnd, v in d["sources_of_moves"].get("r711", {}).items():
            for p, x in v["values"].items():
                self.assertEqual(x["steps"], self.mod.steps_of_move(*x["values"]), (rnd, p))
        pa = d["p_values_across"]
        self.assertEqual((pa["lines"], pa["pattern"]), (list(self.mod.P_LINES), self.mod.P_RX.pattern))
        self.assertLessEqual(set(pa["found"]), set(pa["compared"]))
        for f, found in pa["found"].items():
            for x in found:
                self.assertEqual(x["across"], [t for t in self.mod.P_LINES if (x["before"] < t) != (x["after"] < t)], f)
                self.assertEqual(self.mod.masked(x["text_before"]), self.mod.masked(x["text_after"]), f)
                if f.startswith("r712 "):                   # followed along the path, from R741's layer to the new one
                    self.assertEqual(x["path"]["steps"], self.mod.steps_of_move(*x["path"]["values"]), f)
                    self.assertEqual((x["path"]["values"][0], x["path"]["values"][-1]), (x["before"], x["after"]), f)
        for name, path in (("before_r742.json", REPORT / "before_r742.json"),
                           ("r742_module", ROOT / "analysis" / "r742_metadata_errata.py")):
            self.assertEqual(d["input_hashes"][name], self.mod.text_sha(path), name)
        # the manifest as R742 left it, before R743 regenerated it
        self.assertEqual(d["input_hashes"]["manifest"], self.prev743["layer"]["manifest_text_sha256"])
        # the examination's report is R742's, and no later round writes it
        self.assertEqual(d["input_hashes"]["examination"], self.mod.text_sha(self.mod.EXAMINATION))
        self.assertEqual(sorted(d["input_hashes"]), ["before_r742.json", "examination", "manifest", "r742_module"])

    def test_p_values_across_pins(self):
        """The p-values across a line that the chain's report holds, each with the steps at which it moves."""
        if not PINS_P_ACROSS:
            self.skipTest("PINS_P_ACROSS is empty until the lead fills it from the report after the chain")
        self.need_report()
        got = {f: [[x["before"], x["after"], x.get("path", {}).get("steps")] for x in found]
               for f, found in self.data["p_values_across"]["found"].items()}
        self.assertEqual(got, PINS_P_ACROSS)

    def test_pins_after_chain(self):
        """The numbers that only the chain yields, against the report (a dotted key of the report -> value)."""
        if not PINS_AFTER_CHAIN:
            self.skipTest("PINS_AFTER_CHAIN is empty until the lead fills it from the report after the chain")
        self.need_report()
        for key, want in PINS_AFTER_CHAIN.items():
            got = self.data
            for part in key.split("."):
                got = got[part]
            self.assertEqual(got, want, key)


if __name__ == "__main__":
    unittest.main()
