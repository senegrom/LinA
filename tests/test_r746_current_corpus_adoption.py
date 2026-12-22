"""R746: step G13 and R746's annotations adopted into the current corpus, and what moves, by kind of change. R743's
layer and change log rebuild byte for byte; outside 'r710' exactly the fields that step G13's rows name move, with their
values; the change log gains the G13 rows and moves the rows of step H and the withheld marks that the errata module
names, and nothing else; the annotations move in the records R746's tables name; the kinds of change are built from
the module's rows and its own table of text kinds (a row of no kind, a text record of no kind and a kind without its
record stop it; a field kind without a row is no kind), and the path's test layers carry them cumulatively, each
differing from the one before in its kind's fields alone, the last equal to the new layer outside 'r710';
steps_of_move names the kinds, 'the rest' and a move back; carriers() gives a text kind the text, the contexts a
reader of the field context and the sites a reader of the field site, from R742's tables, and says 'not established'
where the script's own text shows none, with the local modules that it names and that are readers; field_readers()
recounts both tables from the code and does not hold where a table is not the recount; the functions that compare
results files, read p-values and hold 'carried forward' against a commit are R742's own and those for what R742's
tables do not see are R743's own, imported (their controls are in R742's and R743's tests), with this round's tables
of numbers, which stop on a number that they do not know; every reader of the current corpus is classified (R743's
38, R744's two, R745's one and R746's two), and the three registered scripts are classified as their code is;
R743's adoption stops with a message; the snapshot of 90fa2d2 reproduces from git and is R743's state.
R744's commodity mix by date, recounted (post hoc, no weight): the control on R743's layer gives R744's two committed
reports again, number for number, and a planted difference in any of them is found; the tests of a made-up stratum
are counted by hand (the whole stratum, each document, each find spot of more than one, a leave-out that leaves
nothing); a layer whose documents have the tokens of the layer before takes its tests and counts none; the commodity
tokens of the round's documents along the path are typed here; the made-up reading's record is found by its rule,
its tokens are typed here, the reader names the last sign alone in them, and with the other sign as the head it
would name that one; a pinned input of R744 that is not the pinned text stops the recount; what three of the
registered margins do not say by their names on the new layer (a '[' in a sign's name counted as a lost element; the
table's site where step G13 changes the field's; the table's column of R743's field taken as 'the layer's field') is
counted on both layers, typed here, held to the registered margins and to the module's rows, and said in sentences
that hold the counts.
R745's second reading of C13, the residue with the words with a lost sign set aside, recounted (post hoc, no weight):
C13's row of R745's committed report is typed here; on made-up sides the recount gives each layer's count, shares and
sides of the line, the slots that leave the core, enter it or stay in it with another token, the words set aside as
slots, and the steps of every value; a control that is not the committed report's stops it, and so do a list of
words that is not the count and slots that only changed their places, one alone or several side by side; with
stand-ins for the two modules, no capture
of a run that failed, that lies inside the repository or that left no results text is used; in the report every
layer's numbers are held to the arithmetic, the legacy reader's count to R712's D6, and the words set aside to the
layers as this test builds them.
'The rest': on made-up texts, a result that differs between the last path layer and the new one stops the run unless
the table of this round names the line and the line differs in the count of the annotated records alone; in the
report, the results compared whole are those of the table of changed words and the KU-RO rounds, and the one line
that differs is R555's census, with the counts made here. The three outputs are of one run: the report records the
hashes of the results text and of R727's report, which is held to R727's licensing boundary.
What only the chain yields is checked against the report where it exists. Its numbers are copied from the report into
three dicts, PINS_AFTER_CHAIN, PINS_P_ACROSS and PINS_DERIVED (such a pin holds the report still and cannot find an
error of the run that wrote it); they are empty until the lead fills them after the chain. The numbers of the round
that the build gives before any chain are typed in one table, PINS, which the lead refills when the module's tables
change."""
import collections
import copy
import hashlib
import importlib.util
import inspect
import json
import math
import re
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

from later_rounds import scripts_after

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r746"
ADOPTION = REPORT / "current_corpus_adoption.json"
ERRATA = REPORT / "dates_sites_phaistos_errata.json"
BEFORE = REPORT / "before_r746.json"
RESULTS = ROOT / "analysis" / "r746_current_corpus_adoption_results.txt"
R743_LAYER = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"
R743_LOG = "3bb7e176f113028cc72f43adcb7aba86976ed8433e06d5da455ae1e7d2e729b2"
NEW_SCRIPTS = ["analysis/r744_commodity_mix_by_date.py", "analysis/r744_dating_table.py",
               "analysis/r745_synopsis_on_computed_quantities.py", "analysis/r746_current_corpus_adoption.py",
               "analysis/r746_dates_sites_phaistos_errata.py"]
REGISTERED = NEW_SCRIPTS[:3]            # R744's two and R745's one: each pins R743's layer and stops on any other

# ====================================================== PINS: THE ROUND'S NUMBERS THAT THE BUILD GIVES, TYPED ONCE
# Refilled by the lead when the module's tables change (a strike of the user's): the kinds and their path, the change
# log's moves, the consumers, the readers of the two fields, and the recount's tokens for the documents of the round's
# text records on each layer of the path and on the made-up reading.
PINS = {
    "tags": ["contexts", "sites", "ph_wc_46_text", "ph_13_text", "ph_12_a_text", "ph_9_b_text"],
    "steps": ["the contexts", "the sites", "PH Wc 46's text", "PH 13's text", "PH 12 a's text", "PH 9 b's text",
              "the rest"],
    "kind_records": {"contexts": 102, "sites": 13, "ph_wc_46_text": 1, "ph_13_text": 2, "ph_12_a_text": 1,
                     "ph_9_b_text": 1},
    "changelog": {"gained": 123, "lost": 1, "gained_by_class": {"G13": 122, "H": 1}, "lost_by_class": {"H": 1},
                  "holds": True},
    "consumers": 43,
    "readers": {"chain_scripts": 46, "site": 27, "site_by_a_named_module": 14,
                "context": ["analysis/r458_diachronic_axis.py", "analysis/r555_khania_tablet_archive.py",
                            "analysis/r703_reading_leads_audit.py"]},
    "recount": {
        "record": "PH12a", "made_up_tokens": ["*741-VIR+[?]-*339", "HIDE+[?]", "10"],
        # the round's own open variant on the record that the made-up reading counts (the module's locus)
        "open_variant": "tokens 0-1 and 4 (the tabular copy's spacing)",
        "documents": {      # the commodity tokens of the documents of the round's text records, layer by layer
            "pre_r746": {"PH 12": ["VIR"], "PH 13": ["HIDE"], "PH 9": []},
            "contexts": {"PH 12": ["VIR"], "PH 13": ["HIDE"], "PH 9": []},
            "sites": {"PH 12": ["VIR"], "PH 13": ["HIDE"], "PH 9": []},
            "ph_wc_46_text": {"PH 12": ["VIR"], "PH 13": ["HIDE"], "PH 9": []},
            "ph_13_text": {"PH 12": ["VIR"], "PH 13": ["HIDE"], "PH 9": []},
            "ph_12_a_text": {"PH 12": ["VIR", "HIDE"], "PH 13": ["HIDE"], "PH 9": []},
            "ph_9_b_text": {"PH 12": ["VIR", "HIDE"], "PH 13": ["HIDE"], "PH 9": ["VIN"]},
            "current": {"PH 12": ["VIR", "HIDE"], "PH 13": ["HIDE"], "PH 9": ["VIN"]},
            "gorila_tabular_copy": {"PH 12": ["HIDE"], "PH 13": ["HIDE"], "PH 9": ["VIN"]}},
        "early": {          # the early stratum: documents with a commodity token, commodity tokens
            "pre_r746": [10, 19], "contexts": [10, 19], "sites": [10, 19], "ph_wc_46_text": [10, 19],
            "ph_13_text": [10, 19], "ph_12_a_text": [10, 20], "ph_9_b_text": [11, 21], "current": [11, 21],
            "gorila_tabular_copy": [11, 20]},
        "tokens_move_at": ["PH 12 a's text", "PH 9 b's text"],
        # what three registered margins do not say by their names, on R743's layer and on the new one: the early
        # tokens 'written with a lost element' and those of them with every '[' in a sign's name; the labels so
        # counted in the round's documents; the rows whose site in the table is not the field's; the early records
        # of the table by the layer's own field context, and their commodity tokens
        "beside": {
            "lost_element": [[10, 7], [11, 8]],
            "labels": {"PH 12": [["VIR+[?]-*339-HIDE+[?]"], ["VIR+[?]", "HIDE+[?]"]],
                       "PH 13": [["HIDE+[?]-*328"], ["HIDE+[?]"]], "PH 9": [[], []]},
            "lost_element_moves_at": "PH 12 a's text",
            "site_rows": [0, 10], "site_rows_move_at": "the sites",
            "early_by_the_field": [[11, 2], [57, 20]],
        },
    },
}

