import pathlib, re, sys
prev, n1, t1, n2, t2, comment = sys.argv[1:7]
root = pathlib.Path.home() / "workspace/ai-automation-toolkit-src"
p = root / "automation_toolkit.py"; s = p.read_text()
m = re.search(r'__version__ = "(\d+)\.(\d+)\.(\d+)"', s); cur=m.group(0)
nxt = f'__version__ = "{m.group(1)}.{int(m.group(2))+1}.0"'
def fn(name,title):
    base=name[:-5]
    return f'''
def {name}(owner: str) -> dict:
    """{title} assistant."""
    return _simple_plan(
        "{base}", owner,
        ["help, dignity, accessibility",
         "person decides, privacy first",
         "call responsible and safe stop"],
        "Dignity and safety first.")
'''
code = f"\n# {comment}\n" + fn(n1,t1) + fn(n2,t2) + "\n"
anchor = "\nfor _name, _fn, _cat, _desc in ["
if f"def {n1}" not in s:
    s = s.replace(anchor, code + anchor, 1)
    lines=s.splitlines(True); out=[]
    for line in lines:
        out.append(line)
        if f'("{prev}",' in line:
            out.append(f'    ("{n1}", {n1}, "real-life", "{t1}"),\n')
            out.append(f'    ("{n2}", {n2}, "real-life", "{t2}"),\n')
    s=''.join(out).replace(cur,nxt,1); p.write_text(s)
    pp=root/"pyproject.toml"
    pp.write_text(re.sub(r'version = "\d+\.\d+\.\d+"', nxt.replace("__version__","version"), pp.read_text(), count=1))
tp=root/"tests/test_automation_toolkit.py"; ts=tp.read_text()
if f"    {n1}," not in ts:
    ts=ts.replace(f"    {prev},", f"    {prev},\n    {n1},\n    {n2},",1)
    cls='Test'+''.join(w.capitalize() for w in n1.split('_')[:3])
    ts+=f'''

class {cls}(unittest.TestCase):
    def test_{n1}(self):
        self.assertTrue({n1}("GLOBAL")["ok"])
        self.assertTrue({n2}("GLOBAL")["ok"])
'''
    tp.write_text(ts)
print(nxt)
