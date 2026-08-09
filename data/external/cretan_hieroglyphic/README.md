# Cretan Hieroglyphic external layer

`linear0/` is a git submodule pinned to a public secondary explorer. It is a
discovery surface, not an authoritative CHIC edition. Its raw custom-font glyph
strings may be used as stable secondary sign-group identifiers; its
Linear-A-style syllabic labels are retained only as editorial annotations and
must never be used as independent phonetic evidence.

Initialise and derive the local raw-sign tables with:

```bash
git submodule update --init data/external/cretan_hieroglyphic/linear0
python tools/import_cretan_hieroglyphic.py
```

The generated `derived/` directory is ignored. Authoritative document and sign
records belong under `data/canonical/cretan_hieroglyphic/` only after the CHIC
validator passes.