# ==================================================================================== PINS THAT ONLY THE CHAIN FILLS
# Filled by the lead from reports/r746/current_corpus_adoption.json after the chain: {dotted key of the report: value}.
# Empty until then.
PINS_AFTER_CHAIN: dict = (
    {
     'layer_sha256': {
      'pre_r746': '2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208',
      'current': '67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17',
     },
     'path.layers': [
      'pre_r746', 'contexts', 'sites', 'ph_wc_46_text', 'ph_13_text', 'ph_12_a_text', 'ph_9_b_text', 'current',
     ],
     'path.steps': [
      'the contexts', 'the sites', "PH Wc 46's text", "PH 13's text", "PH 12 a's text", "PH 9 b's text", 'the rest',
     ],
     'path.layers_sha256': {
      'pre_r746': '2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208',
      'contexts': '5c82f92e6d2aaf98a98b92fd246f7dc0ec7fbe1a7509234821f10378ec197aeb',
      'sites': 'e3da4e792b971172acd89832e1325d56bc571b36651d862ab89b97399e1305f1',
      'ph_wc_46_text': '9c16064e566944f395aaab7094bca7eecf77c482d8b4a409237bdcf28d317ecb',
      'ph_13_text': '08d8e06574ae9cdbb5a290b78607c2e438d1fc6bc8757c66ea1afeec118b8448',
      'ph_12_a_text': '00f9382dfcaa2d542ce5b15aee556575e4aa0077ec53e71d4c126f0b94c516f6',
      'ph_9_b_text': 'cda3e2a7fbd1abc27f79b2939ccb2018dca7bc9a70c29b44da6150e6cebe4c4b',
      'current': '67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17',
     },
     'invariants.changed_records': [
      'ARGZg1', 'ARKH1a', 'ARKH1b', 'ARKH2', 'ARKH3a', 'ARKH3b', 'ARKH4a', 'ARKH4b', 'ARKH5', 'ARKH6', 'ARKH7',
      'ARKHZc8', 'ARKHZf9', 'GO2r', 'GO2v', 'KH7a', 'KH7b', 'KH95', 'KH96', 'KH97a', 'KH97b', 'KN1a', 'KN1b', 'MA10a',
      'MA10b', 'MA10c', 'MA10d', 'MA1a', 'MA1b', 'MA1c', 'MA2a', 'MA2b', 'MA2c', 'MA4a', 'MA4b', 'MA6a', 'MA6b',
      'MA6c', 'MA6d', 'PH12a', 'PH12b', 'PH12c', 'PH13a', 'PH13b', 'PH13c', 'PH14a', 'PH14b', 'PH15a', 'PH15b',
      'PH16a', 'PH16b', 'PH17a', 'PH17b', 'PH18a', 'PH18b', 'PH22a', 'PH22b', 'PH28a', 'PH28b', 'PH3a', 'PH3b',
      'PH7a', 'PH7b', 'PH8a', 'PH8b', 'PH9a', 'PH9b', 'PHWc46', 'THEtab.4', 'THEtab.5', 'THEtab.6', 'ZA10a', 'ZA10b',
      'ZA11a', 'ZA11b', 'ZA12a', 'ZA12b', 'ZA13', 'ZA15a', 'ZA15b', 'ZA17', 'ZA18a', 'ZA18b', 'ZA19', 'ZA1a', 'ZA1b',
      'ZA21a', 'ZA21b', 'ZA22', 'ZA23', 'ZA24a', 'ZA24b', 'ZA25', 'ZA26a', 'ZA26b', 'ZA27', 'ZA28', 'ZA29', 'ZA30',
      'ZA31', 'ZA32', 'ZA33', 'ZA4a', 'ZA4b', 'ZA5a', 'ZA5b', 'ZA6a', 'ZA6b', 'ZA7a', 'ZA7b',
     ],
     'invariants.records_whose_text_moves': ['PH12a', 'PH13a', 'PH13c', 'PH9b', 'PHWc46'],
     'invariants.annotated_records': [
      'ANZb1', 'ARGZg1', 'ARKH1a', 'ARKH1b', 'ARKH2', 'ARKH3a', 'ARKH3b', 'ARKH4a', 'ARKH4b', 'ARKH5', 'ARKH6',
      'ARKH7', 'ARKHZc8', 'ARKHZf9', 'GO2r', 'GO2v', 'KH1', 'KH101', 'KH2', 'KH3', 'KH4', 'KH79', 'KH79+89', 'KH7a',
      'KH7b', 'KH88', 'KH90', 'KH92', 'KH93', 'KH94', 'KH95', 'KH96', 'KH97a', 'KH97b', 'KH99', 'KN1a', 'KN1b', 'KN2',
      'KN28a', 'KN28b', 'KN49', 'MA10a', 'MA10b', 'MA10c', 'MA10d', 'MA1a', 'MA1b', 'MA1c', 'MA2a', 'MA2b', 'MA2c',
      'MA4a', 'MA4b', 'MA6a', 'MA6b', 'MA6c', 'MA6d', 'PH12a', 'PH12b', 'PH12c', 'PH13a', 'PH13b', 'PH13c', 'PH14a',
      'PH14b', 'PH15a', 'PH15b', 'PH16a', 'PH16b', 'PH17a', 'PH17b', 'PH18a', 'PH18b', 'PH22a', 'PH22b', 'PH28a',
      'PH28b', 'PH3a', 'PH3b', 'PH7a', 'PH7b', 'PH8a', 'PH8b', 'PH9a', 'PH9b', 'PHWc46', 'THEtab.4', 'THEtab.5',
      'THEtab.6', 'ZA10a', 'ZA10b', 'ZA11a', 'ZA11b', 'ZA12a', 'ZA12b', 'ZA13', 'ZA15a', 'ZA15b', 'ZA17', 'ZA18a',
      'ZA18b', 'ZA19', 'ZA1a', 'ZA1b', 'ZA21a', 'ZA21b', 'ZA22', 'ZA23', 'ZA24a', 'ZA24b', 'ZA25', 'ZA26a', 'ZA26b',
      'ZA27', 'ZA28', 'ZA29', 'ZA30', 'ZA31', 'ZA32', 'ZA33', 'ZA4a', 'ZA4b', 'ZA5a', 'ZA5b', 'ZA6a', 'ZA6b', 'ZA7a',
      'ZA7b',
     ],
     'invariants.fields_move_as_declared': True,
     'invariants.annotations_move_as_named': True,
     'invariants.step_h.r743_rows': 606,
     'invariants.step_h.r746_rows': 606,
     'invariants.step_h.gone': [],
     'invariants.step_h.added': [],
     'invariants.step_h.changed': [['PH13c', 0, 'TE-ZU', ']TE-ZU', 'TE', ']TE']],
     'invariants.step_h.withheld': [111, 112],
     'invariants.step_h.withheld_gone': [],
     'invariants.step_h.withheld_added': [['PH13a', 1, '*328', '*328[']],
     'invariants.changelog': {
      'gained': 123,
      'lost': 1,
      'gained_by_class': {'G13': 122, 'H': 1},
      'lost_by_class': {'H': 1},
      'holds': True,
     },
     'invariants.r710_key_dropped': [],
     'carried_forward': {
      'r711': {'says_carried_forward': False, 'unborne': False},
      'r712': {'says_carried_forward': False, 'unborne': False},
      'r713': {'says_carried_forward': False, 'unborne': False},
     },
     'carried_forward_held_against_the_commit': None,
     'kept_from_the_report_on_disk': {'r727': False, 'rescore': False},
     'r711.verdict': ['CURRENT_CORPUS_RUN_FAIL', 'CURRENT_CORPUS_RUN_FAIL'],
     'r711.labels_moved': [],
     'r711.r703_diagnostic_moved': ['moved_p_or_power'],
     'r712.verdict': ['SYNOPSIS_REVISED', 'SYNOPSIS_REVISED'],
     'r712.claims_moved': {
      'C01': {
       'status': ['HOLDS', 'HOLDS'],
       'current': [
        {'C_hoisted': 0.9932, 'C_raw': 0.9927, 'entries': 934.0, 'p': 5e-05},
        {'C_hoisted': 0.9924, 'C_raw': 0.9919, 'entries': 934.0, 'p': 5e-05},
       ],
      },
      'C07': {
       'status': ['HOLDS', 'HOLDS'],
       'current': [{'C': 0.993, 'lo': 0.987, 'label': 'ROBUST'}, {'C': 0.992, 'lo': 0.986, 'label': 'ROBUST'}],
      },
      'C09': {
       'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
       'current': [{'Q': 0.11, 'label': 'FRAGILE / WIDE'}, {'Q': 0.15, 'label': 'FRAGILE / WIDE'}],
      },
      'C10': {
       'status': ['FAILS', 'FAILS'],
       'current': [
        {'types': 1237.0, 'read': 6.9, 'func': 50.6, 'opaque': 19.6},
        {'types': 1237.0, 'read': 6.7, 'func': 50.6, 'opaque': 19.6},
       ],
      },
      'C11': {
       'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
       'current': [
        {'tokens': 3591.0, 'read': 15.7, 'func': 56.4, 'opaque': 11.2},
        {'tokens': 3591.0, 'read': 15.8, 'func': 56.4, 'opaque': 11.3},
       ],
      },
      'C13': {
       'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
       'current': [{'residue': 220.0, 'residue_pct': 4.73}, {'residue': 220.0, 'residue_pct': 4.72}],
      },
      'C14': {
       'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
       'current': [
        {'ceiling_types_pct': 82.1, 'ceiling_tokens_pct': 93.1},
        {'ceiling_types_pct': 82.4, 'ceiling_tokens_pct': 93.1},
       ],
      },
      'C15': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'], 'current': [{'formula_pct': 94.3}, {'formula_pct': 94.4}]},
      'C16': {
       'status': ['FAILS', 'FAILS'],
       'current': [
        {'place_chi2': 144.4, 'time_chi2': 29.68, 'time_perm_p': 0.0371, 'label': 'weak'},
        {'place_chi2': 144.4, 'time_chi2': 34.36, 'time_perm_p': 0.0188, 'label': 'weak'},
       ],
      },
     },
     'r712.diagnostics_moved': [
      'D1_coverage_actual_denominators', 'D2_ceiling', 'D5_lexical_universe', 'D6_residue_own_core',
     ],
     'r712.other_diagnostics_equal_the_snapshots': {'D3_r520': True, 'D4_r564': True},
     'r713.moved': {},
     'r714.column.moved': ['R458', 'R489', 'R559', 'R572'],
     'r714.column.by_marks_alone': [],
     'r714.column.with_values': ['R458', 'R489', 'R559', 'R572'],
     'r714.counts': {
      'important_results_that_hold': [136, 136],
      'downgraded': [
       ['R433', 'R450', 'R458', 'R476', 'R479', 'R480', 'R525', 'R564', 'R572'],
       ['R433', 'R450', 'R458', 'R476', 'R479', 'R480', 'R525', 'R564', 'R572'],
      ],
      'corrected_rounds': [24, 24],
     },
     'r714.classification_file_moves': False,
     'r714.marks_as_before': True,
     'kuro_identical_pre_vs_current': {'r397': True, 'r459': True, 'r533': True, 'r558': True},
     'r525_moves': True,
     'r525_parser_l.c22_under_L': {'pre_r746': 'HOLDS', 'current': 'HOLDS'},
     'r525_parser_l.mark_premise_holds': True,
     'r525_parser_l.units': {
      'original': {
       'pre_r746': {'H1': 197, 'H2': 48, 'H2_hoisted': 66, 'H4': 15, 'H3': 7},
       'current': {'H1': 197, 'H2': 48, 'H2_hoisted': 66, 'H4': 15, 'H3': 7},
      },
      'L': {
       'pre_r746': {'H1': 193, 'H2': 48, 'H2_hoisted': 65, 'H4': 13, 'H3': 7},
       'current': {'H1': 193, 'H2': 48, 'H2_hoisted': 65, 'H4': 13, 'H3': 7},
      },
     },
     'r525_parser_l.inputs_moved': {
      'original': {
       'H1': {'units': [197, 197], 'pool_equal': True, 'moved': {}},
       'H2': {'units': [48, 48], 'pool_equal': True, 'moved': {}},
       'H2_hoisted': {'units': [66, 66], 'pool_equal': True, 'moved': {}},
       'H4': {'units': [15, 15], 'pool_equal': True, 'moved': {}},
       'H3': {'units': [7, 7], 'pool_equal': True, 'moved': {}},
       'grain_lead': [[79, 46, 32], [80, 46, 32]],
       'n_admin': [1454, 1454],
      },
      'L': {
       'H1': {'units': [193, 193], 'pool_equal': True, 'moved': {}},
       'H2': {'units': [48, 48], 'pool_equal': True, 'moved': {}},
       'H2_hoisted': {'units': [65, 65], 'pool_equal': True, 'moved': {}},
       'H4': {'units': [13, 13], 'pool_equal': True, 'moved': {}},
       'H3': {'units': [7, 7], 'pool_equal': True, 'moved': {}},
       'grain_lead': [[80, 46, 32], [81, 46, 32]],
       'n_admin': [1454, 1454],
      },
     },
     'sources_of_moves.r525': {'original': {'grain_lead': "PH 12 a's text"}, 'L': {'grain_lead': "PH 12 a's text"}},
     'r717_ty2': {
      'pre_r746': {'84_read': True, '82_gone': True, 'holds': True},
      'current': {'84_read': True, '82_gone': True, 'holds': True},
     },
     'r727.vs_r743_rerun.verdict_A': ['UNRELIABLE', 'UNRELIABLE'],
     'r727.vs_r743_rerun.verdict_B': ['DEGREE_NULL_UNPOWERED', 'DEGREE_NULL_UNPOWERED'],
     'r727.vs_r743_rerun.qualifiers': [['CH_LA_INTERMEDIATE'], ['CH_LA_INTERMEDIATE']],
     'r727.vs_r743_rerun.rates_moved': {'C1_deg_fire': [0.025, 0.035], 'C2_deg_fire': [0.0075, 0.0175]},
     'r727.vs_r743_rerun.repo_LA_pairs': [139, 138],
     'r727.vs_r743_rerun.census_linear_a': [
      {'words': 1335, 'damaged tokens whose lacunae cannot be aligned (dropped)': 5, 'records': 1721},
      {'words': 1331, 'damaged tokens whose lacunae cannot be aligned (dropped)': 5, 'records': 1721},
     ],
     'r727.vs_r743_rerun.linear_a_free_arms_reproduce': True,
     'r727.vs_r743_rerun.stage_c_moved': {
      'C1_LA_LA': {
       'before': {
        'draws': 400,
        'fire_present': 0.82,
        'fire_21': 0.9875,
        'deg_fire': 0.025,
        'deg_p05': 0.0425,
        'zp': {
         'min': 0.20537785879902629,
         'p05': 1.282548251147461,
         'p25': 2.1920438440553776,
         'median': 2.7027855604881585,
         'p75': 3.2423012861361213,
         'p95': 3.8794901875756618,
         'max': 4.765437515374446,
         'mean': 2.699435173161385,
        },
        'z21': {
         'min': 1.4263687707390926,
         'p05': 2.3005154249078337,
         'p25': 3.079081381906937,
         'median': 3.4752837997679205,
         'p75': 3.9249439659995757,
         'p95': 4.533968706668098,
         'max': 5.331820905138953,
         'mean': 3.4741012869587307,
        },
        'z_deg': {
         'min': -2.634336832046792,
         'p05': -1.4668003151611886,
         'p25': -0.5519127304450119,
         'median': 0.029276358561037847,
         'p75': 0.7938277933988206,
         'p95': 1.6975198280817043,
         'max': 2.4734344319907344,
         'mean': 0.1096108653193658,
        },
        'obs': {'min': 25, 'p05': 30, 'p25': 33, 'median': 35, 'p75': 38, 'p95': 41, 'max': 45, 'mean': 35.28},
        'n_present': {
         'min': 16,
         'p05': 17,
         'p25': 18,
         'median': 19,
         'p75': 19,
         'p95': 20,
         'max': 21,
         'mean': 18.5475,
        },
       },
       'after': {
        'draws': 400,
        'fire_present': 0.8225,
        'fire_21': 0.9725,
        'deg_fire': 0.035,
        'deg_p05': 0.055,
        'zp': {
         'min': -1.0047076974418923,
         'p05': 1.2867258878946108,
         'p25': 2.1815750909077583,
         'median': 2.699202340233556,
         'p75': 3.2165278819262832,
         'p95': 3.844467868452092,
         'max': 5.111256549351299,
         'mean': 2.673422249805248,
        },
        'z21': {
         'min': 0.8139701036300736,
         'p05': 2.2269024353232187,
         'p25': 2.9847224226248703,
         'median': 3.4608620638413483,
         'p75': 3.946670762813576,
         'p95': 4.531551545295129,
         'max': 5.4238539927615985,
         'mean': 3.4383355837194567,
        },
        'z_deg': {
         'min': -3.7605102671942454,
         'p05': -1.5601468506598564,
         'p25': -0.6400227677830983,
         'median': 0.03611896644522812,
         'p75': 0.6974436889712982,
         'p95': 1.8675141775186892,
         'max': 3.0061081427239085,
         'mean': 0.03257032162470312,
        },
        'obs': {'min': 22, 'p05': 29, 'p25': 33, 'median': 35, 'p75': 38, 'p95': 41, 'max': 45, 'mean': 35.0925},
        'n_present': {
         'min': 15,
         'p05': 17,
         'p25': 18,
         'median': 19,
         'p75': 19,
         'p95': 20,
         'max': 21,
         'mean': 18.5725,
        },
       },
      },
      'C2_LB_LA': {
       'before': {
        'draws': 400,
        'fire_present': 0.0425,
        'fire_21': 0.4075,
        'deg_fire': 0.0075,
        'deg_p05': 0.0225,
        'zp': {
         'min': -2.19403664612331,
         'p05': -1.1639344869142092,
         'p25': -0.20137408300710347,
         'median': 0.4096445443985625,
         'p75': 1.0468433664745174,
         'p95': 1.8625697587618582,
         'max': 3.197839072200746,
         'mean': 0.428886576338633,
        },
        'z21': {
         'min': -0.20337228064494417,
         'p05': 0.5872239558359529,
         'p25': 1.355550792093188,
         'median': 1.8036993377241743,
         'p75': 2.2937830775303376,
         'p95': 2.9477822335724526,
         'max': 3.8732834268548877,
         'mean': 1.8130938883588619,
        },
        'z_deg': {
         'min': -3.0166217850801753,
         'p05': -1.7153901120097779,
         'p25': -0.6268875794632606,
         'median': 0.06226033368197158,
         'p75': 0.7409207853793411,
         'p95': 1.422256437450147,
         'max': 2.8976856748874864,
         'mean': -0.015953860301178947,
        },
        'obs': {'min': 18, 'p05': 22, 'p25': 26, 'median': 28, 'p75': 31, 'p95': 34, 'max': 40, 'mean': 28.155},
        'n_present': {'min': 13, 'p05': 15, 'p25': 16, 'median': 16, 'p75': 17, 'p95': 18, 'max': 19, 'mean': 16.315},
       },
       'after': {
        'draws': 400,
        'fire_present': 0.0425,
        'fire_21': 0.39,
        'deg_fire': 0.0175,
        'deg_p05': 0.0225,
        'zp': {
         'min': -2.021527575328595,
         'p05': -0.9913563655822769,
         'p25': -0.20524975658714995,
         'median': 0.45271403316235953,
         'p75': 1.1455001499175568,
         'p95': 1.8993530306767525,
         'max': 2.6637338770121555,
         'mean': 0.46336863137591117,
        },
        'z21': {
         'min': -0.27154981287408275,
         'p05': 0.8056161116514895,
         'p25': 1.3778753706383302,
         'median': 1.7875062429183117,
         'p75': 2.3630581238640738,
         'p95': 2.9489152859552155,
         'max': 3.819511497397091,
         'mean': 1.8405746768279814,
        },
        'z_deg': {
         'min': -3.1241843904421365,
         'p05': -1.6160764725325578,
         'p25': -0.6415046989422226,
         'median': 0.06716200902792983,
         'p75': 0.6515319561286977,
         'p95': 1.5842625874900926,
         'max': 2.933603156595093,
         'mean': -0.003575349882561384,
        },
        'obs': {'min': 18, 'p05': 23, 'p25': 26, 'median': 28, 'p75': 31, 'p95': 34, 'max': 40, 'mean': 28.275},
        'n_present': {'min': 13, 'p05': 15, 'p25': 16, 'median': 16, 'p75': 17, 'p95': 18, 'max': 19, 'mean': 16.315},
       },
      },
     },
     'r727.path': {'summary': "PH 13's text", 'rates': "PH 13's text", 'stage_c': "PH 13's text"},
     'r727.pairs': {
      'TE-ZU': {'values': [True, True, True, True, False, False, False, False], 'steps': "PH 13's text"},
     },
     'r727.census_words_along_the_path': {
      'values': [1335, 1335, 1335, 1334, 1332, 1331, 1331, 1331],
      'steps': "PH Wc 46's text + PH 13's text + PH 12 a's text",
     },
     'rescore.gold_changed': {},
     'rescore.steps': {'v1+v3': 'unchanged', 'v1+v2': 'unchanged', 'default': 'unchanged'},
     'word_census.standard.types': [593, 592],
     'word_census.standard.tokens': [850, 849],
     'word_census.standard.types_gained': [],
     'word_census.standard.types_lost': ['*328-E'],
     'word_census.standard.tokens_moved': {'*328-E': [1, 0]},
     'word_census.r705.types': [593, 592],
     'word_census.r705.tokens': [850, 849],
     'word_census.r705.types_lost': ['*328-E'],
     'words_along_the_path': {
      'standard': {'*328-E': {'values': [1, 1, 1, 0, 0, 0, 0, 0], 'steps': "PH Wc 46's text"}},
      'r705': {'*328-E': {'values': [1, 1, 1, 0, 0, 0, 0, 0], 'steps': "PH Wc 46's text"}},
     },
     'changed_words.files': 38,
     'changed_words.files_that_differ': [
      'r711 r687', 'r711 r689', 'r711 r690', 'r711 r692', 'r711 r693', 'r711 r694', 'r711 r695', 'r711 r696',
      'r711 r697', 'r711 r698', 'r711 r699', 'r711 r701', 'r711 r704', 'r711 r705', 'r711 r706', 'r711 r707',
      'r712 r458_diachronic_axis', 'r712 r478_admin_entry_template', 'r712 r485_predictive_validation',
      'r712 r489_robustness_audit', 'r712 r520_cross_document_linkage', 'r712 r522_calendar_temporal_test',
      'r712 r525_entry_ordering_conventions', 'r712 r528_vowel_harmony_ocp', 'r712 r532_number_agreement_test',
      'r712 r538_orthographic_standardization', 'r712 r547_damage_survivorship_audit',
      'r712 r552_survivorship_corrected_economy', 'r712 r555_khania_tablet_archive', 'r712 r559_formulaicity_index',
      'r712 r565_target_815family', 'r712 r567_target_whotags', 'r712 r572_coverage_v3',
      'r713 r476_document_genre_typology',
     ],
     'changed_words.files_that_differ_in_hashes_alone': [
      'r711 r690', 'r711 r693', 'r711 r695', 'r711 r696', 'r711 r697', 'r711 r701', 'r711 r704',
     ],
     'changed_words.files_with_changed_words': [
      'r712 r458_diachronic_axis', 'r712 r485_predictive_validation', 'r712 r520_cross_document_linkage',
      'r712 r522_calendar_temporal_test', 'r712 r547_damage_survivorship_audit', 'r712 r559_formulaicity_index',
      'r713 r476_document_genre_typology',
     ],
     'changed_words.not_compared': {
      'r711 r703': "R703 does not run on the current corpus (R711's verdict CURRENT_CORPUS_RUN_FAIL is its)",
      'r712 r564_target_309family': (
       "R564's run on the current corpus ends in an error (R712's C28 stands unverified)"),
     },
     'p_values_across.compared': {
      'r711 r692': 10,
      'r711 r694': 3,
      'r711 r698': 5,
      'r711 r705': 6,
      'r711 r706': 2,
      'r712 r458_diachronic_axis': 10,
      'r712 r478_admin_entry_template': 2,
      'r712 r522_calendar_temporal_test': 4,
      'r712 r547_damage_survivorship_audit': 4,
      'r712 r552_survivorship_corrected_economy': 1,
      'r712 r559_formulaicity_index': 5,
      'r712 r565_target_815family': 11,
     },
     'p_values_across.pairs_skipped': 0,
     'p_values_across.lines': [0.05, 0.01],
     'p_values_across.grids': {'r712 r528_vowel_harmony_ocp': 2001},
     'p_values_across.unread.compared': {
      'r711 r692': 3,
      'r711 r694': 2,
      'r711 r698': 14,
      'r711 r705': 11,
      'r711 r706': 1,
      'r712 r458_diachronic_axis': 27,
      'r712 r478_admin_entry_template': 19,
      'r712 r489_robustness_audit': 44,
      'r712 r522_calendar_temporal_test': 48,
      'r712 r538_orthographic_standardization': 16,
      'r712 r547_damage_survivorship_audit': 49,
      'r712 r552_survivorship_corrected_economy': 7,
      'r712 r559_formulaicity_index': 38,
      'r712 r565_target_815family': 15,
      'r712 r567_target_whotags': 1,
     },
     'field_readers.context.readers': [
      'analysis/r458_diachronic_axis.py', 'analysis/r555_khania_tablet_archive.py',
      'analysis/r703_reading_leads_audit.py',
     ],
     'field_readers.holds': True,
     'consumers.unclassified': [],
     'consumers.classified_not_found': [],
     'translated_words_readers.n_scripts': 46,
     'translated_words_readers.read_translatedWords': {},
     'annotation_readers': {},
     'sources_of_moves.moves_at_the_rest': [],
     'r744_recount.post_hoc': True,
     'r744_recount.weight': 'none',
     'r744_recount.pins': {
      'dating': True,
      'dating_script': True,
      'r458_script': True,
      'registration': True,
      'the_pinned_layer_is_r743s': True,
     },
     'r744_recount.control': {'layer': 'pre_r746', 'differences': [], 'holds': True},
     'r744_recount.made_up_reading.record': 'PH12a',
     'r744_recount.made_up_reading.made_up_tokens': ['*741-VIR+[?]-*339', 'HIDE+[?]', '10'],
     'r744_recount.made_up_reading.the_reader_names': ['HIDE'],
     'r744_recount.sentence': (
      "R744's registered verdict, DIFFERENCE_CONFOUNDED, stands: it was reached on R743's layer, on which this "
      'count gives the registered numbers again. What the same tests read on the layers of the path and on the '
      'made-up reading is listed beside it, post hoc and without weight; no verdict is re-issued.'),
     'r744_recount.notes': [
      (
       "the margin 'named tokens written with a lost element': R744's registered reader counts there a commodity "
       "token whose label holds a '['. In the early stratum it counts 10 tokens on R743's layer and 11 on the new "
       "one; in 7 and 8 of them every '[' stands in '+[?]', where the bracket is part of the site's name of the "
       'sign and marks no break in the token. Of the documents of the records whose text step G13 edits, the '
       'labels so counted move in: PH 12 (VIR+[?]-*339-HIDE+[?] -> VIR+[?] HIDE+[?]); PH 13 (HIDE+[?]-*328 -> '
       'HIDE+[?]). Said here and not mended: the registered script is pinned.'),
      (
       "the sites: R744's documents have the site of the pinned dating table's column, and the recount groups by "
       "it as the registered script does. On R743's layer the column is the field site in every row; on the new "
       'layer the column is not the field site in 10 rows (Arkhalkhori -> Arkhanes: ARKH1a, ARKH1b, ARKH2, '
       'ARKH3a, ARKH3b, ARKH4a, ARKH4b, ARKH5, ARKH6, ARKH7). In the margins by site a row stands under the '
       "table's value. The table is pinned and stays."),
      (
       "the margin 'by the layer's field alone': R744's script takes the early records by the table's column "
       "layer_context, which is the field context as R743's layer has it: 11 records with 2 commodity tokens on "
       "R743's layer, and by the same column 11 with 2 on the new one. By the field context of the layer itself "
       "the early records of the table are 11 with 2 commodity tokens on R743's layer and 57 with 20 on the new "
       'one: step G13 writes periods of the table into the field.'),
     ],
     'r745_residue_recount.post_hoc': True,
     'r745_residue_recount.weight': 'none',
     'r745_residue_recount.line': 5.0,
     'r745_residue_recount.registered': {
      'report': 'reports/r745/synopsis_on_computed_quantities.json',
      'layer_sha256': '2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208',
      'verdict': 'SYNOPSIS_REVISED',
      'status': 'TURNS_ON_NOTATION',
      'legacy_status': 'FAILS',
      'notation_status': 'HOLDS_MOVED',
      'criterion': 'residue_pct < 5',
      'c13': {
       'q': {'residue': 171.0, 'residue_pct': 3.7295528898582333},
       'notation_words': 71,
       'everything_written': 4585,
       'numerator_only_pct': 3.672680412371134,
       'legacy_by_the_capture': {'residue': 242, 'everything_written': 4656, 'core_tokens': 250, 'oo_moved': 8},
      },
     },
     'r745_residue_recount.control': {'layer': 'pre_r746', 'holds': True},
     'r745_residue_recount.layers': {
      'pre_r746': {
       'words_set_aside': 71,
       'residue': 171,
       'everything_written': 4585,
       'residue_pct': 3.7295528898582333,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 250,
        'moved_by_r572': 8,
        'residue': 242,
        'everything_written': 4656,
        'residue_pct': 5.197594501718213,
        'under_the_line': False,
       },
      },
      'contexts': {
       'words_set_aside': 71,
       'residue': 171,
       'everything_written': 4585,
       'residue_pct': 3.7295528898582333,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 250,
        'moved_by_r572': 8,
        'residue': 242,
        'everything_written': 4656,
        'residue_pct': 5.197594501718213,
        'under_the_line': False,
       },
      },
      'sites': {
       'words_set_aside': 71,
       'residue': 171,
       'everything_written': 4585,
       'residue_pct': 3.7295528898582333,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 250,
        'moved_by_r572': 8,
        'residue': 242,
        'everything_written': 4656,
        'residue_pct': 5.197594501718213,
        'under_the_line': False,
       },
      },
      'ph_wc_46_text': {
       'words_set_aside': 71,
       'residue': 171,
       'everything_written': 4585,
       'residue_pct': 3.7295528898582333,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 250,
        'moved_by_r572': 8,
        'residue': 242,
        'everything_written': 4656,
        'residue_pct': 5.197594501718213,
        'under_the_line': False,
       },
      },
      'ph_13_text': {
       'words_set_aside': 71,
       'residue': 167,
       'everything_written': 4587,
       'residue_pct': 3.6407237846086766,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 246,
        'moved_by_r572': 8,
        'residue': 238,
        'everything_written': 4658,
        'residue_pct': 5.109489051094891,
        'under_the_line': False,
       },
      },
      'ph_12_a_text': {
       'words_set_aside': 71,
       'residue': 168,
       'everything_written': 4589,
       'residue_pct': 3.660928306820658,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 247,
        'moved_by_r572': 8,
        'residue': 239,
        'everything_written': 4660,
        'residue_pct': 5.128755364806867,
        'under_the_line': False,
       },
      },
      'ph_9_b_text': {
       'words_set_aside': 71,
       'residue': 168,
       'everything_written': 4590,
       'residue_pct': 3.6601307189542482,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 247,
        'moved_by_r572': 8,
        'residue': 239,
        'everything_written': 4661,
        'residue_pct': 5.127655009654581,
        'under_the_line': False,
       },
      },
      'current': {
       'words_set_aside': 71,
       'residue': 168,
       'everything_written': 4590,
       'residue_pct': 3.6601307189542482,
       'under_the_line': True,
       'set_aside_from_the_legacy_residue': 71,
       'legacy': {
        'core_tokens': 247,
        'moved_by_r572': 8,
        'residue': 239,
        'everything_written': 4661,
        'residue_pct': 5.127655009654581,
        'under_the_line': False,
       },
      },
     },
     'r745_residue_recount.steps': {
      'the contexts': {'leave_the_core': {}, 'enter_the_core': {}, 'stay_with_another_token': {}},
      'the sites': {'leave_the_core': {}, 'enter_the_core': {}, 'stay_with_another_token': {}},
      "PH Wc 46's text": {
       'leave_the_core': {},
       'enter_the_core': {},
       'stay_with_another_token': {'PHWc46 #0': ['*328-E', '*328']},
      },
      "PH 13's text": {
       'leave_the_core': {'HT66 #0': 'ZU', 'HT97a #31': 'ZU', 'PHWc46 #0': '*328', 'PHZb<47> #0': '*328'},
       'enter_the_core': {},
       'stay_with_another_token': {},
      },
      "PH 12 a's text": {'leave_the_core': {}, 'enter_the_core': {'PH12a #1': '*339'}, 'stay_with_another_token': {}},
      "PH 9 b's text": {'leave_the_core': {}, 'enter_the_core': {}, 'stay_with_another_token': {}},
      'the rest': {'leave_the_core': {}, 'enter_the_core': {}, 'stay_with_another_token': {}},
     },
     'r745_residue_recount.along_the_path': {
      'the words set aside': {'values': [71, 71, 71, 71, 71, 71, 71, 71], 'steps': 'unchanged'},
      'the residue without them': {
       'values': [171, 171, 171, 171, 167, 168, 168, 168],
       'steps': "PH 13's text + PH 12 a's text",
      },
      'everything written without them': {
       'values': [4585, 4585, 4585, 4585, 4587, 4589, 4590, 4590],
       'steps': "PH 13's text + PH 12 a's text + PH 9 b's text",
      },
      "the legacy reader's core": {
       'values': [250, 250, 250, 250, 246, 247, 247, 247],
       'steps': "PH 13's text + PH 12 a's text",
      },
      "the legacy reader's residue": {
       'values': [242, 242, 242, 242, 238, 239, 239, 239],
       'steps': "PH 13's text + PH 12 a's text",
      },
      'everything written': {
       'values': [4656, 4656, 4656, 4656, 4658, 4660, 4661, 4661],
       'steps': "PH 13's text + PH 12 a's text + PH 9 b's text",
      },
      'under the line (without the words, the legacy reader)': {
       'values': [
        [True, False],
        [True, False],
        [True, False],
        [True, False],
        [True, False],
        [True, False],
        [True, False],
        [True, False],
       ],
       'steps': 'unchanged',
      },
     },
     'r745_residue_recount.sentence': (
      "R745's registered verdict, SYNOPSIS_REVISED, and its status of C13, TURNS_ON_NOTATION, stand: they were "
      "reached on R743's layer, on which this count gives the registered numbers again. What the same reading "
      'gives on the layers of the path is listed beside them, post hoc and without weight; no status is re-issued.'),
     'r745_residue_recount.words_set_aside': {
      'rule': "R742's is_notation_word(): a '[?]' in the token, no '+', no damage by R547's rule",
      'on_the_control': {
       'ARKH4a #12': 'DE-SU-[?]-*47-TE',
       'ARKH4a #15': 'PI-TI-NE-A-[?]',
       'ARKH4a #9': 'A-[?]-[?]-JU',
       'DRAZg1 #0': 'DA-DU-*301-[?]-[?]',
       'HT106 #13': 'DA-[?]',
       'HT108 #15': '[?]-RA₂-TI',
       'HT115b #23': 'A-I-[?]-[?]',
       'HT11a #0': 'A-RU-RA-[?]',
       'HT122a #10': 'PA-[?]-[?]',
       'HT126a #5': 'A-NA-[?]',
       'HT128b #7': 'RU-[?]-[?]',
       'HT29 #15': '[?]-KI-TA',
       'HT31 #0': '[?]-TI-SA',
       'HT37 #27': '[?]-QE',
       'HT45b #23': 'PA-[?]-A',
       'HT49a #13': 'SU-[?]',
       'HT62+73 #0': '[?]-[?]-SA-RA',
       'HT62+73 #16': '*28B-TI-[?]',
       'HT62+73 #6': '[?]-NA',
       'HT68 #0': '[?]-JU',
       'HT6b #7': 'MA-RI-[?]-I',
       'HT87 #20': 'A-RA-[?]-A-TU',
       'HT93a #38': 'O-TI-[?]',
       'HT94b #24': 'RA-[?]-DE-ME-TE',
       'HT94b #27': '*21F-TU-[?]',
       'HT97a #37': 'DE-[?]',
       'HT9b #3': 'WA-JA-PI-[?]',
       'HTZb158a #0': '[?]-TU-SE-SU-KI',
       'IOZa11 #4': 'I-NA-I-DA-[?]',
       'IOZa12 #0': '[?]-[?]',
       'IOZa2 #15': 'I-DA-[?]',
       'KAMZb1 #1': '[?]-[?]-[?]',
       'KANZa1 #0': 'A-[?]-I',
       'KH11 #0': 'A-DU-[?]-ZA',
       'KH50 #8': 'QE-[?]',
       'KH7a #34': 'KU-[?]-KO-E',
       'KNZa10 #5': 'DA-WA-[?]-DU-WA-TO',
       'KNZa18 #0': '[?]-[?]-JA',
       'KNZa18 #2': '[?]-[?]-[?]-JA',
       'KNZc6 #7': 'JU-KU-NA-PA-KU-NU-U-[?]-I-ZU',
       'KNZc7 #9': 'WI-PI-[?]',
       'KNZe44 #0': 'I-[?]-WA-JA',
       'MI2 #6': '[?]-[?]',
       'PE2 #5': 'RU-PI-[?]-*305-MI',
       'PEZg6 #0': 'I-NA-[?]-TE',
       'PH1b #0': '[?]-NA',
       'PHZb48 #0': 'QA-*305-[?]',
       'PK1 #0': 'SI-[?]-NE-TI',
       'PKZa11 #16': 'SI-RU-[?]',
       'PKZa11 #2': 'A-DI-KI-TE-TE-[?]-[?]-RE',
       'PKZa12 #9': 'U-NA-RU-KA-[?]-JA-SI',
       'PLZf1 #12': '[?]-I-[?]',
       'PRZa1 #0': 'TA-NA-SU-TE-[?]-KE',
       'PYRWc4 #0': 'TI-[?]-I-SI',
       'SIZg1 #0': 'A-[?]-DA-*118',
       'SYZa1 #4': 'JA-[?]',
       'SYZa12 #1': 'A-[?]',
       'SYZa8 #2': 'JA-JA-[?]-[?]-[?]',
       'THEZb13 #3': 'KA-A-SI-[?]-[?]-TE',
       'TY2 #0': '[?]-*34-PU-PI',
       'TY2 #28': 'DA-[?]-JU',
       'TY2 #32': '[?]-RU-KA',
       'TY2 #36': 'RI-[?]-WA-JU',
       'TY2 #7': '[?]-KI-PU',
       'TY3a #23': 'A-DU-[?]-[?]',
       'ZA22 #9': 'RA-[?]',
       'ZA4a #18': '[?]-TU-ME-SE',
       'ZA6a #33': 'I-SE-[?]',
       'ZA9 #15': 'A-TA-NA-[?]',
       'ZA9 #19': '[?]-MA-JU',
       'ZAWc2 #0': 'A-TI-KA-A-DU-KO-[?]',
      },
      'steps': {
       'the contexts': {'leave': {}, 'enter': {}, 'another_token': {}},
       'the sites': {'leave': {}, 'enter': {}, 'another_token': {}},
       "PH Wc 46's text": {'leave': {}, 'enter': {}, 'another_token': {}},
       "PH 13's text": {'leave': {}, 'enter': {}, 'another_token': {}},
       "PH 12 a's text": {'leave': {}, 'enter': {}, 'another_token': {}},
       "PH 9 b's text": {'leave': {}, 'enter': {}, 'another_token': {}},
       'the rest': {'leave': {}, 'enter': {}, 'another_token': {}},
      },
      'the_same_slots_on_every_layer': True,
      'all_in_the_legacy_residue_on_every_layer': True,
     },
     'lines_at_the_rest': {
      'compared': 42,
      'equal': [
       'kuro r397', 'kuro r459', 'kuro r533', 'kuro r558', 'r711 r687', 'r711 r689', 'r711 r690', 'r711 r692',
       'r711 r693', 'r711 r694', 'r711 r695', 'r711 r696', 'r711 r697', 'r711 r698', 'r711 r699', 'r711 r701',
       'r711 r704', 'r711 r705', 'r711 r706', 'r711 r707', 'r712 r458_diachronic_axis',
       'r712 r478_admin_entry_template', 'r712 r485_predictive_validation', 'r712 r489_robustness_audit',
       'r712 r507_fraction_value_tests', 'r712 r520_cross_document_linkage', 'r712 r522_calendar_temporal_test',
       'r712 r525_entry_ordering_conventions', 'r712 r527_arithmetic_error_typology', 'r712 r528_vowel_harmony_ocp',
       'r712 r532_number_agreement_test', 'r712 r538_orthographic_standardization',
       'r712 r547_damage_survivorship_audit', 'r712 r552_survivorship_corrected_economy',
       'r712 r558_kiro_debtor_prosopography', 'r712 r559_formulaicity_index', 'r712 r565_target_815family',
       'r712 r567_target_whotags', 'r712 r572_coverage_v3', 'r713 r476_document_genre_typology',
       'r713 r479_livestock_gender_subsystem',
      ],
      'differ': {
       'r712 r555_khania_tablet_archive': [
        {
         'what': (
          "R555's census of the keys of the records, which names none of them: the count for the key 'r710' is "
          'the number of records that carry an annotation'),
         'last_path_layer': (
          'record fields (census): context:1721, facsimileImages:1721, findspot:1721, imageRights:1721, '
          'imageRightsURL:1721, images:1721, name:1721, names:1721, parsedInscription:1721, r710:533, '
          'scribe:1721, site:1721, support:1721, transcription:1721, translatedWords:1721, '
          'transliteratedWords:1721, words:1721'),
         'new_layer': (
          'record fields (census): context:1721, facsimileImages:1721, findspot:1721, imageRights:1721, '
          'imageRightsURL:1721, images:1721, name:1721, names:1721, parsedInscription:1721, r710:557, '
          'scribe:1721, site:1721, support:1721, transcription:1721, translatedWords:1721, '
          'transliteratedWords:1721, words:1721'),
         'numbers': [533, 557],
        },
       ],
      },
      'annotated_records': [533, 557],
      'not_compared': {
       'r711 r703': "R703 does not run on the current corpus (R711's verdict CURRENT_CORPUS_RUN_FAIL is its)",
       'r712 r564_target_309family': (
        "R564's run on the current corpus ends in an error (R712's C28 stands unverified)"),
      },
     },
     'r712.diagnostics.pre_r746.D1_coverage_actual_denominators': {
      'types': {'read': 85, 'function': 626, 'opaque': 243, 'total': 954, 'shares_pct': [8.9, 65.6, 25.5]},
      'tokens': {'read': 564, 'function': 2025, 'opaque': 402, 'total': 2991, 'shares_pct': [18.9, 67.7, 13.4]},
     },
     'r712.diagnostics.current.D1_coverage_actual_denominators': {
      'types': {'read': 83, 'function': 626, 'opaque': 242, 'total': 951, 'shares_pct': [8.7, 65.8, 25.4]},
      'tokens': {'read': 566, 'function': 2024, 'opaque': 405, 'total': 2995, 'shares_pct': [18.9, 67.6, 13.5]},
     },
     'r712.diagnostics.pre_r746.D2_ceiling': {
      'ceiling_types_claimed': 1016,
      'current_type_universe': 954,
      'valid': False,
     },
     'r712.diagnostics.current.D2_ceiling': {
      'ceiling_types_claimed': 1019,
      'current_type_universe': 951,
      'valid': False,
     },
     'r712.diagnostics.pre_r746.D5_lexical_universe': {
      'lexical_tokens': 2991,
      'types': 954,
      'numerals': 1665,
      'damaged_lexical_dropped': 625,
     },
     'r712.diagnostics.current.D5_lexical_universe': {
      'lexical_tokens': 2995,
      'types': 951,
      'numerals': 1666,
      'damaged_lexical_dropped': 625,
     },
     'r712.diagnostics.pre_r746.D6_residue_own_core': {
      'core_tokens': 250,
      'core_types': 222,
      'core_tokens_r559': 250,
      'oo_moved': 8,
      'everything_written': 4656,
      'residue': 242,
      'residue_pct': 5.2,
      'criterion_met': False,
      'printed_residue': 220,
      'printed_pct': 4.73,
     },
     'r712.diagnostics.current.D6_residue_own_core': {
      'core_tokens': 247,
      'core_types': 219,
      'core_tokens_r559': 247,
      'oo_moved': 8,
      'everything_written': 4661,
      'residue': 239,
      'residue_pct': 5.13,
      'criterion_met': False,
      'printed_residue': 220,
      'printed_pct': 4.72,
     },
     'r711.numbers_moved.r692.n_moved': [20, 21],
     'r711.numbers_moved.r694.n_moved': [4, 4],
     'r711.numbers_moved.r698.n_moved': [5, 5],
     'r711.numbers_moved.r705.n_moved': [7, 7],
     'r711.numbers_moved.r706.n_moved': [5, 5],
     'r744_recount.along_the_path.the early documents with a token': {
      'values': [10, 10, 10, 10, 10, 10, 11, 11],
      'steps': "PH 9 b's text",
     },
     'r744_recount.along_the_path.the early tokens': {
      'values': [19, 19, 19, 19, 19, 20, 21, 21],
      'steps': "PH 12 a's text + PH 9 b's text",
     },
     'r744_recount.along_the_path.the late tokens': {
      'values': [471, 471, 471, 471, 471, 471, 471, 471],
      'steps': 'unchanged',
     },
     'r744_recount.along_the_path.the early mix': {
      'values': [
       {'HIDE': 14, 'VIR': 2, 'FIC': 1, 'GRA': 1, 'VIN': 1},
       {'HIDE': 14, 'VIR': 2, 'FIC': 1, 'GRA': 1, 'VIN': 1},
       {'HIDE': 14, 'VIR': 2, 'FIC': 1, 'GRA': 1, 'VIN': 1},
       {'HIDE': 14, 'VIR': 2, 'FIC': 1, 'GRA': 1, 'VIN': 1},
       {'HIDE': 14, 'VIR': 2, 'FIC': 1, 'GRA': 1, 'VIN': 1},
       {'HIDE': 15, 'VIR': 2, 'FIC': 1, 'GRA': 1, 'VIN': 1},
       {'HIDE': 15, 'VIN': 2, 'VIR': 2, 'FIC': 1, 'GRA': 1},
       {'HIDE': 15, 'VIN': 2, 'VIR': 2, 'FIC': 1, 'GRA': 1},
      ],
      'steps': "PH 12 a's text + PH 9 b's text",
     },
     "r744_recount.along_the_path.the reader's reach.steps": "PH 13's text + PH 12 a's text + PH 9 b's text",
     'r744_recount.along_the_path.the statistic of the whole stratum': {
      'values': [
       115.45816591927527, 115.45816591927527, 115.45816591927527, 115.45816591927527, 115.45816591927527,
       123.1823822650051, 117.28395371124674, 117.28395371124674,
      ],
      'steps': "PH 12 a's text + PH 9 b's text",
     },
     'r744_recount.along_the_path.the exact p of the whole stratum': {
      'values': [
       1.8607166142388448e-06, 1.8607166142388448e-06, 1.8607166142388448e-06, 1.8607166142388448e-06,
       1.8607166142388448e-06, 1.1206446839580241e-07, 1.1339680747642567e-07, 1.1339680747642567e-07,
      ],
      'steps': "PH 12 a's text + PH 9 b's text",
     },
     'r744_recount.along_the_path.the leave-outs.steps': "PH 9 b's text",
     'r744_recount.along_the_path.the weakest leave-out': {
      'values': [
       ['without find spot Malia, Palace room III 8', 0.02148865734555794],
       ['without find spot Malia, Palace room III 8', 0.02148865734555794],
       ['without find spot Malia, Palace room III 8', 0.02148865734555794],
       ['without find spot Malia, Palace room III 8', 0.02148865734555794],
       ['without find spot Malia, Palace room III 8', 0.02148865734555794],
       ['without find spot Malia, Palace room III 8', 0.013696426475816937],
       ['without find spot Malia, Palace room III 8', 0.004972629792218333],
       ['without find spot Malia, Palace room III 8', 0.004972629792218333],
      ],
      'steps': "PH 12 a's text + PH 9 b's text",
     },
     'r744_recount.along_the_path.the call and its standing with each leave-out': {
      'values': [
       ['DIFFERENT', True],
       ['DIFFERENT', True],
       ['DIFFERENT', True],
       ['DIFFERENT', True],
       ['DIFFERENT', True],
       ['DIFFERENT', True],
       ['DIFFERENT', True],
       ['DIFFERENT', True],
      ],
      'steps': 'unchanged',
     },
     "r744_recount.along_the_path.the early tokens that R744's margin counts as written with a lost element": {
      'values': [10, 10, 10, 10, 10, 11, 11, 11],
      'steps': "PH 12 a's text",
     },
     "r744_recount.along_the_path.the rows whose site in the table is not the field's": {
      'values': [0, 0, 10, 10, 10, 10, 10, 10],
      'steps': 'the sites',
     },
     'r744_recount.along_the_path.the early records by the field of the layer itself, and their commodity tokens': {
      'values': [[11, 2], [57, 18], [57, 18], [57, 18], [57, 18], [57, 19], [57, 20], [57, 20]],
      'steps': "the contexts + PH 12 a's text + PH 9 b's text",
     },
     'r744_recount.readings.pre_r746.whole': {
      'chi2': 115.45816591927527,
      'p': 1.8607166142388448e-06,
      'at_or_above': 18010534,
      'arrangements': 9679353568500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.pre_r746.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 11.747639849810504,
      'p': 0.02148865734555794,
      'at_or_above': 452165896,
      'arrangements': 21042072975,
      'early_documents': 8,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.pre_r746.robust': True,
     'r744_recount.readings.pre_r746.turned_by': [],
     'r744_recount.readings.pre_r746.leave_outs_against_the_registered': {
      'here': 12,
      'registered': 12,
      'here_and_not_registered': [],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {},
     },
     'r744_recount.readings.pre_r746.tests_counted_on_this_layer': True,
     'r744_recount.readings.pre_r746.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR'], 'size_bin': [1, 1]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': [], 'size_bin': None},
     },
     'r744_recount.readings.pre_r746.signature_sha256': (
      '7ba9320d0cb455a789a455eda8b19ac166c466b3efa0aae0517ec62f58592668'),
     'r744_recount.readings.contexts.whole': {
      'chi2': 115.45816591927527,
      'p': 1.8607166142388448e-06,
      'at_or_above': 18010534,
      'arrangements': 9679353568500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.contexts.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 11.747639849810504,
      'p': 0.02148865734555794,
      'at_or_above': 452165896,
      'arrangements': 21042072975,
      'early_documents': 8,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.contexts.robust': True,
     'r744_recount.readings.contexts.turned_by': [],
     'r744_recount.readings.contexts.leave_outs_against_the_registered': {
      'here': 12,
      'registered': 12,
      'here_and_not_registered': [],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {},
     },
     'r744_recount.readings.contexts.tests_counted_on_this_layer': False,
     'r744_recount.readings.contexts.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR'], 'size_bin': [1, 1]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': [], 'size_bin': None},
     },
     'r744_recount.readings.contexts.signature_sha256': (
      '7ba9320d0cb455a789a455eda8b19ac166c466b3efa0aae0517ec62f58592668'),
     'r744_recount.readings.sites.whole': {
      'chi2': 115.45816591927527,
      'p': 1.8607166142388448e-06,
      'at_or_above': 18010534,
      'arrangements': 9679353568500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.sites.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 11.747639849810504,
      'p': 0.02148865734555794,
      'at_or_above': 452165896,
      'arrangements': 21042072975,
      'early_documents': 8,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.sites.robust': True,
     'r744_recount.readings.sites.turned_by': [],
     'r744_recount.readings.sites.leave_outs_against_the_registered': {
      'here': 12,
      'registered': 12,
      'here_and_not_registered': [],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {},
     },
     'r744_recount.readings.sites.tests_counted_on_this_layer': False,
     'r744_recount.readings.sites.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR'], 'size_bin': [1, 1]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': [], 'size_bin': None},
     },
     'r744_recount.readings.sites.signature_sha256': (
      '7ba9320d0cb455a789a455eda8b19ac166c466b3efa0aae0517ec62f58592668'),
     'r744_recount.readings.ph_wc_46_text.whole': {
      'chi2': 115.45816591927527,
      'p': 1.8607166142388448e-06,
      'at_or_above': 18010534,
      'arrangements': 9679353568500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_wc_46_text.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 11.747639849810504,
      'p': 0.02148865734555794,
      'at_or_above': 452165896,
      'arrangements': 21042072975,
      'early_documents': 8,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_wc_46_text.robust': True,
     'r744_recount.readings.ph_wc_46_text.turned_by': [],
     'r744_recount.readings.ph_wc_46_text.leave_outs_against_the_registered': {
      'here': 12,
      'registered': 12,
      'here_and_not_registered': [],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {},
     },
     'r744_recount.readings.ph_wc_46_text.tests_counted_on_this_layer': False,
     'r744_recount.readings.ph_wc_46_text.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR'], 'size_bin': [1, 1]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': [], 'size_bin': None},
     },
     'r744_recount.readings.ph_wc_46_text.signature_sha256': (
      '7ba9320d0cb455a789a455eda8b19ac166c466b3efa0aae0517ec62f58592668'),
     'r744_recount.readings.ph_13_text.whole': {
      'chi2': 115.45816591927527,
      'p': 1.8607166142388448e-06,
      'at_or_above': 18010534,
      'arrangements': 9679353568500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_13_text.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 11.747639849810504,
      'p': 0.02148865734555794,
      'at_or_above': 452165896,
      'arrangements': 21042072975,
      'early_documents': 8,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_13_text.robust': True,
     'r744_recount.readings.ph_13_text.turned_by': [],
     'r744_recount.readings.ph_13_text.leave_outs_against_the_registered': {
      'here': 12,
      'registered': 12,
      'here_and_not_registered': [],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {},
     },
     'r744_recount.readings.ph_13_text.tests_counted_on_this_layer': False,
     'r744_recount.readings.ph_13_text.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR'], 'size_bin': [1, 1]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': [], 'size_bin': None},
     },
     'r744_recount.readings.ph_13_text.signature_sha256': (
      '7ba9320d0cb455a789a455eda8b19ac166c466b3efa0aae0517ec62f58592668'),
     'r744_recount.readings.ph_12_a_text.whole': {
      'chi2': 123.1823822650051,
      'p': 1.1206446839580241e-07,
      'at_or_above': 3268222,
      'arrangements': 29163766596000,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_12_a_text.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 14.327297982795075,
      'p': 0.013696426475816937,
      'at_or_above': 868346489,
      'arrangements': 63399492600,
      'early_documents': 8,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_12_a_text.robust': True,
     'r744_recount.readings.ph_12_a_text.turned_by': [],
     'r744_recount.readings.ph_12_a_text.leave_outs_against_the_registered': {
      'here': 12,
      'registered': 12,
      'here_and_not_registered': [],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {
       'without document PH 12': {'registered': [1, 1], 'here': [1, 2]},
       'without find spot Phaistos, Vano 25': {'registered': [6, 6], 'here': [6, 7]},
      },
     },
     'r744_recount.readings.ph_12_a_text.tests_counted_on_this_layer': True,
     'r744_recount.readings.ph_12_a_text.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR', 'HIDE'], 'size_bin': [2, 2]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': [], 'size_bin': None},
     },
     'r744_recount.readings.ph_12_a_text.signature_sha256': (
      '32327ec9bd5c394b7dc73a763b53946796604c70f8f12c28314be19992235a03'),
     'r744_recount.readings.ph_9_b_text.whole': {
      'chi2': 117.28395371124674,
      'p': 1.1339680747642567e-07,
      'at_or_above': 31830626,
      'arrangements': 280701253486500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_9_b_text.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 19.537921085169966,
      'p': 0.004972629792218333,
      'at_or_above': 3034398730,
      'arrangements': 610220116275,
      'early_documents': 9,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.ph_9_b_text.robust': True,
     'r744_recount.readings.ph_9_b_text.turned_by': [],
     'r744_recount.readings.ph_9_b_text.leave_outs_against_the_registered': {
      'here': 13,
      'registered': 12,
      'here_and_not_registered': ['without document PH 9'],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {
       'without document PH 12': {'registered': [1, 1], 'here': [1, 2]},
       'without find spot Phaistos, Vano 25': {'registered': [6, 6], 'here': [7, 8]},
      },
     },
     'r744_recount.readings.ph_9_b_text.tests_counted_on_this_layer': True,
     'r744_recount.readings.ph_9_b_text.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR', 'HIDE'], 'size_bin': [2, 2]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIN'], 'size_bin': [1, 1]},
     },
     'r744_recount.readings.ph_9_b_text.signature_sha256': (
      'c0687780e4eff956cdb2d8c77a4d41122f234a4638362f3bcb0870694311d3e3'),
     'r744_recount.readings.current.whole': {
      'chi2': 117.28395371124674,
      'p': 1.1339680747642567e-07,
      'at_or_above': 31830626,
      'arrangements': 280701253486500,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.current.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 19.537921085169966,
      'p': 0.004972629792218333,
      'at_or_above': 3034398730,
      'arrangements': 610220116275,
      'early_documents': 9,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.current.robust': True,
     'r744_recount.readings.current.turned_by': [],
     'r744_recount.readings.current.leave_outs_against_the_registered': {
      'here': 13,
      'registered': 12,
      'here_and_not_registered': ['without document PH 9'],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {
       'without document PH 12': {'registered': [1, 1], 'here': [1, 2]},
       'without find spot Phaistos, Vano 25': {'registered': [6, 6], 'here': [7, 8]},
      },
     },
     'r744_recount.readings.current.tests_counted_on_this_layer': False,
     'r744_recount.readings.current.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIR', 'HIDE'], 'size_bin': [2, 2]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIN'], 'size_bin': [1, 1]},
     },
     'r744_recount.readings.current.signature_sha256': (
      'c0687780e4eff956cdb2d8c77a4d41122f234a4638362f3bcb0870694311d3e3'),
     'r744_recount.readings.gorila_tabular_copy.whole': {
      'chi2': 122.92521559318646,
      'p': 3.46976246446924e-07,
      'at_or_above': 29107050,
      'arrangements': 83887730927000,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.gorila_tabular_copy.weakest_leave_out': {
      'test': 'without find spot Malia, Palace room III 8',
      'kind': 'find spot',
      'left_out': 'Malia, Palace room III 8',
      'documents': 2,
      'tokens': 11,
      'chi2': 14.327297982795075,
      'p': 0.007822960805687737,
      'at_or_above': 1426631372,
      'arrangements': 182364632450,
      'early_documents': 9,
      'late_documents': 154,
      'call': 'DIFFERENT',
     },
     'r744_recount.readings.gorila_tabular_copy.robust': True,
     'r744_recount.readings.gorila_tabular_copy.turned_by': [],
     'r744_recount.readings.gorila_tabular_copy.leave_outs_against_the_registered': {
      'here': 13,
      'registered': 12,
      'here_and_not_registered': ['without document PH 9'],
      'registered_and_not_here': [],
      'with_other_documents_or_tokens': {
       'without find spot Phaistos, Vano 25': {'registered': [6, 6], 'here': [7, 7]},
      },
     },
     'r744_recount.readings.gorila_tabular_copy.tests_counted_on_this_layer': True,
     'r744_recount.readings.gorila_tabular_copy.documents_of_the_round': {
      'PH 12': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 13': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['HIDE'], 'size_bin': [1, 1]},
      'PH 9': {'stratum': 'EARLY', 'spot': 'Phaistos, Vano 25', 'tokens': ['VIN'], 'size_bin': [1, 1]},
     },
     'r744_recount.readings.gorila_tabular_copy.signature_sha256': (
      'f7c0daffd7327b84b1d05559246949bcadf3db13e4eaf29691352215a6b4c733'),
    }
)
# The p-values across a line that the chain's report holds: {file: [[before, after, the steps of the path or None]]}
PINS_P_ACROSS: dict = (
    {'r711 r692': [[0.017491254372813594, 0.00849575212393803, None]]}
)
# What the documents state of the moves and no other test computes, each read from the report by derived() below:
# the steps at which every followed value moves, the lines of the changed words, the lines at another place, the
# p-values printed on a line and those across a line by the source's fractions, and the numbers that the pattern
# does not read (those across a line, how many were compared, those printed on a line). Copies of the report, like
# the rest.
PINS_DERIVED: dict = (
    {
     "steps of R711's rounds": {
      'r692': {
       'labels': 'unchanged',
       'n_moved': "PH Wc 46's text",
       'values/.q3q4q6_la.entropy.p_greater': "PH Wc 46's text",
       'values/.q3q4q6_la.entropy.p_less': "PH Wc 46's text",
       'values/.q3q4q6_la.final_restricted.p_greater': "PH Wc 46's text",
       'values/.q3q4q6_la.final_restricted.p_less': "PH Wc 46's text",
       'values/.q3q4q6_la.identical_adjacent.p_greater': "PH Wc 46's text",
       'values/.q3q4q6_la.identical_adjacent.p_less': "PH Wc 46's text",
       'values/.q3q4q6_la.initial_restricted.p_greater': "PH Wc 46's text",
       'values/.q3q4q6_la.initial_restricted.p_less': "PH Wc 46's text",
       'values/.q3q4q6_la.same_onset_diff_vowel.p_greater': "PH Wc 46's text",
       'values/.q3q4q6_la.same_onset_diff_vowel.p_less': "PH Wc 46's text",
      },
      'r694': {
       'labels': 'unchanged',
       'n_moved': 'unchanged',
       'values/.final_restricted.p_less': "PH Wc 46's text",
       'values/.initial_restricted.p_greater': "PH Wc 46's text",
       'values/.initial_restricted.p_less': "PH Wc 46's text",
      },
      'r698': {
       'labels': 'unchanged',
       'n_moved': 'unchanged',
       'values/.results.non_final.p_same_document_greater': "PH Wc 46's text",
       'values/.results.non_final.p_same_document_less': "PH Wc 46's text",
       'values/.results.other_final.p_same_document_greater': "PH Wc 46's text",
       'values/.results.other_final.p_same_document_less': "PH Wc 46's text",
       'values/.results.vowel_alternant_final.p_same_document_less': "PH Wc 46's text",
      },
      'r705': {
       'labels': 'unchanged',
       'n_moved': 'unchanged',
       'values/.power.power': "PH Wc 46's text",
       'values/.results.LA.S1.p_left': "PH Wc 46's text",
       'values/.results.LA.S1.p_right': "PH Wc 46's text",
       'values/.results.LA.S2.p_left': "PH Wc 46's text",
       'values/.results.LA.S2.p_right': "PH Wc 46's text",
       'values/.results.LA.primary.p_left': "PH Wc 46's text",
       'values/.results.LA.primary.p_right': "PH Wc 46's text",
      },
      'r706': {
       'labels': 'unchanged',
       'n_moved': 'unchanged',
       'values/.d2_entropy.LA non-entry types.p_greater': "PH Wc 46's text",
       'values/.d2_entropy.LA non-entry types.p_less': "PH Wc 46's text",
      },
     },
     "steps of R711's diagnostic on R703": {
      '.L2_architecture.p_corrected': "PH Wc 46's text",
      '.L2_architecture.p_raw': "PH Wc 46's text",
     },
     'steps of R712': {
      'claims': {
       'C01/C_hoisted': "PH 12 a's text",
       'C01/C_raw': "PH 12 a's text",
       'C07/C': "PH 12 a's text",
       'C07/lo': "PH 12 a's text",
       'C09/Q': "PH 9 b's text",
       'C10/read': "PH 13's text + PH 12 a's text",
       'C11/opaque': "PH 13's text",
       'C11/read': "PH 9 b's text",
       'C13/residue_pct': "PH 13's text",
       'C14/ceiling_types_pct': "PH Wc 46's text + PH 13's text",
       'C15/formula_pct': "PH 13's text",
       'C16/time_chi2': "PH 12 a's text + PH 9 b's text",
       'C16/time_perm_p': "PH 12 a's text + PH 9 b's text",
      },
      'diagnostics': {
       'D1_coverage_actual_denominators': "PH Wc 46's text + PH 13's text + PH 12 a's text + PH 9 b's text",
       'D2_ceiling': "PH Wc 46's text + PH 13's text + PH 12 a's text",
       'D5_lexical_universe': "PH Wc 46's text + PH 13's text + PH 12 a's text + PH 9 b's text",
       'D6_residue_own_core': "PH Wc 46's text + PH 13's text + PH 12 a's text + PH 9 b's text",
      },
      'last_layer_failed': ['r564_target_309family'],
      'sources_on_earlier_layers': [
       'r458_diachronic_axis', 'r478_admin_entry_template', 'r489_robustness_audit', 'r559_formulaicity_index',
       'r572_coverage_v3',
      ],
     },
     'steps of R713': {},
     'changed words, by file': {
      'r712 r458_diachronic_axis': [
       [
        'ASYMPTOTIC chi2=29.68 dof=6 p=4.52e-05 (2x10 pooled to expected>=1)',
        'ASYMPTOTIC chi2=34.36 dof=6 p=5.73e-06 (2x10 pooled to expected>=1)',
       ],
       [None, 'ASYMPTOTIC chi2=92.57 dof=7 p=<1e-12 (2x10 pooled to expected>=1)'],
       ['EARLY(PH+PE)   (n_comm=  15): VIR=27%, HIDE=20%, GRA=13%, FIC=13%, CAP=13%, CYP=7%', None],
       [None, 'EARLY(PH+PE)   (n_comm=  17): VIR=24%, HIDE=24%, GRA=12%, FIC=12%, VIN=12%, CAP=12%'],
       [
        None,
        (
         'EARLY-tablet closers (n=41): HIDE+[?](3), NI(2), VIN(2), GRA+PA(1), TO-*49-RE(1), ≈ ¹⁄6(1), '
         'SE-SA-PA3(1), ]PA[(1), ]SI(1), I-DA-PA3-I-SA-RI(1)'),
       ],
       [
        (
         'EARLY-tablet closers (n=41): NI(2), HIDE+[?](2), GRA+PA(1), TO-*49-RE(1), ≈ ¹⁄6(1), SE-SA-PA3(1), '
         ']PA[(1), ]SI(1), I-DA-PA3-I-SA-RI(1), ]JA-SI-DA-RA[(1)'),
        None,
       ],
       ['EARLY: (none)=42, MMII=25, LMIB=6, MMIII=4', None],
       [None, 'EARLY: MMII=51, (none)=14, LMIB=6, MMIII=6'],
       [
        None,
        (
         'RO(E1/L91), TE(E2/L46), KU-RO(E1/L29), TA(E1/L14), KU-PA3-NU(E1/L6), A(E1/L4), MA-DI(E1/L3), QI(E1/L3), '
         'ZU(E1/L2), TE-RI(E1/L1), PA-RA(E1/L1)'),
       ],
       [
        (
         'RO(E1/L91), TE(E2/L46), KU-RO(E1/L29), TA(E1/L14), KU-PA3-NU(E1/L6), A(E1/L4), TI(E1/L3), MA-DI(E1/L3), '
         'QI(E1/L3), TE-RI(E1/L1), PA-RA(E1/L1)'),
        None,
       ],
      ],
      'r712 r485_predictive_validation': [
       [
        "['CLF', 'COM', 'NUM']        {('CLF', 'COM', 'NUM'): 1}   train-majority=('CLF', 'COM', 'NUM')",
        "['CLF', 'COM', 'NUM']        {('CLF', 'COM', 'NUM'): 3}   train-majority=('CLF', 'COM', 'NUM')",
       ],
       ["['CLF', 'COM', 'NUM']        {('CLF', 'COM', 'NUM'): 3}   train-majority=None", None],
       [
        None,
        (
         "['CLF', 'COM', 'NUM']        {('COM', 'CLF', 'COM', 'NUM'): 1, ('CLF', 'COM', 'NUM'): 2}   "
         "train-majority=('CLF', 'COM', 'NUM')"),
       ],
      ],
      'r712 r520_cross_document_linkage': [
       [
        (
         "Name-bearing tablets by site    : {'HT': 99, 'ZA': 16, 'KH': 11, 'PH': 7, 'ARKH': 4, 'MA': 3, 'TY': 3, "
         "'KN': 2}"),
        None,
       ],
       [
        None,
        (
         "Name-bearing tablets by site    : {'HT': 99, 'ZA': 16, 'KH': 11, 'PH': 7, 'Arkh': 4, 'MA': 3, 'TY': 3, "
         "'KN': 2}"),
       ],
      ],
      'r712 r522_calendar_temporal_test': [
       ["'DA-KA'                     5      5      5  WORD", None],
       ["'OLE'                       23     4    0.174    0.198    0.7603  [SEALING-TAG ARTIFACT]", None],
       [None, "']TE'                        7     5    0.714    0.309    0.0107  at/near null"],
       [None, "']TE'                       5      7      7  WORD"],
      ],
      'r712 r547_damage_survivorship_audit': [
       ['Arkhalkhori                    15   0.554  0.671  26.7%     66.7%    56.5%', None],
       [None, 'Arkhanes                       12   0.609  0.710  16.7%     75.0%    58.2%'],
      ],
      'r712 r559_formulaicity_index': [
       [
        None,
        (
         'HT97a       ADMIN    Haghia Triada     4/14    KA-RU *307+*307 VIR+KA *327* KA-NU-TI PA-I-TO* DI NA-TI '
         'MA-DI JU* KI ZU TA-TI DE-[?]*'),
       ],
       [
        (
         'HT97a       ADMIN    Haghia Triada     5/14    KA-RU *307+*307 VIR+KA *327* KA-NU-TI PA-I-TO* DI NA-TI '
         'MA-DI JU* KI ZU* TA-TI DE-[?]*'),
        None,
       ],
      ],
      'r713 r476_document_genre_typology': [
       ['Arkhalkhori          N=15    LEDGER=6, LIBATION=5, UNCLASSIFIABLE=3, NAMED_ALLOC=1', None],
       [None, 'Arkhanes             N=12    LEDGER=6, UNCLASSIFIABLE=3, LIBATION=2, NAMED_ALLOC=1'],
      ],
     },
     'lines at another place, by file': {
      'r712 r478_admin_entry_template': ['CLF-COM-NUM # count-unit + commodity + amount'],
      'r712 r522_calendar_temporal_test': [
       "'VIR+[?]' # # # # # at/near null", "'VIR+[?]' # # # LOGOGRAM/*id", "']TE' opens=# totalocc=# open_share=#",
      ],
     },
     'p printed on a line': {},
     'p across by the fractions': {
      'r712 r528_vowel_harmony_ocp': {'off_grid': 0, 'found': [], 'printed_and_not_exact': []},
     },
     'unread numbers across': {
      'r712 r538_orthographic_standardization': [[0.0099, 0.01, [0.01], 'no name', None, False, None, None, None]],
      'r712 r559_formulaicity_index': [
       [
        0.0485,
        0.061,
        [0.05],
        'no name',
        None,
        True,
        ['97/2001', '122/2001'],
        [0.05],
        "PH Wc 46's text + PH 13's text + PH 9 b's text",
       ],
      ],
     },
     'unread numbers compared': [295, 15],
     'unread numbers printed on a line': {
      'r712 r538_orthographic_standardization': [[0.0099, 0.01, [0.01], [0.01], 'no name', None, False, None, None]],
     },
    }
)
PINS_FILLED = True      # filled by the lead from the report of 2026-12-21; the run of 2026-12-22 gave the same report


