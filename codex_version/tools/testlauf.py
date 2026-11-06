"""Stiller Testlauf mit Zeilenabdeckung ausschließlich für die Zweitfassung."""
import dis
import json
import logging
from pathlib import Path
import os
import trace
import types
import unittest

LOG = logging.getLogger(__name__)
BASIS = Path(__file__).resolve().parents[1]


def kodezeilen(kode):
    zeilen = {zeile for _, zeile in dis.findlinestarts(kode) if zeile > 0}
    for wert in kode.co_consts:
        if isinstance(wert, types.CodeType):
            zeilen.update(kodezeilen(wert))
    return zeilen


def main():
    if os.environ.get('QT_QPA_PLATFORM') != 'offscreen' or os.environ.get('CWB_STILL') != '1':
        raise RuntimeError('Ausschließlich tools/tests_still.sh verwenden.')
    logging.basicConfig(filename=BASIS / '.testlauf' / 'fehler.log',
                        level=logging.WARNING, encoding='utf-8')
    suite = unittest.defaultTestLoader.discover(str(BASIS), pattern='test_*.py')
    messung = trace.Trace(count=True, trace=False)
    ergebnis = messung.runfunc(unittest.TextTestRunner(verbosity=2).run, suite)
    zaehler = messung.results().counts
    bericht = {}
    for pfad in sorted(BASIS.glob('*.py')):
        if pfad.name.startswith('test_') or pfad.name == '__init__.py':
            continue
        zeilen = kodezeilen(compile(pfad.read_text(encoding='utf-8'), str(pfad), 'exec'))
        besucht = {zeile for datei, zeile in zaehler if datei == str(pfad)}
        # Die Suite wird vor dem Messen geladen; Modulinitialisierung zählt nicht.
        import ast
        baum = ast.parse(pfad.read_text(encoding='utf-8'))
        for knoten in baum.body:
            if not isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                zeilen.difference_update(range(knoten.lineno, knoten.end_lineno + 1))
            else:
                zeilen.discard(knoten.lineno)
                if isinstance(knoten, ast.ClassDef):
                    for kind in knoten.body:
                        if not isinstance(kind, ast.FunctionDef):
                            zeilen.difference_update(range(kind.lineno, kind.end_lineno + 1))
                        else:
                            zeilen.discard(kind.lineno)
        abgedeckt = zeilen & besucht
        bericht[pfad.name] = {'zeilen': len(zeilen), 'besucht': len(abgedeckt),
                              'prozent': round(100 * len(abgedeckt) / max(1, len(zeilen)), 1),
                              'fehlend': sorted(zeilen - besucht)}
    (BASIS / '.testlauf' / 'abdeckung.json').write_text(
        json.dumps(bericht, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return 0 if ergebnis.wasSuccessful() else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception:
        LOG.exception('Testlauf konnte nicht abgeschlossen werden.')
        raise
