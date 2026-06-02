"""Sanity-check Cliff's delta sign: a clearly-greater than b -> +ve."""
import sys
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r497", "E:/OneDrive/Coding/LinA/analysis/r497_hapax_characterization.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
a = [3, 4, 5, 6, 7]   # clearly larger
b = [1, 2, 3]
print("a>b expect +ve:", m.cliffs_delta(a, b))   # should be near +1
print("b<a expect -ve:", m.cliffs_delta(b, a))
print("equal expect 0:", m.cliffs_delta([2,2,2],[2,2,2]))
print("overlap:", m.cliffs_delta([1,2,3,4],[2,3,4,5]))
