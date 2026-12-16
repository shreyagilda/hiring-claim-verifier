"""Run from repo root:  PYTHONPATH=backend python eval/run_eval.py"""
from app.evaluation import curve, run

r = run(0.75)
print(f"Cases: {r['cases']}  Accuracy: {r['accuracy']:.0%}  False-supported: {r['false_supported_rate']:.0%}")
print(f"Coverage: {r['coverage']:.0%}  Error on answered: {r['error_on_answered']:.0%}\nFailures:")
for f in r["failures"]:
    print(f"  #{f['id']} [{f['tag']}] truth={f['truth']} predicted={f['predicted']}")
print("\nAbstention curve:")
for x in curve():
    print(f"  {x['threshold']:.2f}  coverage={x['coverage']:.0%}  error={x['error_on_answered']:.0%}")
