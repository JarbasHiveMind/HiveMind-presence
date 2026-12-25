"""Compare the README and docs/ with the source. Standard library only."""
import ast
import json
import re
import shlex
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "hivemind_presence"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def check(what, documented, actual):
    print(f"compared {what}")
    if documented != actual:
        errors.append(f"{what}: pages say {documented!r}, source says {actual!r}")


def module(name):
    return ast.parse((PKG / f"{name}.py").read_text())


def cls(mod, name):
    return next(n for n in module(mod).body if isinstance(n, ast.ClassDef) and n.name == name)


def func(body, name):
    return next(n for n in body if isinstance(n, ast.FunctionDef) and n.name == name)


def defaults(function):
    """{argument: default source}; None for a required argument. Skips self."""
    args = function.args.args[1:]
    values = [None] * (len(args) - len(function.args.defaults)) + list(function.args.defaults)
    return {a.arg: None if v is None else ast.literal_eval(v) for a, v in zip(args, values)}


def table(page, name):
    """Rows of the table that follows <!-- table: name -->, without backticks."""
    lines = (ROOT / page).read_text().split(f"<!-- table: {name} -->\n", 1)[1].splitlines()
    rows = []
    for line in lines[2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip().replace("`", "") for cell in line.strip("|").split("|")])
    return rows


# the command line options
options = {}
for node in module("scripts").body:
    if not isinstance(node, ast.FunctionDef):
        continue
    decorators = [d for d in node.decorator_list if isinstance(d, ast.Call)]
    command = [k.value.value for d in decorators if d.func.attr == "command"
               for k in d.keywords if k.arg == "name"]
    if not command:
        continue
    options[command[0]] = {}
    for d in reversed(decorators):
        if d.func.attr != "option":
            continue
        kw = {k.arg: k.value for k in d.keywords}
        options[command[0]][d.args[0].value] = (kw["type"].id, str(kw["default"].value))
for name in ("announce", "scan"):
    documented = {r[0]: (r[1], r[2]) for r in table("docs/command-line.md", name)}
    check(f"options of {name}", documented, options[name])

# the Python signatures
signatures = {
    "LocalPresence": defaults(func(cls("presence", "LocalPresence").body, "__init__")),
    "LocalDiscovery": defaults(func(cls("discovery", "LocalDiscovery").body, "__init__")),
    "connect": defaults(func(cls("devices", "HiveMindNode").body, "connect")),
}
for name, actual in signatures.items():
    documented = {r[0]: None if r[1] == "required" else ast.literal_eval(r[1])
                  for r in table("docs/python.md", name)}
    check(f"arguments of {name}", documented, actual)

properties = [n.name for n in cls("devices", "HiveMindNode").body
              if isinstance(n, ast.FunctionDef) and n.decorator_list]
check("properties of HiveMindNode",
      sorted(r[0] for r in table("docs/python.md", "HiveMindNode")), sorted(properties))

timeout = defaults(func(cls("discovery", "LocalDiscovery").body, "scan"))["timeout"]
check("default of scan()",
      re.findall(r"`scan\(timeout=(\d+)\)` \|", (ROOT / "docs/python.md").read_text()),
      [str(timeout)])

# the transports
ssdp = {n.targets[0].id: n.value.value for n in module("ssdp").body
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)}
upnp_source = (PKG / "upnp_server.py").read_text()
server = func(cls("upnp_server", "UPNPHTTPServer").body, "__init__")
paths = dict(re.findall(r"self\.server\.(\w+)_xml_path = ['\"]([\w.]+)['\"]", upnp_source))
expected = {
    "SSDP multicast group": ssdp["SSDP_ADDR"],
    "SSDP UDP port": str(ssdp["SSDP_PORT"]),
    "HTTP TCP port": str(defaults(server)["upnp_port"]),
    "Description file": "/" + paths["device"],
    "Service description file": "/" + paths["scpd"],
    "SSDP search target": "upnp:<service type>"
    if "f'upnp:{self.upnp.service_type}'" in upnp_source else None,
    "Model name": re.search(r"<modelName>(\w+)</modelName>", upnp_source).group(1),
    "Service type in the description": re.search(
        r"<serviceType>(.+?)\{", upnp_source).group(1) + "<service type>",
}
check("UPnP values", dict(table("docs/transports.md", "upnp")), expected)

zero_init = func(cls("zero", "ZeroConfAnnounce").body, "__init__")
info = next(n for n in ast.walk(zero_init)
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "ServiceInfo")
record = next(k.value for k in info.keywords if k.arg == "properties")
check("mDNS properties", sorted(r[0] for r in table("docs/transports.md", "mdns")),
      sorted(key.value for key in record.keys))
check("mDNS service type",
      re.findall(r"service of type `([^`]+)`", (ROOT / "docs/transports.md").read_text()),
      [info.args[0].value])

# the install lines, the commands and the Python examples
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
check("console script", list(project["scripts"]), ["hivemind-presence"])
check("zeroconf is not a dependency",
      [d for d in project["dependencies"] if d.startswith("zeroconf")], [])

exported = {a.name for n in module("__init__").body if isinstance(n, ast.ImportFrom)
            for a in n.names}
for page in PAGES:
    text = page.read_text()
    rel = page.relative_to(ROOT)
    for lang, block in re.findall(r"^```(\w+)\n(.*?)^```", text, re.S | re.M):
        if lang == "bash":
            for line in block.splitlines():
                words = shlex.split(line, comments=True)
                if words[:1] != ["hivemind-presence"]:
                    continue
                flags = {w for w in words[2:] if w.startswith("--")}
                unknown = flags - set(options.get(words[1], {}))
                check(f"{rel}: {line.strip()}",
                      (words[1] in options, sorted(unknown)), (True, []))
        elif lang == "json":
            json.loads(block)
            print(f"compared {rel}: JSON block parses")
        elif lang == "python":
            tree = ast.parse(block)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module == "hivemind_presence":
                    check(f"{rel}: imports",
                          [a.name for a in node.names if a.name not in exported], [])
                elif isinstance(node, ast.Call) and getattr(node.func, "id", "") in (
                        "LocalPresence", "LocalDiscovery"):
                    check(f"{rel}: arguments of {node.func.id}",
                          [k.arg for k in node.keywords
                           if k.arg not in signatures[node.func.id]], [])

for error in errors:
    print("FAIL", error)
print(f"pages: {len(PAGES)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