def steps_by_place(node, at: str = "") -> dict:
    """Every 'steps' string under a node of the report, by the keys that lead to it ('a/b'): the step of each value,
    so that two values that changed places are not the same digest."""
    out = {}
    if isinstance(node, dict):
        if isinstance(node.get("steps"), str):
            out[at or "."] = node["steps"]
        for k, v in node.items():
            out.update(steps_by_place(v, f"{at}/{k}" if at else str(k)))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out.update(steps_by_place(v, f"{at}/{i}" if at else str(i)))
    return out


def derived(d: dict) -> dict:
    """The digest of the report that PINS_DERIVED holds (the lead's script that fills the pins builds the same)."""
    src, cw, pa = d["sources_of_moves"], d["changed_words"], d["p_values_across"]
    return {
        "steps of R711's rounds": {rnd: steps_by_place(v) for rnd, v in sorted(src.get("r711", {}).items())},
        "steps of R711's diagnostic on R703": steps_by_place(src.get("r711_r703_diagnostic", {})),
        "steps of R712": {part: (steps_by_place(sub) if isinstance(sub, dict) else sub)
                          for part, sub in sorted(src.get("r712", {}).items())},
        "steps of R713": steps_by_place(src.get("r713", {})),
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


def arrangements(mix, early: list, late_sizes: dict) -> int:
    """The number of arrangements of the early label within the registered bins, counted here from the sizes alone:
    for each bin that holds an early document, the ways to choose its early documents among all its documents."""
    n_early, n_all = collections.Counter(), collections.Counter()
    for tokens in early:
        n_early[mix.size_bin(len(tokens))] += 1
        n_all[mix.size_bin(len(tokens))] += 1
    for size, k in late_sizes.items():
        n_all[mix.size_bin(int(size))] += k
    out = 1
    for b, k in n_early.items():
        out *= math.comb(n_all[b], k)
    return out


class R746CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r746_adoption_test", "analysis/r746_current_corpus_adoption.py")
        cls.r710 = cls.mod._R710                    # the generator as the adoption loaded it: one set of tables
        cls.r746, cls.r742 = cls.r710.r746, cls.r710.r742
        cls.prev = json.loads(BEFORE.read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8")) if ADOPTION.exists() else None
        cls.errata = json.loads(ERRATA.read_text(encoding="utf-8")) if ERRATA.exists() else None
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r746=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build()
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r746,
                                     cls.r710.r732.EDGE_REF, cls.r710.r735)
        cls.texts = cls.mod.path_layers(cls.before, cls.after, cls.r746)
        cls.dicts = {"pre_r746": cls.before, **{t: json.loads(x) for t, x in cls.texts.items()},
                     "current": cls.after}
        cls.mix, cls.r744_after, cls.r458, cls.rows = cls.mod.r744_modules()
        cls._control = None

    def need_report(self):
        if self.data is None:
            self.skipTest("the adoption has not run yet (reports/r746/current_corpus_adoption.json is absent)")

    def need_build(self):
        if self.errata is None:
            self.skipTest("the layer of R746 is not built yet (reports/r746/dates_sites_phaistos_errata.json, which "
                          "the chain writes after the build, is absent)")

    def reading(self, tag, **kw):
        layer = self.dicts[tag] if isinstance(tag, str) else tag
        return self.mod.r744_reading(self.mix, self.r744_after, self.r458, self.rows, layer,
                                     tuple(self.r746.TEXT_RECORDS), **kw)

    def control(self):
        """The reading of R743's layer with every test counted (once for the class: about twenty seconds)."""
        cls = type(self)
        if cls._control is None:
            cls._control = self.reading("pre_r746")
        return cls._control

    def test_pre_r746_layer_and_change_log_rebuild_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R746_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R746_LOG_SHA)
        self.assertEqual((self.mod.PRE_R746_SHA, self.mod.PRE_R746_LOG_SHA), (R743_LAYER, R743_LOG))
        self.assertEqual((self.r746.PRE_R746_SHA256, self.r746.PRE_R746_LOG_SHA256), (R743_LAYER, R743_LOG))
        self.assertEqual((self.prev["layer"]["sha256"], self.prev["layer"]["changelog_sha256"]), (R743_LAYER, R743_LOG))
        new = hashlib.sha256(self.mod.layer_text(self.after).encode("utf-8")).hexdigest()
        self.assertNotEqual(new, R743_LAYER)
        self.need_build()
        self.assertEqual((self.errata["layer"]["r743_sha256"], self.errata["layer"]["r743_changelog_sha256"]),
                         (R743_LAYER, R743_LOG))
        self.assertEqual(self.mod.sha(self.mod.CURRENT), new)                        # the committed layer is the build
        self.assertEqual(self.errata["layer"]["sha256"], new)

    def test_text_fields_annotations_and_change_log_move_as_expected(self):
        inv, m = self.inv, self.r746
        self.assertTrue(inv["fields_move_as_declared"])
        self.assertEqual(inv["changed_records"], sorted(m.TEXT))
        self.assertEqual(inv["records_whose_text_moves"], sorted(r for r, s in m.TEXT.items() if s.get("edits")))
        self.assertEqual(inv["other_fields"], {r: {x[1]: [x[2], x[3]] for x in s["metadata"]}
                                               for r, s in m.TEXT.items() if s.get("metadata")})
        self.assertTrue(inv["annotations_move_as_named"])
        self.assertEqual(inv["annotated_records"], sorted(m._named()))
        h = inv["step_h"]
        # typed: the rows of G13 and the changed rows of H come, the old rows of H go
        self.assertEqual(inv["changelog"], PINS["changelog"])
        self.assertEqual(sum(1 for r in self.after_log.rows if r[1] == "G13"),
                         PINS["changelog"]["gained_by_class"]["G13"])
        self.assertEqual((h["gone"], h["added"], h["changed"]), ([list(x) for x in m.H_GONE],
                                                                  [list(x) for x in m.H_ADDED],
                                                                  [list(x) for x in m.H_CHANGED]))
        self.assertEqual((h["withheld_gone"], h["withheld_added"]), (sorted(list(x) for x in m.HELD_GONE),
                                                                     sorted(list(x) for x in m.HELD_ADDED)))
        self.assertTrue(h["as_recorded"] and h["withheld_as_recorded"])
        self.assertEqual(h["r746_rows"], h["r743_rows"] - len(h["gone"]) + len(h["added"]))
        self.assertEqual(h["withheld"][1], h["withheld"][0] - len(h["withheld_gone"]) + len(h["withheld_added"]))
        self.assertEqual(inv["r710_key_dropped"], [])
        # the rows of every step before G13 are R743's, in their order
        early = [r for r in self.after_log.rows if r[1] not in ("G13", "H")]
        self.assertEqual(early, [r for r in self.before_log.rows if r[1] != "H"])
        # controls of the change log's check: a gained row of another class fails it, and so does a lost one, and so
        # does a withheld mark that the module does not name
        row = ("HT1", "G12", "support_metadata", "support", "a", "b", "planted")

        def log(src, extra=(), held=None):
            return types.SimpleNamespace(rows=list(src.rows) + list(extra), by_rec=src.by_rec,
                                         held=src.held if held is None else held)
        args = (self.r746, self.r710.r732.EDGE_REF, self.r710.r735)
        gained = self.mod.invariants(self.before, self.after, self.before_log, log(self.after_log, [row]), *args)
        self.assertEqual((gained["changelog"]["holds"], gained["changelog"]["gained_by_class"].get("G12")), (False, 1))
        lost = self.mod.invariants(self.before, self.after, log(self.before_log, [row]), self.after_log, *args)
        self.assertEqual((lost["changelog"]["holds"], lost["changelog"]["lost_by_class"]),
                         (False, {"G12": 1, "H": len(h["gone"]) + len(h["changed"])}))
        held = {**self.after_log.held, ("HT1", 0): ("A", "]A")}
        marked = self.mod.invariants(self.before, self.after, self.before_log, log(self.after_log, held=held), *args)
        self.assertEqual((marked["changelog"]["holds"], marked["step_h"]["withheld_as_recorded"]), (False, False))

    def test_kinds_and_the_path(self):
        m, r746 = self.mod, self.r746
        k = m.kinds(r746)
        self.assertEqual(list(k), PINS["tags"])
        self.assertEqual({t: len({r for r, _ in v}) for t, v in k.items()}, PINS["kind_records"])
        self.assertEqual([(t, s, len(recs)) for t, s, recs in m.KIND_ORDER],
                         [(t, s, PINS["kind_records"][t]) for t, s in zip(PINS["tags"], PINS["steps"])])
        # counted from the module's rows: every row of a field is of its field's kind, and every text record gives
        # its five text fields to the kind that the module's own table names for it; nothing is of two kinds
        rows = [(rid, x[1]) for rid, s in r746.TEXT.items() for x in s.get("metadata", [])]
        text = sorted(rid for rid, s in r746.TEXT.items() if s.get("edits"))
        self.assertEqual(sorted(k["contexts"]), sorted(x for x in rows if x[1] == "context"))
        self.assertEqual(sorted(k["sites"]), sorted(x for x in rows if x[1] == "site"))
        self.assertEqual(sorted(x for t in PINS["tags"][2:] for x in k[t]),
                         sorted((rid, f) for rid in text for f in r746.TEXT_FIELDS))
        self.assertEqual(sum(len(v) for v in k.values()), len(rows) + len(r746.TEXT_FIELDS) * len(text))
        self.assertEqual(len({x for v in k.values() for x in v}), sum(len(v) for v in k.values()))
        self.assertEqual({rid: step for _, step, recs in m.KIND_ORDER[2:] for rid in recs}, dict(r746.TEXT_KINDS))
        self.assertEqual([s for _, s, _ in m.KIND_ORDER[2:]], list(dict.fromkeys(r746.TEXT_KINDS.values())))
        self.assertEqual(sorted({r for v in k.values() for r, _ in v}), sorted(r746.TEXT))       # every record
        self.assertEqual(list(m.PATH), ["pre_r746"] + PINS["tags"] + ["current"])
        self.assertEqual(list(m.STEPS), PINS["steps"])
        self.assertEqual((m.STEPS[-1], m.REST, m.LAST), ("the rest", "the rest", PINS["tags"][-1]))
        self.assertEqual(m.KIND_SELECTIONS, {**{s: (m.TEXT_OF,) for s in PINS["steps"][2:-1]},
                                             "the contexts": ("context",), "the sites": ("site",)})
        self.assertEqual((m.tag_of("PH 12 a's text"), m.tag_of("PH Wc 46's text")), ("ph_12_a_text", "ph_wc_46_text"))
        lays = [self.before] + [json.loads(self.texts[t]) for t in k]
        for tag, a, b in zip(k, lays, lays[1:]):
            moved = sorted((r, f) for r in b for f in b[r] if a[r].get(f) != b[r].get(f))
            self.assertLessEqual(set(moved), set(k[tag]), tag)                      # its kind's fields alone
            self.assertEqual(sorted({r for r, _ in moved}), sorted({r for r, _ in k[tag]}), tag)
            for r, f in k[tag]:
                self.assertEqual(b[r][f], self.after[r][f], (tag, r, f))
            self.assertEqual([list(b[r]) for r in b], [list(self.before[r]) for r in self.before], tag)   # key order
        last = lays[-1]
        self.assertEqual({r: m.content(last[r]) for r in last}, {r: m.content(self.after[r]) for r in self.after})
        self.assertEqual({r: last[r].get("r710") for r in last}, {r: self.before[r].get("r710") for r in self.before})

        def fake(text=None, kinds_=None):
            return types.SimpleNamespace(TEXT=dict(r746.TEXT) if text is None else text, TEXT_FIELDS=r746.TEXT_FIELDS,
                                         TEXT_KINDS=dict(r746.TEXT_KINDS) if kinds_ is None else kinds_)
        self.assertEqual(m.kinds(fake()), k)                                        # the stand-in, unplanted
        self.assertEqual(m.kind_order(fake()), m.KIND_ORDER)
        with self.assertRaises(AssertionError) as cm:                               # a row of no kind
            m.kinds(fake({**r746.TEXT, "HT1": {"metadata": [("support_metadata", "support", "a", "b", "x")]}}))
        self.assertIn("HT1: a row of no kind (support)", str(cm.exception))
        one = text[0]
        with self.assertRaises(AssertionError) as cm:                               # a text record of no kind
            m.kinds(fake(kinds_={r: s for r, s in r746.TEXT_KINDS.items() if r != one}))
        self.assertIn("a text record of no kind", str(cm.exception))
        with self.assertRaises(AssertionError):                                     # a kind of a record not edited
            m.kinds(fake(kinds_={**r746.TEXT_KINDS, "HT1": "HT 1's text"}))
        with self.assertRaises(AssertionError) as cm:                               # a text kind, a field kind's tag
            m.kinds(fake(kinds_={**r746.TEXT_KINDS, one: "sites"}))
        self.assertIn("has no tag of its own", str(cm.exception))
        other = next(r for r in text if r746.TEXT_KINDS[r] != r746.TEXT_KINDS[one])
        with self.assertRaises(AssertionError):                                     # two kinds with one tag
            m.kinds(fake(kinds_={**r746.TEXT_KINDS, one: "X's text", other: "X text"}))
        with self.assertRaises(AssertionError) as cm:                               # a step's name inside another's
            m.kind_order(fake(kinds_={**r746.TEXT_KINDS, one: "X's text", other: "X's text again"}))
        self.assertIn("a step's name stands inside another's", str(cm.exception))
        # a field kind without a row is no kind of the path: the stand-in without its site rows
        no_sites = {rid: s for rid, s in r746.TEXT.items() if not any(x[1] == "site" for x in s.get("metadata", []))}
        self.assertEqual(list(m.kinds(fake(no_sites))), [t for t in PINS["tags"] if t != "sites"])
        if self.data is not None:
            self.assertEqual(self.data["path"]["layers_sha256"], {
                **{"pre_r746": R743_LAYER, "current": m.sha(m.CURRENT)},
                **{t: hashlib.sha256(x.encode("utf-8")).hexdigest() for t, x in self.texts.items()}})
            self.assertEqual((self.data["path"]["layers"], self.data["path"]["steps"]), (list(m.PATH), list(m.STEPS)))

    def test_steps_of_move_names_the_kinds_and_the_rest(self):
        m = self.mod
        s, n = m.steps_of_move, len(m.PATH)
        self.assertEqual(n, len(PINS["steps"]) + 1)
        self.assertEqual(s(*[1] + [2] * (n - 1)), m.STEPS[0])
        self.assertEqual(s(*[1] * (n - 1) + [2]), "the rest")
        self.assertEqual(s(*[1] * (n - 2) + [2, 2]), m.STEPS[-2])
        self.assertEqual(s(*[1, 2, 2] + [1] * (n - 3)), f"{m.STEPS[0]} + {m.STEPS[2]} (moves back)")
        self.assertEqual(s(*[1, 2] + [3] * (n - 2)), f"{m.STEPS[0]} + {m.STEPS[1]}")
        self.assertEqual(s(*[0] * n), "unchanged")
        self.assertEqual(m.follow([1] * (n - 1) + [2]), {"values": [1] * (n - 1) + [2], "steps": "the rest"})
        src = inspect.getsource(m.main)
        self.assertIn("raise SystemExit(\"R746's adoption stops: a value moves at 'the rest'", src)
        for write in ("OUT_JSON.write_text(", "OUT_RESULTS.write_text(", "OUT_R727.write_text("):
            self.assertEqual(src.count(write), 1, write)
            self.assertLess(src.index("if rest_moves:"), src.index(write), write)    # it stops before it writes
            self.assertLess(src.index("rest = lines_at_the_rest("), src.index(write), write)       # ... both stops
        self.assertLess(src.index("note(f\"the p of {f} at"), src.index("if rest_moves:"))  # the p's steps reach it
        self.assertLess(src.index("note(f\"R744's recount, {name}\""), src.index("if rest_moves:"))   # the recount's

    def test_the_comparisons_are_r742s_and_r743s_functions(self):
        """The functions that compare results files once the numbers are masked, read the p-values that a line prints,
        hold 'carried forward' against a commit and keep a value from the report on disk are R742's adoption's own
        objects, and those for the lines at another place, the values printed on a line, the sides by the fractions
        and the numbers that the pattern does not read are R743's adoption's own (their positive and negative
        controls are R742's and R743's tests'); R741's library is the same instance in all three, with its run
        cache and test-layer folder pointed at this round's."""
        m = self.mod
        self.assertEqual(m._B.__file__, str(ROOT / "analysis" / "r743_current_corpus_adoption.py"))
        self.assertEqual(m._C.__file__, str(ROOT / "analysis" / "r742_current_corpus_adoption.py"))
        self.assertIs(m._C, m._B._B)
        self.assertIs(m._A, m._B._A)
        self.assertIs(m._A, m._C._A)
        self.assertEqual((m._A.RUNS, m._C.RUNS, m._A.TEST_LAYERS), (m.RUNS, m.RUNS, m.TEST_LAYERS))
        self.assertEqual(m._A.R525_LAYERS, ("pre_r746", "current"))
        self.assertEqual(m.TEST_LAYERS, ROOT / "data" / "intake" / "local" / "r746_layers")
        self.assertEqual(m.RUNS.name, "adoption")
        src = inspect.getsource(m.main)
        for name in ("_C.changed_words(", "_C.p_across(", "_C.p_at(", "_C.carried_forward(", "_C.kept_from_disk(",
                     "_C.r712_sources_run(", "_C.r727_rerun(", "_C.r703_diagnostic_on(", "_C.r711_seed0(",
                     "_B.lines_in_another_order(", "_B.p_on_a_line(", "_B.p_across_exact(",
                     "_B.numbers_unread_across(", "_B.numbers_unread_on_a_line(", "_B.number_at(", "_B.unread_line("):
            self.assertIn(name, src, name)
        self.assertEqual(src.count('_C.kept_from_disk(prev_out, "r727", sha(CURRENT))'), 1)
        self.assertEqual(src.count('_C.kept_from_disk(prev_out, "rescore", sha(CURRENT))'), 1)
        self.assertEqual((m.D_SOURCES, m.P_LINES), (m._C.D_SOURCES, m._C.P_LINES))
        # no library's main() is called: each stops with a message since the layer moved on
        for call in ("_A.main(", "_B.main(", "_C.main("):
            self.assertNotIn(call, inspect.getsource(m))

    def test_this_rounds_tables_of_numbers(self):
        """The four tables that only a run on the new layer fills are this round's own (the two of numbers hold what
        this round's run met, which is not what R743's hold; the two others are R743's content, copied into objects
        of this round's own).
        classify_unread() is R743's function on this round's two tables, as they stand at the call: a planted number
        is classed by a planted table, and a number that the table lacks stops with the place to add it.
        not_compared_of() names a result that neither layer has with its reason, and raises on one that a single
        layer lacks or that the table does not name."""
        m = self.mod
        r743 = _load("r743_adoption_tables_for_r746_test", "analysis/r743_current_corpus_adoption.py")   # as on disk
        # the two tables of numbers have this round's own content: none under a name (R743's has three), and of the
        # numbers without one the single entry that R743's table has too, with one that is new
        self.assertEqual((m.NAMED_NUMBERS, len(r743.NAMED_NUMBERS)), ({}, 3))
        self.assertEqual(len(m.UNNAMED_NUMBERS), 2)
        self.assertEqual(sorted(set(m.UNNAMED_NUMBERS) & set(r743.UNNAMED_NUMBERS)), [m._R559_ADMIN])
        self.assertEqual(m.UNNAMED_NUMBERS[m._R559_ADMIN], r743.UNNAMED_NUMBERS[m._R559_ADMIN])
        self.assertEqual(len(r743.UNNAMED_NUMBERS), 3)
        # the two others have R743's content in objects of this round's own (a change here does not reach R743's)
        for name in ("NOT_COMPARED", "P_GRIDS"):
            self.assertEqual(getattr(m, name), getattr(r743, name), name)
            self.assertIsNot(getattr(m, name), getattr(m._B, name), name)
        t_before ="PH  26  0.1852  0.8766  0.0640 (low N)\nC onset  obs=0.0677  z= +0.08  (n=1034)\n"
        t_after = "PH  26  0.1852  0.8721  0.0410 (low N)\nC onset  obs=0.0673  z= +0.01  (n=1040)\n"
        found, compared = m._B.numbers_unread_across(t_before, t_after)
        self.assertEqual([(x["masked"], x["name"]) for x in found],
                         [("C onset obs=# z= # (n=#)", "z"), ("PH # # # # (low N)", None)])
        z, ph = found
        saved = m.NAMED_NUMBERS, m.UNNAMED_NUMBERS
        m.NAMED_NUMBERS = {("f", "z"): {"p": False, "what": "a planted z-score"}}
        m.UNNAMED_NUMBERS = {("f", ph["masked"], 0, 3): {"p": True, "grid": 2001, "what": "a planted p in a column"}}
        try:
            got = [m.classify_unread("f", x) for x in found]
            self.assertEqual([(x["kind"], x["p"], x["what"], x.get("exact")) for x in got],
                             [("another name", False, "a planted z-score", None),
                              ("no name", True, "a planted p in a column", ["128/2001", "82/2001"])])
            self.assertIs(m._B.UNNAMED_NUMBERS, m.UNNAMED_NUMBERS)       # R743's function read this round's table
            for x, table in ((ph, "UNNAMED_NUMBERS"), (z, "NAMED_NUMBERS")):
                with self.assertRaises(RuntimeError) as cm:              # a number that the table lacks
                    m.classify_unread("g", x)
                self.assertIn(f"{table} does not say what it is", str(cm.exception))
                self.assertIn("add it to that table of analysis/r746_current_corpus_adoption.py", str(cm.exception))
        finally:
            m.NAMED_NUMBERS, m.UNNAMED_NUMBERS = saved
        both = ["pre_r746", "current"]
        self.assertEqual(m.not_compared_of({name: both for name in m.NOT_COMPARED}), m.NOT_COMPARED)
        self.assertEqual(m.not_compared_of({}), {})
        with self.assertRaises(RuntimeError) as cm:
            m.not_compared_of({"r711 r689": ["pre_r746"]})
        self.assertIn("r711 r689 has a result on one layer and none on ['pre_r746']", str(cm.exception))
        with self.assertRaises(RuntimeError) as cm:
            m.not_compared_of({"r711 r689": both[::-1]})
        self.assertIn("NOT_COMPARED does not say why: add the result with its reason", str(cm.exception))
        with self.assertRaises(RuntimeError):                         # R743's tags are not this round's
            m.not_compared_of({name: ["pre_r743", "current"] for name in m.NOT_COMPARED})
        src = inspect.getsource(m.main)
        self.assertIn('pre = _A.write_layer("pre_r746", layer_text(before))', src)       # inside the repository
        self.assertEqual(src.count("classify_unread(f, x)"), 2)
        self.assertNotIn("_B.classify_unread(", src)

    def test_carriers(self):
        m, t = self.mod, self.r742
        text = [s for s, v in m.KIND_SELECTIONS.items() if v == (m.TEXT_OF,)]
        self.assertEqual(text, PINS["steps"][2:-1])
        for step in text:                                            # a text kind is carried by the text, in any script
            self.assertEqual(m.carriers("analysis/r572_coverage_v3.py", step, t), {step: [m.TEXT_OF]})
            self.assertEqual(m.carriers("analysis/no_such_script.py", step, t), {step: [m.TEXT_OF]})
        r458, r489 = "analysis/r458_diachronic_axis.py", "analysis/r489_robustness_audit.py"
        self.assertEqual(m.carriers(r458, "the contexts", t), {"the contexts": ["context"]})
        self.assertEqual(m.carriers(r458, "the sites", t), {"the sites": ["site"]})
        self.assertEqual(m.carriers(r489, "the contexts + the sites", t),              # reads neither field
                         {"the contexts": "not established", "the sites": "not established"})
        self.assertEqual(m.carriers("analysis/r572_coverage_v3.py", "the contexts + the sites", t),
                         {"the contexts": "not established", "the sites": ["site"]})  # a reader of site alone
        both = m.carriers(r458, f"the contexts + the sites + {text[0]}", t)
        self.assertEqual(both, {"the contexts": ["context"], "the sites": ["site"], text[0]: [m.TEXT_OF]})
        self.assertEqual(m.carriers(r458, "unchanged", t), {})
        self.assertEqual(m.carriers(r458, "the rest", t), {})
        # no reader by its own text, and naming a local module that is one: said beside 'not established'
        r689, r687 = "analysis/r689_alternation_series_prediction.py", "analysis/r687_grid_consistency_minimal_pairs.py"
        self.assertIn(r687, t.SITE_READERS)
        self.assertNotIn(r689, t.SITE_READERS)
        self.assertEqual(m.carriers(r689, "the sites", t),
                         {"the sites": f"not established; the script names a reader of the field site: {r687}"})
        self.assertEqual(m.carriers(r689, "the contexts", t), {"the contexts": "not established"})
        # controls on a stand-in for R742's tables: the table decides, not the script's name
        empty = {name: {} for name in ("SEALING_CLASS", "ADMIN_NODULE", "CULT_STONE_OBJECT", "NAME_CLASSERS")}
        planted = types.SimpleNamespace(CONTEXT_READERS={r489: ("a fragment", "what it does")}, SITE_READERS={},
                                        **empty)
        self.assertEqual(m.carriers(r489, "the contexts + the sites", planted),
                         {"the contexts": ["context"], "the sites": "not established"})
        self.assertEqual(m.carriers(r458, "the contexts + the sites", planted),
                         {"the contexts": "not established", "the sites": "not established"})

    def test_the_readers_of_the_two_fields_are_recounted(self):
        """field_readers(): of the scripts run on the layer, three read the field context by their own text and 27
        the field site, which are R742's two tables; none reaches a reader of context through a local module, and
        fourteen name a reader of site. Controls on a stand-in for R742's module: a script that is no reader, filed
        as one, and a reader left out of the table each make the recount fail; the key finds a read of the field and
        not a word in a sentence."""
        m, t = self.mod, self.r742
        fr = m.field_readers(t, self.r710.r709)
        self.assertTrue(fr["holds"] and fr["context"]["holds"] and fr["site"]["holds"])
        self.assertEqual(fr["chain_scripts"], PINS["readers"]["chain_scripts"])
        self.assertEqual(fr["context"]["readers"], PINS["readers"]["context"])
        self.assertEqual(fr["context"]["readers"], sorted(t.CONTEXT_READERS))
        self.assertEqual((len(fr["site"]["readers"]), fr["site"]["readers"]),
                         (PINS["readers"]["site"], sorted(t.SITE_READERS)))
        self.assertEqual((fr["context"]["fragments_failing"], fr["site"]["fragments_failing"]), ([], []))
        self.assertEqual(fr["context"]["by_a_named_module"], {})
        named = fr["site"]["by_a_named_module"]
        self.assertEqual(len(named), PINS["readers"]["site_by_a_named_module"])
        self.assertFalse(set(named) & set(t.SITE_READERS))
        self.assertTrue(all(set(v) <= set(t.SITE_READERS) for v in named.values()))
        for script in fr["context"]["readers"]:                      # the read itself, in the script's own text
            self.assertRegex((ROOT / script).read_text(encoding="utf-8"), m.CONTEXT_KEY, script)
        self.assertEqual(m.readers_line(fr).split(";")[0],
                         f"READERS  of the {PINS['readers']['chain_scripts']} scripts run on the layer, by their own "
                         f"text: the field context 3 (R458, R555, R703), the field site {PINS['readers']['site']}")
        for text, read in (("x = rec.get('context')", True), ('y = r["context"]', True),
                           ("d.get( \"context\", '')", True), ("context = 1", False),
                           ('w("and context LMIB for ALL records")', False), ("rec.get('contexts')", False)):
            self.assertEqual(bool(m.CONTEXT_KEY.search(text)), read, text)

        def stand_in(context):
            return types.SimpleNamespace(CONTEXT_READERS=context, SITE_READERS=t.SITE_READERS,
                                         TABLE_TESTS=t.TABLE_TESTS, fragment_window=t.fragment_window,
                                         site_readers=t.site_readers)
        self.assertTrue(m.field_readers(stand_in(dict(t.CONTEXT_READERS)), self.r710.r709)["holds"])
        r489 = "analysis/r489_robustness_audit.py"                   # run on the layer, and no reader of context
        got = m.field_readers(stand_in({**t.CONTEXT_READERS, r489: ("def ", "planted")}), self.r710.r709)
        self.assertEqual((got["holds"], got["context"]["holds"], got["context"]["fragments_failing"]),
                         (False, False, [r489]))
        one = PINS["readers"]["context"][0]
        got = m.field_readers(stand_in({k: v for k, v in t.CONTEXT_READERS.items() if k != one}), self.r710.r709)
        self.assertEqual((got["holds"], got["context"]["fragments_failing"]), (False, []))
        self.assertIn(one, got["context"]["readers"])
        self.assertIn('if not fr["holds"]:', inspect.getsource(m.main))                 # the run stops on it

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """Every tracked script that names the current corpus is classified: R743's 38, the three registered scripts
        of R744 and R745 that came after R743's adoption, and R746's two. The three registered scripts are
        classified as their code is: each pins R743's layer by its hash and stops on any other. The two post hoc
        scripts of R744 and R745 name no file of the layer (they are not found), and each stops through a check of
        that hash."""
        m = self.mod
        later = scripts_after(746)
        cons = {k: [f for f in v if f not in later] for k, v in m.consumers().items()}
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        r743 = m._B
        self.assertEqual(sorted(set(m.CONSUMERS) - set(r743.CONSUMERS)), NEW_SCRIPTS)
        self.assertEqual(len(cons["found"]), len(r743.CONSUMERS) + len(NEW_SCRIPTS))
        self.assertEqual(len(cons["found"]), PINS["consumers"])
        self.assertIn("build(with_r746)", m.CONSUMERS["analysis/r710_current_corpus.py"])
        self.assertIn("with_r746=False", m.CONSUMERS["analysis/r743_current_corpus_adoption.py"])
        self.assertIn("stops with a message", m.CONSUMERS["analysis/r743_current_corpus_adoption.py"])
        self.assertIn("not re-run after R746", m.CONSUMERS["analysis/r743_petras_first_edition_errata.py"])
        stops = {"analysis/r744_dating_table.py": ("LAYER_SHA256", "if sha256(LAYER) != LAYER_SHA256:"),
                 "analysis/r744_commodity_mix_by_date.py": ("LAYER_SHA256", "if sha256(LAYER) != LAYER_SHA256:"),
                 "analysis/r745_synopsis_on_computed_quantities.py": (
                     "CURRENT_SHA256", "if sha256(current_corpus()) != CURRENT_SHA256:")}
        self.assertEqual(sorted(stops), REGISTERED)
        for rel, (name, check) in stops.items():
            self.assertIn("pins the layer as R743 left it by its sha256 and stops on any other", m.CONSUMERS[rel], rel)
            self.assertIn("not re-run", m.CONSUMERS[rel], rel)
            src = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(f'{name} = "{R743_LAYER}"', src, rel)           # the hash that the script pins is R743's
            at = src.index(check)
            self.assertIn("raise SystemExit(", src[at:at + 200], rel)    # ... and another layer stops it
        # the two scripts whose functions the recount of the residue calls say so
        self.assertIn("notation_side() is called here on the files of the path's layers",
                      m.CONSUMERS["analysis/r745_synopsis_on_computed_quantities.py"])
        self.assertIn("its capture of R572's run is made here on the files of the path's layers",
                      m.CONSUMERS["analysis/r742_claims_examined.py"])
        self.assertIn("stops with a message", m.CONSUMERS["analysis/r742_claims_examined.py"])
        for rel, check in (("analysis/r744_after_the_run.py", "mix.load_inputs(registered=True)"),
                           ("analysis/r745_after_the_run.py", "if m.sha256(corpus) != m.CURRENT_SHA256:")):
            self.assertNotIn(rel, cons["found"], rel)
            self.assertNotIn(rel, m.CONSUMERS, rel)
            self.assertIn(check, (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.need_report()
        self.assertEqual(self.data["consumers"], cons)

    def test_r743_adoption_stops_with_a_message(self):
        """R743's adoption script stops with a message before it builds or writes anything, and builds R743's layer with
        build(with_r746=False) where it would run (R746's change to R743's)."""
        r743 = _load("r743_adoption_stop_for_r746_test", "analysis/r743_current_corpus_adoption.py")
        self.assertEqual(r743.POST_R743_SHA, self.mod.PRE_R746_SHA)
        src = inspect.getsource(r743.main)
        stop = src.index("if sha(CURRENT) != POST_R743_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertLess(stop, src.index(".mkdir("))
        self.assertIn("_, after, log_after, *_ = r710.build(with_r746=False)", src)
        self.need_build()                              # before the build the layer on disk is R743's: main() would run
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r743.POST_R743_SHA)     # the layer has moved on ...
        with self.assertRaises(SystemExit) as cm:                                   # ... so nothing is run or written
            r743.main()
        self.assertIn("the current corpus has moved on since R743 (R746 added step G13)", str(cm.exception))

    def test_r714s_docstring_names_this_rounds_refresh(self):
        """R714's docstring names R746's refresh (--refresh-corrections r746) and R746's report among the adoptions'
        reports, as it names R735's to R743's; R714's code takes the round's name as it is given."""
        r714 = (ROOT / "analysis" / "r714_round_inventory.py").read_text(encoding="utf-8")
        self.assertIn("R743's: r743, on the layer with step G12; R746's: r746, on the layer with step\nG13)", r714)
        self.assertIn("reports/r743/ and reports/r746/current_corpus_adoption.json", r714)
        self.assertIn('refresh_corrections(sys.argv[_i + 1] if len(sys.argv) > _i + 1 else "r716")', r714)

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(self.mod.SNAPSHOT_REV, "90fa2d2686bf54133c9135c778703af38b966698")     # the full hash
        self.assertEqual(snap, self.prev)

    def test_snapshot_before_is_r743s_state(self):
        """The values before this round are R743's: its layer and change log, the manifest's G12 6 rows and H 606, no
        G13; R714 refreshed by r743 with its one mark; the reports' input hashes name R743's layer; R712's snapshot
        holds the six diagnostics that the path follows, D1, D2 and D5 to D8 (nothing is added beside it in this
        round). The snapshot is of 90fa2d2: R744 and R745, which came after R743, did not touch the layer or
        R711-R714."""
        p = self.prev
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G12"], lay["corrections"]["H"], lay["changed_records"],
                          lay["open_variants"], lay["open_variant_records"], lay["resolved_variant_records"]),
                         (6, 606, 474, 213, 161, 18))
        self.assertNotIn("G13", lay["corrections"])
        self.assertEqual(sum(lay["corrections"].values()), 1312)
        self.assertEqual((lay["sha256"], lay["changelog_sha256"]), (R743_LAYER, R743_LOG))
        self.assertEqual(p["r714"]["corrections_refreshed_by"], "r743")
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        for rep in ("r711", "r712", "r713"):
            self.assertEqual(p[rep]["input_hashes"]["current"], R743_LAYER, rep)
        self.assertLessEqual(set(self.mod.D_SOURCES), set(p["r712"]["post_hoc"]))
        self.assertEqual(sorted(p), ["layer", "r711", "r712", "r713", "r714", "source"])
        self.assertIn("before R746 regenerated them", p["source"])
        self.assertIn(self.mod.SNAPSHOT_REV, p["source"])

    # ----------------------------------------------------------------------- R744's commodity mix by date, recounted
    def test_the_recounts_control_is_r744s_two_committed_reports(self):
        """The reading of R743's layer gives R744's registered report and its post hoc report again: the margins, the
        early documents with their tokens, the two mixes, the statistic of the whole stratum and of each of the
        twelve registered leave-outs, and the thirteen exact counts. Held here number by number, and by the script's
        own r744_control(), which finds a difference planted in any of them."""
        m = self.mod
        self.assertEqual(m.r744_pins(self.mix), {"dating": True, "dating_script": True, "r458_script": True,
                                                 "registration": True, "the_pinned_layer_is_r743s": True})
        reg = json.loads(m.R744_REPORT.read_text(encoding="utf-8"))
        aft = json.loads(m.R744_AFTER_REPORT.read_text(encoding="utf-8"))
        self.assertEqual(reg["inputs"]["layer_sha256"], R743_LAYER)
        self.assertEqual((reg["test"]["n_perm"], self.mix.N_MAIN, self.mix.ALPHA), (1_000_000, 1_000_000, 0.05))
        got = json.loads(json.dumps(self.control(), ensure_ascii=False))
        self.assertEqual(got["margins"], reg["margins"])
        self.assertEqual(got["early"], reg["early"])
        self.assertEqual(got["late"], reg["late"])
        tests, rows = got["tests"], reg["leave_one_out"]["rows"]
        self.assertEqual(len(tests), 1 + len(rows))
        self.assertEqual(tests[0]["chi2"], reg["test"]["chi2"])
        self.assertEqual([(t["kind"], t["left_out"], t["documents"], t["tokens"], t["chi2"]) for t in tests[1:]],
                         [(r["kind"], r["left_out"], r["documents"], r["tokens"], r["chi2"]) for r in rows])
        exact = aft["part_b_post_hoc_tests"]["the_registered_tests_counted_exactly"]
        self.assertEqual([{k: t[k] for k in m.R744_TEST_KEYS} for t in tests],
                         [{k: y[k] for k in m.R744_TEST_KEYS} for y in exact])
        self.assertEqual([t["call"] for t in tests], [reg["test"]["call"]] + [r["call"] for r in rows])
        self.assertEqual((got["whole"]["call"], got["robust"], got["turned_by"]),
                         (reg["test"]["call"], reg["leave_one_out"]["robust"], reg["leave_one_out"]["turned_by"]))
        self.assertEqual(got["weakest_leave_out"]["test"], max(exact[1:], key=lambda y: y["p"])["test"])
        self.assertTrue(got["the_registered_bins_are_the_rules"] and got["tests_counted_on_this_layer"])
        self.assertEqual(m.r744_control(self.control()), [])
        # planted: each number of the control, changed, is found by the script's own check
        def planted(change) -> list:
            r = copy.deepcopy(self.control())
            change(r)
            return m.r744_control(r)
        first = tests[1]["test"]
        for change, want in (
                (lambda r: r["margins"]["total"]["EARLY"].__setitem__(2, 20), ["the margins"]),
                (lambda r: r["early"]["documents"][0]["tokens"].append("GRA"),
                 ["the early documents with their tokens, or the early mix"]),
                (lambda r: r["late"]["mix"].__setitem__("GRA", 1), ["the late documents or their mixes"]),
                (lambda r: r["tests"][0].__setitem__("chi2", 1.0),
                 ["the statistic of the whole stratum", "the whole stratum: chi2"]),
                (lambda r: r["tests"][1].__setitem__("chi2", 1.0),
                 ["the statistic of a registered leave-out", f"{first}: chi2"]),
                (lambda r: r["tests"][1].__setitem__("p", 0.5), [f"{first}: p"]),
                (lambda r: r["tests"][1].__setitem__("at_or_above", 1), [f"{first}: at_or_above"]),
                (lambda r: r["tests"][1].__setitem__("arrangements", 1), [f"{first}: arrangements"]),
                (lambda r: r["tests"][1].__setitem__("tokens", 9), ["the registered leave-outs"]),
                (lambda r: r["tests"].pop(), ["the registered leave-outs",
                                              "the number of the tests that the post hoc report counts exactly"]),
                (lambda r: r.__setitem__("robust", False),
                 ["the call of the whole stratum or its standing with each leave-out"]),
                (lambda r: r.__setitem__("the_registered_bins_are_the_rules", False),
                 ["the registered bins are not what the rule gives on the late stratum"]),
                (lambda r: r["beside_the_margins"]["site_of_the_table_is_not_the_fields"].__setitem__("A -> B", ["X"]),
                 ["the table's column site is not the field site in every row"]),
                (lambda r: r["beside_the_margins"]["early_by_the_field_of_this_layer"].__setitem__("records", 0),
                 ["the early records by the field context itself are not the registered margin by the field alone"])):
            self.assertEqual(planted(change), want)
        src = inspect.getsource(m.r744_recount)                 # the run stops on a difference, and on a pin
        self.assertLess(src.index("r744_pins(mix)"), src.index("r744_reading("))
        self.assertIn("bad = r744_control(readings[PATH[0]])", src)
        self.assertIn('raise SystemExit("R744\'s recount: the control on R743\'s layer does not give', src)

    def test_the_recount_stops_on_a_pin_of_r744(self):
        m, mix = self.mod, self.mix
        saved = dict(mix.PINS)
        try:
            mix.PINS["dating"] = "0" * 64
            self.assertEqual({k for k, v in m.r744_pins(mix).items() if not v}, {"dating"})
            with self.assertRaises(SystemExit) as cm:           # before any reading is made
                m.r744_recount({}, self.r746)
            self.assertEqual(str(cm.exception), "R744's recount: not as pinned by R744's registered script: dating")
        finally:
            mix.PINS.clear()
            mix.PINS.update(saved)
        self.assertTrue(all(m.r744_pins(mix).values()))

    def test_the_tests_of_a_made_up_stratum_by_hand(self):
        """r744_tests() on documents small enough to count by hand: the whole stratum, each early document left out,
        each early find spot of more than one left out (a find spot of one document is that document's row), in
        that order; the call from the exact p; and a leave-out that leaves no early document is a row of p = 1."""
        m, mix = self.mod, self.mix

        def d(i, spot, *tokens):
            return {"id": i, "spot": spot, "tokens": list(tokens)}
        late = [d(f"L{i}", "x", t) for i, t in enumerate(["A", "B", "B", "B"])]
        early = [d("E1", "room", "A"), d("E2", "room", "A"), d("E3", "yard", "B")]
        rows = m.r744_tests(mix, self.r744_after, early, late)
        self.assertEqual([(r["test"], r["kind"], r["left_out"], r["documents"], r["tokens"]) for r in rows],
                         [("the whole stratum", "whole", None, 0, 0),
                          ("without document E1", "document", "E1", 1, 1),
                          ("without document E2", "document", "E2", 1, 1),
                          ("without document E3", "document", "E3", 1, 1),
                          ("without find spot room", "find spot", "room", 2, 2)])
        # seven singletons, three A and four B: the early three hold two A and one B
        self.assertEqual(rows[0]["arrangements"], math.comb(7, 3))
        self.assertEqual([r["arrangements"] for r in rows[1:]], [math.comb(6, 2)] * 3 + [math.comb(5, 1)])
        # without E3 two A are early among three A and three B: as extreme in 3 + 3 = 6 of the 15 arrangements (both
        # A, or both B: the statistic does not tell the two apart)
        self.assertEqual((rows[3]["at_or_above"], rows[3]["p"]), (6, 6 / 15))
        # without the room the one early document is a B among one A and three more B: five arrangements
        self.assertEqual(rows[4]["arrangements"], 5)
        for r in rows:
            self.assertEqual(r["p"], r["at_or_above"] / r["arrangements"], r["test"])
            self.assertEqual(r["call"], "DIFFERENT" if r["p"] < 0.05 else "SAME", r["test"])
            self.assertEqual(r["chi2"], mix.chi2_tokens(
                [x["tokens"] for x in early if x["id"] != r["left_out"] and x["spot"] != r["left_out"]],
                [x["tokens"] for x in late]), r["test"])
        self.assertEqual((m.r744_call(mix, 0.049999), m.r744_call(mix, 0.05), m.r744_call(mix, 1.0)),
                         ("DIFFERENT", "SAME", "SAME"))
        # one find spot holds every early document: left out, it leaves none, and its row is p = 1
        rows = m.r744_tests(mix, self.r744_after, early[:2], late)
        self.assertEqual([(r["test"], r["chi2"], r["p"], r["call"], r["early_documents"]) for r in rows[-1:]],
                         [("without find spot room", 0.0, 1.0, "SAME", 0)])
        self.assertEqual(len(rows), 4)
        # a planted difference is found: four early A against eight late B, each alone in its size
        rows = m.r744_tests(mix, self.r744_after, [d(f"E{i}", f"s{i}", "A") for i in range(4)],
                            [d(f"L{i}", "x", "B") for i in range(8)])
        self.assertEqual((rows[0]["at_or_above"], rows[0]["arrangements"], rows[0]["call"]), (1, math.comb(12, 4),
                                                                                              "DIFFERENT"))
        self.assertEqual(len(rows), 5)                           # no find spot of more than one document

    def test_a_reading_takes_the_tests_of_an_equal_layer(self):
        """A layer whose documents have the strata, find spots and commodity tokens of the reading before it takes
        that reading's tests and counts none; a layer with other tokens does not; without `count` nothing is
        counted. The commodity tokens of the round's documents on every layer of the path, typed in PINS."""
        m, control = self.mod, self.control()
        prev = control
        for tag in m.PATH[1:]:
            r = self.reading(tag, earlier=prev, count=False)
            same = PINS["recount"]["documents"][tag] == PINS["recount"]["documents"][m.PATH[m.PATH.index(tag) - 1]]
            self.assertEqual(bool(r["tests"]), same and bool(prev["tests"]), tag)
            if r["tests"]:
                self.assertIs(r["tests"], prev["tests"], tag)
            self.assertFalse(r["tests_counted_on_this_layer"], tag)
            self.assertEqual({doc: v["tokens"] for doc, v in r["documents_of_the_round"].items()},
                             PINS["recount"]["documents"][tag], tag)
            self.assertEqual(r["margins"]["total"]["EARLY"][1:], PINS["recount"]["early"][tag], tag)
            self.assertEqual(r["margins"]["total"]["LATE"], control["margins"]["total"]["LATE"], tag)   # no late move
            self.assertTrue(r["the_registered_bins_are_the_rules"], tag)
            for doc, v in r["documents_of_the_round"].items():
                self.assertEqual(v["size_bin"], list(self.mix.BINS[self.mix.size_bin(len(v["tokens"]))])
                                 if v["tokens"] else None, (tag, doc))
            prev = r
        self.assertEqual({doc: v["tokens"] for doc, v in control["documents_of_the_round"].items()},
                         PINS["recount"]["documents"]["pre_r746"])
        self.assertEqual(control["margins"]["total"]["EARLY"][1:], PINS["recount"]["early"]["pre_r746"])
        moved = [s for s, a, b in zip(m.STEPS, m.PATH, m.PATH[1:])
                 if PINS["recount"]["documents"][a] != PINS["recount"]["documents"][b]]
        self.assertEqual(moved, PINS["recount"]["tokens_move_at"])
        # the records of the round as the reader sees them: each token with its class and what it counts for
        seen = self.reading("current", count=False)["records_of_the_round"]
        self.assertEqual(sorted(seen), sorted(self.r746.TEXT_RECORDS))
        for rid, v in seen.items():
            self.assertEqual([t["as_written"] for t in v["tokens"]],
                             [self.r458.norm_sub(str(t).strip()) for t in self.after[rid]["transliteratedWords"]], rid)
            if v["document"] is not None:
                self.assertEqual([t["counts_for"] for t in v["tokens"] if t["counts_for"]],
                                 self.mix.read_record(self.after[rid])["tokens"], rid)
        self.assertEqual(m.leaves_that_move({"a": [1, {"b": 2}], "c": "x"}, {"a": [1, {"b": 3}], "d": None, "c": "x"}),
                         {"a[1].b": [2, 3]})
        self.assertEqual(m.leaves_that_move({"a": [1]}, {"a": [1, 2]}), {"a[1]": [None, 2]})
        self.assertEqual(m.leaves_that_move({"a": 1}, {"a": 1}), {})

    def test_the_made_up_reading(self):
        """gorila_reading(): the record is found by its rule (the one text record of step G13 whose old token joined
        two commodity signs in one group of three, the first and the last), and its made-up tokens are typed here.
        R744's reader names the last sign alone in them; with the other sign as the head of the same group it would
        name that one, so that the form of the made-up group is what keeps it uncounted; the label of the group's
        first sign stands in no token of either layer; on the made layer nothing but the record's
        transliteratedWords differs from the new layer. A module with no such record, or with two, stops it."""
        m, mix, r458 = self.mod, self.mix, self.r458
        made = m.gorila_reading(mix, r458, self.before, self.after, self.r746)
        rid = made["record"]
        self.assertEqual((rid, made["made_up_tokens"]), (PINS["recount"]["record"], PINS["recount"]["made_up_tokens"]))
        # the reading is no invention of this count: the module records the tabular copy's spacing of the record as an
        # open variant of the round
        self.assertIn(PINS["recount"]["open_variant"], [v["locus"] for v in self.r746.OPEN_VARIANTS[rid]])
        self.assertEqual(made["on_r743s_layer"], self.before[rid]["transliteratedWords"])
        self.assertEqual(made["on_the_new_layer"], self.after[rid]["transliteratedWords"])
        group, logogram, number = made["made_up_tokens"]
        first, kept, third = group.split("-")
        self.assertEqual((first, m.GORILA_FIRST_SIGN), ("*741", "*741"))
        old = self.before[rid]["transliteratedWords"][0].split("-")
        self.assertEqual((kept, third, logogram), tuple(old))                 # the old group's signs, in its order
        self.assertEqual(made["as_the_reader_classes_them"], [["LOGO", group], ["LOGO", logogram], ["NUM", number]])
        self.assertEqual((made["the_reader_names"], mix.read_record({"transliteratedWords": [group]})["tokens"]),
                         ([r458.commodity_base(logogram)], []))
        self.assertEqual(mix.read_record({"transliteratedWords": [f"{kept}-{first}-{third}"]})["tokens"],
                         [r458.commodity_base(kept)])                         # with the other sign as the head
        self.assertEqual(mix.read_record({"transliteratedWords": [self.before[rid]["transliteratedWords"][0]]})[
            "tokens"], [r458.commodity_base(kept)])                           # as the record had it: the head alone
        for layer in (self.before, self.after):
            self.assertFalse([r for r, rec in layer.items()
                              if any(first in str(t) for t in rec.get("transliteratedWords") or [])])
        layer = made["layer"]
        self.assertEqual([r for r in layer if layer[r] != self.after[r]], [rid])
        self.assertEqual({k for k in layer[rid] if layer[rid][k] != self.after[rid][k]}, {"transliteratedWords"})
        self.assertIsNot(layer, self.after)
        self.assertEqual(self.after[rid]["transliteratedWords"], made["on_the_new_layer"])          # not written into
        r = self.reading(layer, count=False)
        self.assertEqual({doc: v["tokens"] for doc, v in r["documents_of_the_round"].items()},
                         PINS["recount"]["documents"]["gorila_tabular_copy"])
        self.assertEqual(r["margins"]["total"]["EARLY"][1:], PINS["recount"]["early"]["gorila_tabular_copy"])

        def fake(text):
            return types.SimpleNamespace(TEXT=text, TEXT_RECORDS=tuple(sorted(r_ for r_, s in text.items()
                                                                              if s.get("edits"))))
        with self.assertRaises(SystemExit) as cm:
            m.gorila_reading(mix, r458, self.before, self.after, fake({r_: s for r_, s in self.r746.TEXT.items()
                                                                       if r_ != rid}))
        self.assertIn("0 records of step G13", str(cm.exception))
        with self.assertRaises(SystemExit) as cm:
            m.gorila_reading(mix, r458, self.before, self.after, fake({**self.r746.TEXT, "X1": self.r746.TEXT[rid]}))
        self.assertIn("2 records of step G13", str(cm.exception))
        moved = copy.deepcopy(self.before)                       # R743's record is not the group, a number and one more
        moved[rid]["transliteratedWords"] = moved[rid]["transliteratedWords"] + ["x"]
        with self.assertRaises(SystemExit) as cm:
            m.gorila_reading(mix, r458, moved, self.after, self.r746)
        self.assertIn(f"{rid} is not, on R743's layer, the group, a number and one more token", str(cm.exception))

    def test_what_three_margins_do_not_say_by_their_names(self):
        """r744_beside_the_margins() and r744_notes(), on R743's layer and on the new one, typed in PINS. The tokens
        counted as 'written with a lost element' are the registered margin, stratum by stratum, and those with every
        '[' in a sign's name are told from one with a break mark (planted: a token of each sort). The rows whose
        site in the table is not the field's are none on R743's layer and, on the new one, the table's rows of the
        records whose site step G13 changes, under the two values of the module's row. The early records by the
        layer's own field are the registered margin on R743's layer and, on the new one, those and the rows that
        step G13 writes with an early period. The sentences hold the counts; a count that is not the registered
        reader's stops the script."""
        m, mix, pin = self.mod, self.mix, PINS["recount"]["beside"]
        first, last = self.reading("pre_r746", count=False), self.reading("current", count=False)
        early = mix.EARLY
        name = "of_them_every_bracket_in_the_signs_name"
        for r, want, col in ((first, pin["lost_element"][0], 0), (last, pin["lost_element"][1], 1)):
            got = r["beside_the_margins"]["lost_element"]
            self.assertEqual({s: v["tokens"] for s, v in got["by_stratum"].items()},
                             {s: v["named_with_a_lost_element"] for s, v in r["margins"]["reach"].items()})
            self.assertEqual([got["by_stratum"][early]["tokens"], got["by_stratum"][early][name]], want)
            self.assertEqual(got["by_document"], {doc: v[col] for doc, v in pin["labels"].items()})
            for v in got["by_stratum"].values():
                self.assertLessEqual(v[name], v["tokens"])
        self.assertEqual(sorted(pin["labels"]), sorted(PINS["recount"]["documents"]["current"]))
        # planted on a copy of the new layer: in the record of the made-up reading, a commodity token whose '[' is
        # a break mark, one whose '[' is in the sign's name, and one without a bracket
        rid = PINS["recount"]["record"]
        doc = next(r["document"] for r in self.rows if r["record"] == rid)
        planted = dict(self.after)
        planted[rid] = {**self.after[rid], "transliteratedWords": ["VIR+KA[", "VIR" + m.NAME_BRACKET, "GRA"]}
        got = self.reading(planted, count=False)["beside_the_margins"]["lost_element"]
        self.assertEqual(got["by_document"][doc], ["VIR+KA[", "VIR" + m.NAME_BRACKET])
        was = pin["labels"][doc][1]
        self.assertTrue(all("[" not in v.replace(m.NAME_BRACKET, "") for v in was))      # all in a sign's name
        self.assertEqual([got["by_stratum"][early]["tokens"], got["by_stratum"][early][name]],
                         [pin["lost_element"][1][0] - len(was) + 2, pin["lost_element"][1][1] - len(was) + 1])
        # the count is held against the registered reader's: a document whose count is another stops the script
        docs = mix.documents(self.after, self.rows)
        only = set(pin["labels"])
        self.assertEqual(m.r744_beside_the_margins(mix, self.r458, self.rows, self.after, docs, only),
                         last["beside_the_margins"])
        wrong = [dict(d, lost_element=d["lost_element"] + 1) if d["id"] == doc else d for d in docs]
        with self.assertRaises(SystemExit) as cm:
            m.r744_beside_the_margins(mix, self.r458, self.rows, self.after, wrong, only)
        self.assertIn("are not those that R744's reader counts as written with a lost element", str(cm.exception))
        # the sites: the table's rows of the records whose site step G13 changes, by the row's two values
        in_table = {r["record"] for r in self.rows}
        want = collections.defaultdict(list)
        for rec, spec in sorted(self.r746.TEXT.items()):
            for _kind, field, old, new, _ref in spec.get("metadata", []):
                if field == "site" and rec in in_table:
                    want[f"{old} -> {new}"].append(rec)
        sites = [r["beside_the_margins"]["site_of_the_table_is_not_the_fields"] for r in (first, last)]
        self.assertEqual(sites, [{}, dict(want)])
        self.assertEqual([sum(len(v) for v in s.values()) for s in sites], pin["site_rows"])
        for r in self.rows:                                         # the table's column is R743's field, row by row
            self.assertEqual(r["site"], (self.before[r["record"]].get("site") or "").strip(), r["record"])
        # the early records by the layer's own field
        own = [r["beside_the_margins"]["early_by_the_field_of_this_layer"] for r in (first, last)]
        self.assertEqual([[x["records"], x["commodity_tokens"]] for x in own], pin["early_by_the_field"])
        self.assertEqual(own[0], first["margins"]["by_the_layers_field_alone"])
        written_early = sum(1 for row in self.r746.CONTEXT_WRITTEN.values() if row[1] in mix.EARLY_PERIODS)
        self.assertGreater(written_early, 0)
        self.assertEqual(own[1]["records"], own[0]["records"] + written_early)
        # the registered margin itself is taken by the table's column: it does not see the field of the new layer
        self.assertEqual(last["margins"]["by_the_layers_field_alone"]["records"], own[0]["records"])
        # the sentences
        notes = m.r744_notes(mix, first, last)
        a, b = pin["lost_element"]
        self.assertEqual(len(notes), 3)
        self.assertIn(f"it counts {a[0]} tokens on R743's layer and {b[0]} on the new one; in {a[1]} and {b[1]} of "
                      "them every '[' stands in '+[?]'", notes[0])
        moved = [f"{d} ({' '.join(v[0]) or 'none'} -> {' '.join(v[1]) or 'none'})"
                 for d, v in sorted(pin["labels"].items()) if v[0] != v[1]]
        self.assertTrue(moved)
        self.assertIn("the labels so counted move in: " + "; ".join(moved) + ".", notes[0])
        self.assertIn("On R743's layer the column is the field site in every row; on the new layer the column is not "
                      f"the field site in {pin['site_rows'][1]} rows (", notes[1])
        for key, recs in want.items():
            self.assertIn(f"({key}: {', '.join(recs)})", notes[1])
        (fa, ta), (fb, tb) = pin["early_by_the_field"]
        self.assertIn(f"{fa} records with {ta} commodity tokens on R743's layer, and by the same column {fa} with",
                      notes[2])
        self.assertIn(f"are {fa} with {ta} commodity tokens on R743's layer and {fb} with {tb} on the new one",
                      notes[2])
        for note in notes:
            self.assertNotIn("  ", note)
        same = m.r744_notes(mix, first, first)                      # a layer against itself: nothing moves
        self.assertIn("the labels so counted move in: none.", same[0])
        self.assertIn("on the new layer the column is the field site in every row.", same[1])
        self.assertEqual(m.NAME_BRACKET, "+[?]")

    def test_the_recount_in_the_report(self):
        """The recount that the adoption's report holds (after the chain): the control holds; every reading's
        margins, early documents, mixes and round's documents are those of the layers built here; every row of
        every reading is held to the arithmetic (the statistic from the two mixes with the tokens left out taken
        away, the number of arrangements from the sizes, p as their quotient, the call from p), the weakest
        leave-out and the standing from the rows, the leave-outs against the registered ones; the exact count of
        the whole stratum is made again for every reading that was counted; the steps of every followed value are
        those its values give; and the results text holds the script's own lines for it."""
        self.need_report()
        m, mix, rc = self.mod, self.mix, self.data["r744_recount"]
        self.assertEqual((rc["post_hoc"], rc["weight"], rc["control"]), (True, "none", {
            "layer": "pre_r746", "differences": [], "holds": True}))
        self.assertTrue(all(rc["pins"].values()))
        reg = json.loads(m.R744_REPORT.read_text(encoding="utf-8"))
        self.assertEqual((rc["registered"]["verdict"], rc["registered"]["layer_sha256"]),
                         (reg["verdict"], R743_LAYER))
        self.assertIn(f"R744's registered verdict, {reg['verdict']}, stands", rc["sentence"])
        self.assertIn("no verdict is re-issued", rc["sentence"])
        self.assertEqual(list(rc["readings"]), list(m.PATH) + [m.GORILA])
        made = m.gorila_reading(mix, self.r458, self.before, self.after, self.r746)
        layers = {**self.dicts, m.GORILA: made.pop("layer")}
        self.assertEqual(rc["made_up_reading"], json.loads(json.dumps(made, ensure_ascii=False)))
        registered = {t["test"]: [t["documents"], t["tokens"]] for t in rc["readings"]["pre_r746"]["tests"][1:]}
        for tag, r in rc["readings"].items():
            fresh = json.loads(json.dumps(self.reading(layers[tag], count=False), ensure_ascii=False))
            for key in ("margins", "beside_the_margins", "early", "late", "records_of_the_round",
                        "documents_of_the_round", "the_registered_bins_are_the_rules"):
                self.assertEqual(r[key], fresh[key], (tag, key))
            self.assertEqual(r["signature_sha256"], hashlib.sha256(json.dumps(
                fresh["signature"], ensure_ascii=False).encode("utf-8")).hexdigest(), tag)
            early = {d["id"]: d for d in r["early"]["documents"]}
            late_mix = r["late"]["mix"]
            classes = sorted(set(late_mix) | {t for d in early.values() for t in d["tokens"]})
            self.assertEqual(len(r["tests"]), 1 + len(early) + sum(
                1 for k in collections.Counter(d["spot"] for d in early.values()).values() if k > 1), tag)
            for x in r["tests"]:
                rest = [d["tokens"] for d in early.values() if d["id"] != x["left_out"] and d["spot"] != x["left_out"]]
                e = [sum(tok.count(c) for tok in rest) for c in classes]
                tot = [a + late_mix.get(c, 0) for a, c in zip(e, classes)]
                self.assertEqual(x["chi2"], mix.chi2_fast(e, tot, sum(tot)), (tag, x["test"]))
                self.assertEqual(x["arrangements"], arrangements(mix, rest, r["margins"]["sizes"]["LATE"]),
                                 (tag, x["test"]))
                self.assertEqual(x["p"], x["at_or_above"] / x["arrangements"], (tag, x["test"]))
                self.assertEqual(x["call"], "DIFFERENT" if x["p"] < mix.ALPHA else "SAME", (tag, x["test"]))
                self.assertEqual((x["early_documents"], x["late_documents"]), (len(rest), r["late"]["documents"]),
                                 (tag, x["test"]))
            loo = r["tests"][1:]
            self.assertEqual(r["weakest_leave_out"], max(loo, key=lambda x: x["p"]), tag)
            self.assertEqual(r["turned_by"], [x["test"] for x in loo if x["call"] != r["tests"][0]["call"]], tag)
            self.assertEqual(r["robust"], not r["turned_by"], tag)
            self.assertEqual(r["whole"], {k: r["tests"][0][k] for k in ("chi2", "p", "at_or_above", "arrangements",
                                                                        "call")}, tag)
            here = {t["test"]: [t["documents"], t["tokens"]] for t in loo}
            self.assertEqual(r["leave_outs_against_the_registered"], {
                "here": len(here), "registered": len(registered),
                "here_and_not_registered": [t for t in here if t not in registered],
                "registered_and_not_here": [t for t in registered if t not in here],
                "with_other_documents_or_tokens": {t: {"registered": registered[t], "here": here[t]}
                                                   for t in here if t in registered and here[t] != registered[t]}}, tag)
            if r["tests_counted_on_this_layer"] and tag != "pre_r746":       # the count itself, for the whole stratum
                docs = mix.documents(layers[tag], self.rows)
                again = self.r744_after.exact_test(mix, mix.bearing(docs, mix.EARLY), mix.bearing(docs, mix.LATE))
                self.assertEqual({k: r["tests"][0][k] for k in m.R744_TEST_KEYS[1:]},
                                 {k: again[k] for k in m.R744_TEST_KEYS[1:]}, tag)
        control = json.loads(json.dumps(self.control(), ensure_ascii=False))        # the control, every count again
        self.assertEqual(rc["readings"]["pre_r746"]["tests"], control["tests"])
        counted = [tag for tag, r in rc["readings"].items() if r["tests_counted_on_this_layer"]]
        self.assertEqual(counted, ["pre_r746"] + [t for s, t in zip(m.STEPS, m.PATH[1:])
                                                  if s in PINS["recount"]["tokens_move_at"]] + [m.GORILA])
        for a, b in zip(m.PATH, m.PATH[1:]):                       # a layer that is not counted has the tests before it
            if not rc["readings"][b]["tests_counted_on_this_layer"]:
                self.assertEqual(rc["readings"][b]["tests"], rc["readings"][a]["tests"], b)
        self.assertEqual(list(rc["steps"]), list(m.STEPS))
        for step, a, b in zip(m.STEPS, m.PATH, m.PATH[1:]):
            s = rc["steps"][step]
            self.assertEqual(s["margins_that_move"], json.loads(json.dumps(m.leaves_that_move(
                rc["readings"][a]["margins"], rc["readings"][b]["margins"]))), step)
            self.assertEqual(sorted(s["documents_whose_commodity_tokens_move"]), sorted(
                doc for doc in PINS["recount"]["documents"][a]
                if PINS["recount"]["documents"][a][doc] != PINS["recount"]["documents"][b][doc]), step)
            self.assertEqual(s["tests_counted_again"], rc["readings"][b]["tests_counted_on_this_layer"], step)
        for name, v in rc["along_the_path"].items():
            self.assertEqual(len(v["values"]), len(m.PATH), name)
            self.assertEqual(v["steps"], m.steps_of_move(*v["values"]), name)
            self.assertNotIn("the rest", v["steps"], name)
        beside = PINS["recount"]["beside"]                      # what the margins do not say, along the path
        along = rc["along_the_path"]
        lost = along["the early tokens that R744's margin counts as written with a lost element"]
        self.assertEqual(([lost["values"][0], lost["values"][-1]], lost["steps"]),
                         ([beside["lost_element"][0][0], beside["lost_element"][1][0]],
                          beside["lost_element_moves_at"]))
        rows = along["the rows whose site in the table is not the field's"]
        self.assertEqual(([rows["values"][0], rows["values"][-1]], rows["steps"]),
                         (beside["site_rows"], beside["site_rows_move_at"]))
        own = along["the early records by the field of the layer itself, and their commodity tokens"]
        self.assertEqual([own["values"][0], own["values"][-1]], beside["early_by_the_field"])
        self.assertTrue(own["steps"].startswith(m.STEPS[0]))    # the contexts move it first
        self.assertEqual(rc["notes"], m.r744_notes(mix, self.reading("pre_r746", count=False),
                                                   self.reading("current", count=False)))
        text = RESULTS.read_text(encoding="utf-8")
        for line in m.r744_lines(rc):
            self.assertIn(line + "\n", text, line[:60])
        self.assertIn(m.readers_line(self.data["field_readers"]) + "\n", text)
        self.assertEqual(self.data["field_readers"], json.loads(json.dumps(
            m.field_readers(self.r742, self.r710.r709))))

    def test_the_residue_recounts_control_is_r745s_committed_report(self):
        """R745's second reading of C13, recounted. r745_registered_c13() reads C13's row of R745's committed report
        (typed here: the layer, the statuses, the 71 words, 171 of 4,585, the legacy reader's 242 of 4,656).
        r745_residue_recount(), on made-up sides, gives each layer's count and shares and the side of the line of
        each, the slots that leave the core, enter it or stay in it with another token, the words set aside as
        slots of the core (on the control, and from layer to layer), how many of them stood in the legacy reader's
        residue, and the steps of every value; its lines name them. It stops on a control that is not the committed
        report's second reading (planted at four keys, two of them nested), on a layer whose listed words are not as
        many as R745's function counts, and where a token of the core goes from one position of a record and comes at
        another (by record and position that cannot be told from one slot at another place)."""
        m = self.mod
        reg = m.r745_registered_c13()
        self.assertEqual((reg["layer_sha256"], reg["verdict"], reg["status"], reg["legacy_status"],
                          reg["notation_status"], reg["criterion"]),
                         (R743_LAYER, "SYNOPSIS_REVISED", "TURNS_ON_NOTATION", "FAILS", "HOLDS_MOVED",
                          "residue_pct < 5"))
        c13 = reg["c13"]
        self.assertEqual((c13["notation_words"], c13["q"]["residue"], c13["everything_written"],
                          c13["legacy_by_the_capture"]),
                         (71, 171.0, 4585, {"residue": 242, "everything_written": 4656, "core_tokens": 250,
                                            "oo_moved": 8}))
        self.assertEqual(float(reg["criterion"].split("<")[1]), m.R745_LINE)

        def side(words, residue, all_, core, moved):
            return {"q": {"residue": float(residue), "residue_pct": 100.0 * residue / all_},
                    "notation_words": words, "everything_written": all_, "numerator_only_pct": 0.0,
                    "legacy_by_the_capture": {"residue": core - moved, "everything_written": all_ + words,
                                              "core_tokens": core, "oo_moved": moved}}

        # a made-up path: from the third layer on one slot has left the core and one has another token; from the
        # last layer but one on a slot has come and both readings stand over the line; the 71 words set aside are
        # the same slots of the core on every layer
        slots = [{"A #0": "X-Y", "B #2": "Z"}, {"A #0": "X"}, {"A #0": "X", "D #4": "Q"}]
        aside = {"C #1": "W-[?]", **{f"N{i} #0": "V-[?]" for i in range(70)}}
        made = [copy.deepcopy(c13), side(71, 170, 4584, 249, 8), side(71, 300, 4585, 379, 8)]
        n = len(m.PATH)
        which = [0, 0] + [1] * (n - 4) + [2, 2]
        sides = {t: [copy.deepcopy(made[i]), {**slots[i], **aside}, dict(aside)] for t, i in zip(m.PATH, which)}
        rc = m.r745_residue_recount({}, sides)
        self.assertEqual((rc["post_hoc"], rc["weight"], rc["control"], rc["line"], rc["registered"]),
                         (True, "none", {"layer": m.PATH[0], "holds": True}, m.R745_LINE,
                          json.loads(json.dumps(reg))))
        self.assertEqual(rc["layers"][m.PATH[0]], {
            "words_set_aside": 71, "residue": 171, "everything_written": 4585, "residue_pct": 100.0 * 171 / 4585,
            "under_the_line": True, "set_aside_from_the_legacy_residue": 71,
            "legacy": {"core_tokens": 250, "moved_by_r572": 8, "residue": 242, "everything_written": 4656,
                       "residue_pct": 100.0 * 242 / 4656, "under_the_line": False}})
        ws = rc["words_set_aside"]
        self.assertEqual((ws["on_the_control"], ws["the_same_slots_on_every_layer"],
                          ws["all_in_the_legacy_residue_on_every_layer"]), (dict(sorted(aside.items())), True, True))
        self.assertEqual(ws["steps"], {s: {"leave": {}, "enter": {}, "another_token": {}} for s in m.STEPS})
        self.assertIn("is_notation_word()", ws["rule"])
        self.assertEqual(rc["layers"][m.PATH[2]]["legacy"], {
            "core_tokens": 249, "moved_by_r572": 8, "residue": 241, "everything_written": 4655,
            "residue_pct": 100.0 * 241 / 4655, "under_the_line": False})
        self.assertEqual((rc["layers"][m.PATH[-1]]["under_the_line"], rc["layers"][m.PATH[-1]]["residue"]),
                         (False, 300))
        empty = {"leave_the_core": {}, "enter_the_core": {}, "stay_with_another_token": {}}
        want = {s: dict(empty) for s in m.STEPS}
        want[m.STEPS[1]] = {"leave_the_core": {"B #2": "Z"}, "enter_the_core": {},
                            "stay_with_another_token": {"A #0": ["X-Y", "X"]}}
        want[m.STEPS[n - 3]] = {"leave_the_core": {}, "enter_the_core": {"D #4": "Q"}, "stay_with_another_token": {}}
        self.assertEqual(rc["steps"], want)
        both = f"{m.STEPS[1]} + {m.STEPS[n - 3]}"
        along = rc["along_the_path"]
        self.assertEqual({k: v["steps"] for k, v in along.items()}, {
            "the words set aside": "unchanged", "the residue without them": both,
            "everything written without them": both + " (moves back)", "the legacy reader's core": both,
            "the legacy reader's residue": both, "everything written": both + " (moves back)",
            "under the line (without the words, the legacy reader)": m.STEPS[n - 3]})
        self.assertEqual(along["the residue without them"]["values"], [171, 171] + [170] * (n - 4) + [300, 300])
        self.assertEqual(along["under the line (without the words, the legacy reader)"]["values"],
                         [[True, False]] * (n - 2) + [[False, False]] * 2)
        self.assertIn(f"R745's registered verdict, {reg['verdict']}, and its status of C13, {reg['status']}, stand",
                      rc["sentence"])
        self.assertIn("no status is re-issued", rc["sentence"])
        lines = m.r745_lines(rc)
        self.assertIn(f"  {m.PATH[0]} (R743's layer, the control): 71 words set aside, residue 171 of 4585, 3.73%; the "
                      "legacy reader 242 of 4656, 5.20% (core 250, moved by R572 8)", lines)
        self.assertIn(f"  at {m.STEPS[0]} ({m.PATH[1]}): the core and the count are those of the layer before", lines)
        self.assertIn(f"  at {m.STEPS[1]} ({m.PATH[2]}): leave the core: B #2 Z; stay with another token: A #0 X-Y -> "
                      "X; 71 words set aside, residue 170 of 4584, 3.71%; the legacy reader 241 of 4655, 5.18% (core "
                      "249, moved by R572 8)", lines)
        self.assertIn(f"  at {m.STEPS[n - 3]} ({m.PATH[n - 2]}): enter the core: D #4 Q; 71 words set aside, residue "
                      "300 of 4585, 6.54%; the legacy reader 371 of 4656, 7.97% (core 379, moved by R572 8)", lines)
        self.assertIn("      the residue without them: " + " | ".join(
            str(x) for x in along["the residue without them"]["values"]) + f" ({both})", lines)
        self.assertEqual(lines[-1], "  " + rc["sentence"])
        self.assertIn(f"      the words set aside on that layer, 71 slots of the core by {ws['rule']} (record "
                      "#position token): " + ", ".join(f"{k} {v}" for k, v in sorted(aside.items())), lines)
        self.assertIn("      they are the same slots with the same tokens on every layer of the path: True; on every "
                      "layer all of them stand in the legacy reader's residue and none among the tokens that R572 "
                      "moves out of it: True", lines)
        # a word set aside that leaves the core on the last two layers, and one that R572 moves on the last
        other = copy.deepcopy(sides)
        for t in m.PATH[-2:]:
            other[t][0] = side(70, 301, 4586, 379, 8)
            del other[t][1]["N0 #0"], other[t][2]["N0 #0"]
        other[m.PATH[-1]][0]["legacy_by_the_capture"].update(core_tokens=380, oo_moved=10, residue=370)
        rc2 = m.r745_residue_recount({}, other)
        ws2 = rc2["words_set_aside"]
        self.assertEqual((ws2["the_same_slots_on_every_layer"], ws2["all_in_the_legacy_residue_on_every_layer"]),
                         (False, False))
        self.assertEqual(ws2["steps"][m.STEPS[n - 3]], {"leave": {"N0 #0": "V-[?]"}, "enter": {}, "another_token": {}})
        self.assertEqual([rc2["layers"][t]["set_aside_from_the_legacy_residue"] for t in m.PATH[-3:]], [71, 70, 69])
        self.assertIn(f"  at {m.STEPS[n - 3]} ({m.PATH[n - 2]}): leave the core: N0 #0 V-[?]; enter the core: D #4 Q; "
                      "of the words set aside, leave: N0 #0 V-[?]; 70 words set aside, residue 301 of 4586, 6.56%; the "
                      "legacy reader 371 of 4656, 7.97% (core 379, moved by R572 8)", m.r745_lines(rc2))
        for plant in (("notation_words",), ("everything_written",), ("legacy_by_the_capture", "residue"),
                      ("q", "residue_pct")):          # a control that is not the committed report, at any depth
            bad = copy.deepcopy(sides)
            node = bad[m.PATH[0]][0]
            for key in plant[:-1]:
                node = node[key]
            node[plant[-1]] += 1
            with self.assertRaises(SystemExit) as cm:
                m.r745_residue_recount({}, bad)
            self.assertIn("does not give C13's notation side of R745's committed report again", str(cm.exception))
            self.assertIn(plant[-1], str(cm.exception))
        bad = copy.deepcopy(sides)                    # the slots listed are not as many as the function counts
        del bad[m.PATH[1]][2]["N0 #0"]
        with self.assertRaises(SystemExit) as cm:
            m.r745_residue_recount({}, bad)
        self.assertIn(f"on {m.PATH[1]} R742's rule sets aside 70 slots of the core, and R745's function counts 71",
                      str(cm.exception))
        bad = copy.deepcopy(sides)                    # a slot that only moved to another position of its record
        for i, t in enumerate(m.PATH):
            bad[t][1]["E #1" if i < 2 else "E #2"] = "K"
        with self.assertRaises(SystemExit) as cm:
            m.r745_residue_recount({}, bad)
        self.assertIn(f"at {m.STEPS[1]} a token of the core goes from one position of a record and comes at another",
                      str(cm.exception))
        self.assertIn("{'E': ['K']}", str(cm.exception))
        bad = copy.deepcopy(sides)                    # two slots side by side that both move on by one place
        for i, t in enumerate(m.PATH):
            bad[t][1].update({"E #1": "K", "E #2": "L"} if i < 2 else {"E #2": "K", "E #3": "L"})
        with self.assertRaises(SystemExit) as cm:
            m.r745_residue_recount({}, bad)
        self.assertIn("{'E': ['K', 'L']}", str(cm.exception))
        self.assertEqual(m._moved_by_place_alone({"E #1": "K", "F #0": "L", "PHZb<47> #0": "*328"},
                                                 {"E #2": "K", "F #3": "M", "G #0": "L", "PHZb<47> #1": "*328"}, {}),
                         {"E": ["K"], "PHZb<47>": ["*328"]})
        self.assertEqual(m._moved_by_place_alone({"F #0": "L"}, {"G #0": "L"}, {}), {})
        for what, a, b, moved in (
                ("both by one place", {"E #1": "K", "E #2": "L"}, {"E #2": "K", "E #3": "L"}, ["K", "L"]),
                ("three in a row", {"E #1": "K", "E #2": "L", "E #3": "M"}, {"E #2": "K", "E #3": "L", "E #4": "M"},
                 ["K", "L", "M"]),
                ("both by two places", {"E #1": "K", "E #3": "L"}, {"E #3": "K", "E #5": "L"}, ["K", "L"]),
                ("exchanged", {"E #1": "K", "E #2": "L"}, {"E #1": "L", "E #2": "K"}, ["K", "L"]),
                ("a new token at one place", {"E #1": "K", "E #2": "L"}, {"E #1": "K", "E #2": "N"}, None),
                ("one goes and another comes", {"E #1": "K"}, {"E #4": "N"}, None)):
            x = m._slot_moves(a, b)
            self.assertEqual(m._moved_by_place_alone(x["leave"], x["enter"], x["another_token"]),
                             {"E": moved} if moved else {}, what)
        src = inspect.getsource(m.main)
        self.assertIn("rc745 = r745_residue_recount(paths)", src)
        self.assertIn("is not R712's D6", src)                  # the legacy count by the capture is held to R712's D6
        sides_src = inspect.getsource(m.r745_sides)
        self.assertIn("r745.notation_side(", sides_src)
        self.assertIn("m742.is_notation_word(", sides_src)
        self.assertLess(sides_src.index("m742.capture("), sides_src.index("r745.notation_side("))
        self.assertNotIn(".main(", sides_src)

    def test_the_residue_recount_uses_no_capture_of_a_failed_run(self):
        """r745_sides() with stand-ins for R745's and R742's modules (no run is made): a run cache inside the
        repository stops it before any capture is asked for; R742's own stop, a capture without the sandbox's
        manifest, a manifest that records an error and a capture without its results text each stop it, naming the
        layer; and with a good capture of every layer it returns, layer by layer, the notation side that R745's
        function gives for the same tag and file, the slots of the core by record and position, and those of them
        that the notation rule sets aside."""
        m = self.mod
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            asked, state = [], {"fault": None}

            def capture(stem, corpus, tag):
                asked.append(("capture", stem, str(corpus), tag))
                if state["fault"] == "raises":
                    raise RuntimeError("capture failed (a stand-in)")
                d = tmp / tag
                (d / "files").mkdir(parents=True, exist_ok=True)
                results = d / "files" / "results.txt"
                results.write_text("x", encoding="utf-8")
                (d / "manifest.json").write_text(json.dumps({"error": None}), encoding="utf-8")
                if state["fault"] == "no_manifest":
                    (d / "manifest.json").unlink()
                if state["fault"] == "error":
                    (d / "manifest.json").write_text(json.dumps({"error": "Traceback: a stand-in"}), encoding="utf-8")
                if state["fault"] == "no_results":
                    results.unlink()
                return {"dir": str(d), "results": results,
                        "slots": [{"rid": "A", "pos": 0, "raw": "X-[?]", "oo": 1},
                                  {"rid": "A", "pos": 1, "raw": "10", "oo": 0},
                                  {"rid": "A", "pos": 3, "raw": "Y-[?]", "oo": 0},
                                  {"rid": "B", "pos": 2, "raw": tag, "oo": 1}]}

            def notation_side(tag, corpus):
                asked.append(("side", str(corpus), tag))
                return {"c13": {"tag": tag}, "words": {}}

            fakes = {m.R745: types.SimpleNamespace(notation_side=notation_side),
                     m.R742_CLAIMS: types.SimpleNamespace(capture=capture, S572="r572_coverage_v3", RUNS_DIR=None,
                                                          is_notation_word=lambda raw: "[?]" in raw)}
            keep = m._load
            m._load = lambda name, rel: fakes[rel]
            paths = {t: tmp / f"{t}.json" for t in m.PATH}
            try:
                fakes[m.R742_CLAIMS].RUNS_DIR = m.ROOT / "data" / "intake" / "local" / "r742_runs"
                with self.assertRaises(SystemExit) as cm:
                    m.r745_sides(paths)
                self.assertIn("R742's run cache lies inside the repository", str(cm.exception))
                self.assertEqual(asked, [])                       # before any capture is asked for
                fakes[m.R742_CLAIMS].RUNS_DIR = tmp
                for fault, words in (("raises", "capture of R572's run on pre_r746 failed: RuntimeError"),
                                     ("no_manifest", "on pre_r746 holds no manifest of R712's sandbox"),
                                     ("error", "on pre_r746 was made from a run that failed: Traceback: a stand-in"),
                                     ("no_results", "on pre_r746 holds no results text of its run")):
                    state["fault"] = fault
                    del asked[:]
                    with self.assertRaises(SystemExit) as cm:
                        m.r745_sides(paths)
                    self.assertIn(words, str(cm.exception), fault)
                    self.assertEqual([a[0] for a in asked], ["capture"], fault)     # no side is read from it
                state["fault"] = None
                del asked[:]
                got = m.r745_sides(paths)
                self.assertEqual(list(got), list(m.PATH))
                for t in m.PATH:
                    self.assertEqual(got[t], [{"tag": f"r746_{t}"}, {"A #0": "X-[?]", "B #2": f"r746_{t}"},
                                              {"A #0": "X-[?]"}], t)        # a word outside the core is not set aside
                self.assertEqual(asked, [x for t in m.PATH for x in (
                    ("capture", "r572_coverage_v3", str(paths[t]), f"r746_{t}"), ("side", str(paths[t]), f"r746_{t}"))])
            finally:
                m._load = keep
        self.assertTrue(m._inside_the_repository(m.ROOT / "data" / "x"))
        self.assertFalse(m._inside_the_repository(Path(tempfile.gettempdir()) / "x"))

    def test_the_residue_recount_in_the_report(self):
        """The recount of R745's second reading of C13 that the adoption's report holds (after the chain): the
        control holds and is C13's row of R745's committed report; every layer's numbers are held to the arithmetic
        (the legacy reader's residue is its core without the tokens that R572 moves; everything written without the
        words is everything written less the words; the residue without them lies between the legacy residue less
        the words and the legacy residue; each share is its quotient; each side of the line is its share's); the
        legacy reader's count on R743's layer and on the new one is R712's D6 in the same report; the core's size
        moves by the slots that enter and leave; the words set aside are slots that this test finds on every layer
        as it builds it, as many as the registered report counts, the same on every layer and all in the legacy
        reader's residue, so that the count on the new layer is R712's D6 less the words; nothing moves at 'the
        rest'; the steps of every followed value are those its values give; and the results text holds the script's
        own lines for it. Not held here: that R572 has no other slot of its core with a lost sign on a layer after
        R743's (that is the capture's doing; the round's second review counted the words again with code of its own,
        from the captures of a build with the same text in every record)."""
        self.need_report()
        m, d = self.mod, self.data
        rc = d["r745_residue_recount"]
        self.assertEqual((rc["post_hoc"], rc["weight"], rc["control"], rc["line"]),
                         (True, "none", {"layer": "pre_r746", "holds": True}, m.R745_LINE))
        self.assertEqual(rc["registered"], json.loads(json.dumps(m.r745_registered_c13())))
        self.assertEqual((list(rc["layers"]), list(rc["steps"])), (list(m.PATH), list(m.STEPS)))
        first, reg = rc["layers"]["pre_r746"], rc["registered"]["c13"]
        self.assertEqual((first["words_set_aside"], first["residue"], first["everything_written"],
                          first["residue_pct"]),
                         (reg["notation_words"], reg["q"]["residue"], reg["everything_written"],
                          reg["q"]["residue_pct"]))
        for t, x in rc["layers"].items():
            leg = x["legacy"]
            self.assertEqual(leg["residue"], leg["core_tokens"] - leg["moved_by_r572"], t)
            self.assertEqual(x["everything_written"], leg["everything_written"] - x["words_set_aside"], t)
            self.assertTrue(leg["residue"] - x["words_set_aside"] <= x["residue"] <= leg["residue"], t)
            self.assertEqual(x["residue_pct"], 100.0 * x["residue"] / x["everything_written"], t)
            self.assertEqual(leg["residue_pct"], 100.0 * leg["residue"] / leg["everything_written"], t)
            self.assertEqual((x["under_the_line"], leg["under_the_line"]),
                             (x["residue_pct"] < m.R745_LINE, leg["residue_pct"] < m.R745_LINE), t)
        for t in ("pre_r746", "current"):
            d6, leg = d["r712"]["diagnostics"][t]["D6_residue_own_core"], rc["layers"][t]["legacy"]
            self.assertEqual([d6[k] for k in ("core_tokens", "oo_moved", "residue", "everything_written")],
                             [leg[k] for k in ("core_tokens", "moved_by_r572", "residue", "everything_written")], t)
            self.assertEqual(d6["criterion_met"], leg["under_the_line"], t)
        for step, a, b in zip(m.STEPS, m.PATH, m.PATH[1:]):
            s = rc["steps"][step]
            self.assertEqual(sorted(s), ["enter_the_core", "leave_the_core", "stay_with_another_token"], step)
            self.assertEqual(rc["layers"][b]["legacy"]["core_tokens"] - rc["layers"][a]["legacy"]["core_tokens"],
                             len(s["enter_the_core"]) - len(s["leave_the_core"]), step)
            self.assertFalse(set(s["leave_the_core"]) & set(s["enter_the_core"]), step)
            self.assertEqual(m._moved_by_place_alone(s["leave_the_core"], s["enter_the_core"],
                                                     s["stay_with_another_token"]), {}, step)
        self.assertFalse(any(rc["steps"][m.REST].values()))
        # the words set aside, which no other output holds for a layer but R743's: as many slots as R745's committed
        # report counts words; each is, on EVERY layer of the path as this test builds it, the token of its record
        # at its position, with a '[?]' and without a '+'; they are the same slots on every layer; and on every
        # layer all of them stood in the legacy reader's residue, so that the residue without them is that residue
        # less the words: on the new layer R712's D6, which R712's own run made, less the words listed here
        ws = rc["words_set_aside"]
        self.assertEqual(len(ws["on_the_control"]), reg["notation_words"])
        self.assertEqual(list(ws["steps"]), list(m.STEPS))
        self.assertFalse(any(x for s in ws["steps"].values() for x in s.values()))
        self.assertEqual((ws["the_same_slots_on_every_layer"], ws["all_in_the_legacy_residue_on_every_layer"]),
                         (True, True))
        for key, raw in ws["on_the_control"].items():
            rid, pos = key.rsplit(" #", 1)
            self.assertTrue("[?]" in raw and "+" not in raw, key)
            for t in m.PATH:
                self.assertEqual(self.dicts[t][rid]["transliteratedWords"][int(pos)], raw, (t, key))
        for t, x in rc["layers"].items():
            self.assertEqual(x["words_set_aside"], len(ws["on_the_control"]), t)
            self.assertEqual(x["set_aside_from_the_legacy_residue"], x["legacy"]["residue"] - x["residue"], t)
            self.assertEqual(x["residue"], x["legacy"]["residue"] - x["words_set_aside"], t)
        d6_new = d["r712"]["diagnostics"]["current"]["D6_residue_own_core"]
        self.assertEqual((rc["layers"]["current"]["residue"], rc["layers"]["current"]["everything_written"]),
                         (d6_new["residue"] - len(ws["on_the_control"]),
                          d6_new["everything_written"] - len(ws["on_the_control"])))
        along = rc["along_the_path"]
        for name, v in along.items():
            self.assertEqual(len(v["values"]), len(m.PATH), name)
            self.assertEqual(v["steps"], m.steps_of_move(*v["values"]), name)
            self.assertNotIn("the rest", v["steps"], name)
        for name, fn in (("the words set aside", lambda x: x["words_set_aside"]),
                         ("the residue without them", lambda x: x["residue"]),
                         ("everything written without them", lambda x: x["everything_written"]),
                         ("the legacy reader's core", lambda x: x["legacy"]["core_tokens"]),
                         ("the legacy reader's residue", lambda x: x["legacy"]["residue"]),
                         ("everything written", lambda x: x["legacy"]["everything_written"]),
                         ("under the line (without the words, the legacy reader)",
                          lambda x: [x["under_the_line"], x["legacy"]["under_the_line"]])):
            self.assertEqual(along[name]["values"], [fn(rc["layers"][t]) for t in m.PATH], name)
        self.assertEqual(len(along), 7)
        text = RESULTS.read_text(encoding="utf-8")
        for line in m.r745_lines(rc):
            self.assertIn(line + "\n", text, line[:60])

    def test_lines_at_the_rest(self):
        """lines_at_the_rest(), on made-up texts: two texts that are equal, or equal once a hash of an input is
        masked, are equal; a result that REST_LINES names may differ in the entry's line and there in the entry's
        number alone, which must be the two counts given; and the run stops on a line that the table does not name
        (in a result that it names, and in one that it does not), on an entry's line whose numbers are not the
        counts, on one that differs outside its number, and on the same lines in another order (in a result without
        an entry; and in the one that the table names, the entry's line at another place and two other lines
        exchanged). The table is this round's own: one entry, R555's census of the keys of the records."""
        m = self.mod
        self.assertEqual(list(m.REST_LINES), [("r712 r555_khania_tablet_archive", "record fields (census):")])
        (name, head), = m.REST_LINES
        spec = m.REST_LINES[(name, head)]
        self.assertEqual(re.findall(spec["number"], "site:1721, r710:533, xr710:9, r710:x"), ["533"])
        sha_a, sha_b = "a" * 64, "b" * 64
        census = "record fields (census): context:1721, r710:{}, site:1721"
        text = "head\n  corpus sha256 {}\n  " + census + "\nKH tablet contexts : LMIB 86, (none) 16\n"
        good = {name: (text.format(sha_a, 533), text.format(sha_b, 557)),
                "r712 other": ("one\ntwo " + sha_a + "\n", "one\ntwo " + sha_b + "\n"), "r711 r1": ("x = 1", "x = 1")}
        got = m.lines_at_the_rest(good, [533, 557], {"r712 none": "why"})
        self.assertEqual(got, {
            "compared": 3, "equal": ["r711 r1", "r712 other"], "annotated_records": [533, 557],
            "not_compared": {"r712 none": "why"},
            "differ": {name: [{"what": spec["what"], "last_path_layer": census.format(533),
                               "new_layer": census.format(557), "numbers": [533, 557]}]}})
        lines = m.rest_lines(got)
        self.assertEqual(len(lines), 2)
        self.assertIn(f"3 compared, 2 equal; with a line that differs: 1 ({name}), each such line named by REST_LINES; "
                      "the records that carry an annotation (the key 'r710'): 533 -> 557; not compared, having no "
                      "result on either layer: r712 none", lines[0])
        self.assertEqual(lines[1], f"  {name}: {spec['what']}: '{census.format(533)}' -> '{census.format(557)}'")
        self.assertIn("with a line that differs: 0 (none)", m.rest_lines(m.lines_at_the_rest({}, [1, 1], {}))[0])
        for what, texts, counts, words in (
                ("another line of the result that the table names",
                 {name: (text.format(sha_a, 533), text.format(sha_a, 557).replace("LMIB 86", "LMIB 87"))}, [533, 557],
                 "KH tablet contexts : LMIB 86"),
                ("a line of a result that the table does not name",
                 {"r712 other": (census.format(533), census.format(557))}, [533, 557], "r712 other is not the same"),
                ("the numbers are not the counts", {name: (text.format(sha_a, 533), text.format(sha_a, 557))},
                 [533, 558], "REST_LINES does not name what differs"),
                ("the line differs outside its number",
                 {name: (text.format(sha_a, 533), text.format(sha_a, 557).replace("site:1721", "site:1722"))},
                 [533, 557], "site:1722"),
                ("the same lines in another order", {"r711 r1": ("a\nb\n", "b\na\n")}, [1, 1],
                 "(the same lines in another order)"),
                ("the entry's line at another place",
                 {name: (census.format(533) + "\none\ntwo\n", "one\n" + census.format(557) + "\ntwo\n")},
                 [533, 557], "(the same lines in another order)"),
                ("two other lines exchanged beside the entry's line",
                 {name: (census.format(533) + "\none\ntwo\n", census.format(557) + "\ntwo\none\n")},
                 [533, 557], "(the same lines in another order)")):
            with self.assertRaises(SystemExit, msg=what) as cm:
                m.lines_at_the_rest(texts, counts, {})
            self.assertIn("R746's adoption stops:", str(cm.exception), what)
            self.assertIn(words, str(cm.exception), what)
            self.assertIn("add the line to that table of analysis/r746_current_corpus_adoption.py", str(cm.exception))

    def test_the_rest_in_the_report(self):
        """What the adoption's report holds of 'the rest' (after the chain): every result that the table of changed
        words compares on R743's layer and on the new one, and the four KU-RO rounds, compared whole on the last path
        layer and on the new one; the results that differ are those that REST_LINES names, each in its one line and
        there in the count of the records that carry an annotation, which is counted here on the two layers as this
        test builds them; no followed value moves there; and the results text holds the script's own lines for it."""
        self.need_report()
        m, d = self.mod, self.data
        rest = d["lines_at_the_rest"]
        self.assertEqual(rest["compared"], d["changed_words"]["files"] + len(m.SCRIPTS))
        self.assertEqual(rest["compared"], len(rest["equal"]) + len(rest["differ"]))
        self.assertFalse(set(rest["equal"]) & set(rest["differ"]))
        self.assertEqual(sorted(f for f in rest["equal"] if f.startswith("kuro ")),
                         sorted(f"kuro {rnd}" for rnd in m.SCRIPTS))
        self.assertEqual(rest["not_compared"], d["changed_words"]["not_compared"])
        annotated = [sum(1 for rec in x.values() if "r710" in rec) for x in (self.dicts[m.LAST], self.after)]
        self.assertEqual(rest["annotated_records"], annotated)
        self.assertEqual(annotated[0], sum(1 for rec in self.before.values() if "r710" in rec))   # as on R743's layer
        self.assertLess(annotated[0], annotated[1])
        self.assertEqual(sorted(rest["differ"]), sorted(f for f, _ in m.REST_LINES))   # what the run met, and no more
        for (f, head), spec in m.REST_LINES.items():
            (row,) = rest["differ"][f]
            self.assertEqual((row["what"], row["numbers"]), (spec["what"], annotated), f)
            for line, k in zip((row["last_path_layer"], row["new_layer"]), annotated):
                self.assertTrue(line.startswith(head), f)
                self.assertEqual(re.findall(spec["number"], line), [str(k)], f)
            self.assertEqual(re.sub(spec["number"], "#", row["last_path_layer"]),
                             re.sub(spec["number"], "#", row["new_layer"]), f)
        self.assertEqual(d["sources_of_moves"]["moves_at_the_rest"], [])
        text = RESULTS.read_text(encoding="utf-8")
        for line in m.rest_lines(rest):
            self.assertIn(line + "\n", text, line[:60])

    def test_r727s_report_on_the_new_layer(self):
        """R727's report on the new layer, which the adoption writes with its own two outputs: it is the file of the
        run that wrote the adoption's report (by the hash that the report records); the adoption's two comparisons
        are those of the committed reports, made again here; it names the new layer as its Linear A input and
        R727's registered pin beside it; and it keeps R727's licensing boundary (no Linear B glyph, no word in
        Linear B transliteration, no AB code)."""
        self.need_report()
        m, d = self.mod, self.data
        if d["r727"] is None or d["outputs_sha256"]["r727_report"] is None:
            self.skipTest("the adoption's report holds no comparison of R727 (its local inputs were absent)")
        text = m.OUT_R727.read_text(encoding="utf-8")
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), d["outputs_sha256"]["r727_report"])
        rep, old = json.loads(text), json.loads(m.R727_REPORT.read_text(encoding="utf-8"))
        r743 = json.loads(m.R743_R727.read_text(encoding="utf-8"))
        for key, ref in (("vs_registered", old), ("vs_r743_rerun", r743)):
            c = d["r727"][key]
            self.assertEqual(c, json.loads(json.dumps(m._A.r727_compare(ref, rep))), key)
            self.assertEqual((c["verdict_A"], c["verdict_B"]),
                             ([ref["verdict_A"], rep["verdict_A"]], [ref["verdict_B"], rep["verdict_B"]]), key)
        self.assertEqual(rep["local_inputs"]["repository_lf"][m.LA_PIN], d["layer_sha256"]["current"])
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][m.LA_PIN])
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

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
        self.assertEqual(d["kinds"], {t: [list(x) for x in v] for t, v in self.mod.kinds(self.r746).items()})
        self.assertEqual(d["invariants"], json.loads(json.dumps(self.inv)))
        self.assertEqual(d["sources_of_moves"]["moves_at_the_rest"], [])
        self.assertEqual(d["layer_sha256"], {"pre_r746": R743_LAYER, "current": self.mod.sha(self.mod.CURRENT)})
        self.assertEqual(d["decisions"], json.loads(json.dumps(self.r746.DECISIONS)))
        self.assertEqual(d["adopted"], "r746_dates_sites_phaistos_errata")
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
                self.assertEqual(self.mod._C.masked(x["text_before"]), self.mod._C.masked(x["text_after"]), f)
                if f.startswith("r712 "):                   # followed along the path, from R743's layer to the new one
                    self.assertEqual(x["path"]["steps"], self.mod.steps_of_move(*x["path"]["values"]), f)
                    self.assertEqual((x["path"]["values"][0], x["path"]["values"][-1]), (x["before"], x["after"]), f)
        # what R742's two tables do not see: the results that neither layer has, the values printed on a line (each
        # recorded line gives the recorded row again), and the sides by the fractions for a source on a grid
        self.assertEqual(d["changed_words"]["not_compared"], self.mod.NOT_COMPARED)
        self.assertLessEqual(set(d["changed_words"]["lines_in_another_order"]),
                             set(d["changed_words"]["files_that_differ"]))
        self.assertEqual(pa["grids"], self.mod.P_GRIDS)
        # a source on a grid is read by its fractions wherever its two texts differ, also where no p of it does (on
        # this layer R528's text differs in two counts of tokens and in no p: none compared, none found)
        self.assertEqual(sorted(pa["exact"]),
                         sorted(f for f in pa["grids"] if f in d["changed_words"]["files_that_differ"]))
        for f in pa["exact"]:
            if f not in pa["compared"]:
                self.assertEqual((pa["exact"][f]["found"], pa["exact"][f]["printed_and_not_exact"]), ([], []), f)
        for f, on in pa["printed_on_a_line"].items():
            for x in on:
                self.assertTrue(x["before"] in x["on"] or x["after"] in x["on"], f)
                (again,) = [y for y in self.mod._B.p_on_a_line(x["text_before"], x["text_after"])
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
                ex_again = self.mod._B.p_across_exact(x["text_before"], x["text_after"], ex["grid"])
                (again,) = [y for y in ex_again["found"] + ex_again["printed_and_not_exact"]
                            if y["p_index"] == x["p_index"]]
                self.assertEqual((again["exact"], again["across"]), (x["exact"], x["across"]), f)
        # the numbers that the pattern does not read: each recorded pair of lines gives the recorded number again, a
        # number under a name is in NAMED_NUMBERS and one without a name in UNNAMED_NUMBERS, and a p among them is
        # followed along the path
        un = pa["unread"]
        self.assertLessEqual(set(un["found"]), set(un["compared"]))
        self.assertLessEqual(set(un["printed_on_a_line"]), set(un["compared"]))
        keys, names = set(), set()
        both = ([(f, v, self.mod._B.numbers_unread_across) for f, v in un["found"].items()]
                + [(f, v, self.mod._B.numbers_unread_on_a_line) for f, v in un["printed_on_a_line"].items()])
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
        for name, path in (("before_r746.json", REPORT / "before_r746.json"),
                           ("r746_module", ROOT / "analysis" / "r746_dates_sites_phaistos_errata.py"),
                           ("manifest", self.mod.MANIFEST), ("r744_report", self.mod.R744_REPORT),
                           ("r744_after_the_run_report", self.mod.R744_AFTER_REPORT),
                           ("r745_report", self.mod.R745_REPORT)):
            self.assertEqual(d["input_hashes"][name], self.mod.text_sha(path), name)
        self.assertEqual(sorted(d["input_hashes"]), ["before_r746.json", "manifest", "r744_after_the_run_report",
                                                     "r744_report", "r745_report", "r746_module"])

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are the committed reports' (regenerated on the new layer, R714 by
        --refresh-corrections r746), and before it the snapshot's; the moved sets are recomputed from the committed
        reports against the snapshot; R714 keeps its one mark, and its code does not change in this round."""
        self.need_report()
        d, prev = self.data, self.prev
        r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
        r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
        r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
        r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(d["r711"]["verdict"], [prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(d["r712"]["verdict"], [prev["r712"]["verdict"], r712["verdict"]])
        for rep in (r711, r712, r713):
            self.assertEqual(rep["input_hashes"]["current"], d["layer_sha256"]["current"])
        lab_now = {r["round"]: r["labels_current"] for r in r711["rows"]}
        self.assertEqual(d["r711"]["labels_moved"],
                         sorted(x for x, v in lab_now.items() if prev["r711"]["labels_current"].get(x) != v))
        for r in r711["rows"]:
            old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(r["round"], [])}
            new = {p: b for p, _, b in r["moved_p_or_power"]}
            vals = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
            n = [prev["r711"]["n_moved"].get(r["round"]), r["n_moved"]]
            self.assertEqual(d["r711"]["numbers_moved"].get(r["round"]),
                             {"n_moved": n, "values": vals} if vals or n[0] != n[1] else None, r["round"])
        self.assertNotEqual(r711["fingerprint"], prev["r711"]["fingerprint"])      # it moves with the layer
        rows = {r["id"]: {"status": r["status"], "current": r["current"]} for r in r712["rows"]}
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
            for side, rep in (("current", r712), ("pre_r746", prev["r712"])):
                self.assertEqual(d["r712"]["diagnostics"][side][key],
                                 rep["post_hoc"][key] if whole else rep["post_hoc"][key]["current"], (side, key))
        self.assertEqual(d["r712"]["diagnostics_moved"],
                         sorted(k for k in self.mod.D_SOURCES if d["r712"]["diagnostics"]["pre_r746"][k]
                                != d["r712"]["diagnostics"]["current"][k]))
        now713 = {"X1_w_findspot_0": r713["X1"]["w_findspot_0"], "X2_current": r713["X2"]["current"],
                  "X3_current": r713["X3"]["current"]}
        self.assertEqual(d["r713"]["moved"],
                         {x: [prev["r713"][x], v] for x, v in now713.items() if prev["r713"][x] != v})
        self.assertEqual(prev["r713"]["X1_w_findspot_0"], now713["X1_w_findspot_0"])      # X1 runs on the baseline
        self.assertEqual(r714["corrections_refreshed_by"], "r746")
        for rel in ("reports/r712/synopsis_recheck.json", "reports/r713/inventory_corrections.json"):
            self.assertEqual(r714["input_hashes"][rel], self.mod.text_sha(ROOT / rel), rel)     # refreshed from these
        rec = d["r714"]
        self.assertEqual(rec["marks"], r714["downgrades_marked"])
        self.assertTrue(rec["marks_as_before"])
        self.assertEqual([x["round"] for x in rec["marks"]], ["R525"])
        self.assertEqual(rec["counts"]["important_results_that_hold"],
                         [prev["r714"]["important_results_that_hold"], r714["important_results_that_hold"]])
        self.assertEqual(rec["counts"]["downgraded"], [prev["r714"]["downgraded"], r714["downgraded"]])
        col = rec["column"]
        self.assertEqual(sorted(col["by_marks_alone"] + col["with_values"]), col["moved"])
        # R714's code is the committed one: the column's moves are the layer's (R712's and R713's values) or the mark's
        try:
            committed = subprocess.run(["git", "-C", str(ROOT), "show", f"{self.mod.SNAPSHOT_REV}:{self.mod.R714}"],
                                       capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        now = (ROOT / self.mod.R714).read_bytes().replace(b"\r\n", b"\n")
        code = [x for x in now.split(b'"""', 2)[2:]]                      # everything after the module's docstring
        self.assertEqual(code, [x for x in committed.replace(b"\r\n", b"\n").split(b'"""', 2)[2:]])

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
        self.assertEqual(results.count(self.mod._C.carried_line(said_nowhere, None) + "\n"), 1)
        self.assertEqual(results.count("CARRIED  "), 1)
        self.assertEqual(self.data["kept_from_the_report_on_disk"], {"r727": False, "rescore": False})
        self.assertIsNotNone(self.data["r727"])
        self.assertIsNotNone(self.data["rescore"])
        files = self.mod._C.CARRIED
        on_disk = {k: json.loads((ROOT / rep).read_text(encoding="utf-8")) for k, (rep, _res) in files.items()}
        try:
            at_head = self.mod._C.committed_fingerprints()
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("git is not available")
        now = self.mod._C.carried_forward(
            on_disk, {k: (ROOT / res).read_text(encoding="utf-8") for k, (_rep, res) in files.items()}, at_head)
        self.assertEqual([k for k, v in now.items() if v["unborne"]], [])

    def test_results_text_prints_what_the_report_holds(self):
        """The adoption's results file is the text of the run that wrote its report (by the hash of the text that
        the report records), and says what the report holds. Built again here from the report, line for line: the
        path; each moved value of R711's rounds, of its diagnostic on R703 and of R712's claims and diagnostics, with
        its values along the path and its steps; the KU-RO rounds; R727's census; every line of the changed words;
        the counts of the table of p-values, the values printed on a line, R528's fractions, and the two lists of
        the numbers that the pattern does not read (each by the script's own unread_line()); the two recounts and
        the block on 'the rest' have their own tests. Held by the hash alone, and not built again: the summary lines
        (LAYER, WORDS, R711 to R714, R699, R525, R727's and the rescoring's past their first words, CONSUMERS,
        TRANSLATEDWORDS)."""
        self.need_report()
        text, d = RESULTS.read_text(encoding="utf-8"), self.data
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), d["outputs_sha256"]["results_text"])
        self.assertIn("PATH     " + " | ".join(f"{t} {s[:12]}..." for t, s in d["path"]["layers_sha256"].items()), text)
        src, fmt = d["sources_of_moves"], self.mod._A._v
        for rnd, v in src.get("r711", {}).items():
            self.assertIn(f"  R711 {rnd}: labels {v['labels']['steps']}; values moved "
                          + " | ".join(str(x) for x in v["n_moved"]["values"]) + f"; by value ({len(v['values'])}): "
                          + ", ".join(f"{p} {x['steps']}" for p, x in v["values"].items()) + "\n", text, rnd)
        for p, v in src.get("r711_r703_diagnostic", {}).items():
            self.assertIn(f"  R711's diagnostic on R703 {p}: " + " | ".join(fmt(y) for y in v["values"])
                          + f" -> {v['steps']}\n", text, p)
        for cid, vals in src.get("r712", {}).get("claims", {}).items():
            for x, v in vals.items():
                self.assertIn(f"  R712 {cid} {x}: " + " | ".join(fmt(y) for y in v["values"])
                              + f" -> {v['steps']}; carried by {v['carriers'] or 'none'}\n", text, (cid, x))
        for dg, v in src.get("r712", {}).get("diagnostics", {}).items():
            self.assertIn(f"  R712 {dg} -> {v['steps']}\n", text, dg)
        self.assertIn("KU-RO    results files identical on R743's layer and on the new one: "
                      + ", ".join(f"{rnd.upper()} {'yes' if same else 'NO'}"
                                  for rnd, same in d["kuro_identical_pre_vs_current"].items()), text)
        if d["kept_from_the_report_on_disk"] == {"r727": False, "rescore": False}:
            self.assertIn("R727     against R743's re-run: verdict A ", text)
            self.assertIn("RESCORE  held-out documents whose gold moves with R746: ", text)
            cw727 = d["r727"]["census_words_along_the_path"]        # the same count need not be the same words
            self.assertIn("         R727's census of Linear A words along the path: "
                          + " | ".join(str(v) for v in cw727["values"]) + f" ({cw727['steps']})", text)
            self.assertEqual(cw727["steps"], self.mod.steps_of_move(*cw727["values"]))
            self.assertEqual(len(cw727["values"]), len(self.mod.PATH))
        for f, v in d["changed_words"]["lines"].items():
            for x in v:
                want = (f"  {f}: on the new layer alone: '{x['after']}'" if x["before"] is None else
                        f"  {f}: on R743's layer alone: '{x['before']}'" if x["after"] is None else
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
                self.assertIn(self.mod._B.unread_line(f, x), text)
                self.assertIn(x["what"], self.mod._B.unread_line(f, x))
        for f, items in un["printed_on_a_line"].items():
            for x in items:
                self.assertIn(self.mod._B.unread_line(f, x) + f"; across as printed: {x['across'] or 'no'}", text)

    def test_p_values_across_pins(self):
        """The p-values across a line that the chain's report holds: [before, after, the steps at which it moves]. The
        steps are there where the script follows the value along the path (a source of R712) and None where it does
        not (a round of R711, whose seed-0 values the report follows under 'sources_of_moves': PINS_DERIVED)."""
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
        """The step of each followed value, by its place in the report, the lines of the changed words, the lines at
        another place, the p-values printed on a line and R528's by its fractions, and the numbers that the pattern
        does not read (across a line; compared; printed on a line), as the documents state them: the report's, by
        derived()."""
        if not PINS_FILLED or not PINS_DERIVED:
            self.skipTest("PINS_DERIVED is not filled until the lead fills it from the report after the chain")
        self.need_report()
        got = json.loads(json.dumps(derived(self.data), ensure_ascii=False))
        self.assertEqual(sorted(got), sorted(PINS_DERIVED))
        for key, want in PINS_DERIVED.items():
            self.assertEqual(got[key], json.loads(json.dumps(want, ensure_ascii=False)), key)
        # controls of steps_by_place(): it reads every 'steps' string below a node with the keys that lead to it, so
        # that two values that changed places give another digest
        node = {"a": {"steps": "x", "values": [1, 2]}, "b": [{"steps": "y"}, {"steps": "x"}], "steps": ["no string"]}
        self.assertEqual(steps_by_place(node), {"a": "x", "b/0": "y", "b/1": "x"})
        self.assertNotEqual(steps_by_place(node), steps_by_place({**node, "b": node["b"][::-1]}))
        self.assertEqual(steps_by_place({"steps": "x", "c": {"d": {"steps": "z"}}}), {".": "x", "c/d": "z"})


if __name__ == "__main__":
    unittest.main()
