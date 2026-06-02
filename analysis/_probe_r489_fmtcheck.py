"""Static check: find w("...%d...") single-arg calls lacking a bound % operator."""
import re, ast
src = open(r"E:/OneDrive/Coding/LinA/analysis/r489_robustness_audit.py", encoding="utf-8").read()
tree = ast.parse(src)
issues = []
for node in ast.walk(tree):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "w" and len(node.args) == 1
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)):
        s = node.args[0].value
        bare = re.findall(r"%[-+ #0]*\d*\.?\d*[diouxXeEfFgGcrsa]", s)
        if bare:
            issues.append((node.lineno, bare, s[:70]))
for ln, bare, s in issues:
    print(ln, bare, repr(s))
print("TOTAL single-arg w() with unbound conversion:", len(issues))
