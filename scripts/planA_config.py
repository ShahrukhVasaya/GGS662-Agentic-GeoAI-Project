"""Read 05_PlanA/config.ini. All paths in the config are relative to the 05_PlanA folder.
The 05_PlanA root is located as the parent of this scripts/ folder, so no absolute path is stored anywhere."""
import configparser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # 05_PlanA
CFG_FILE = ROOT / "config.ini"


def load():
    c = configparser.ConfigParser(inline_comment_prefixes=None)
    c.optionxform = str                                 # keep key case (file names)
    if not c.read(CFG_FILE, encoding="utf-8"):
        raise FileNotFoundError(CFG_FILE)
    return c


CFG = load()


def path(rel):
    """Resolve a config-relative path against 05_PlanA."""
    return (ROOT / rel).resolve()


def p(key):
    return path(CFG["paths"][key])


def floats(section, key):
    return [float(v) for v in CFG[section][key].split(",")]


def las_files():
    d = p("pc_dir")
    return [d / f.strip() for f in CFG["point_cloud"]["files"].split(",")]


def windows():
    """{window_id: dict(site, x0, y0, size, crowns Path)} for every [window:*] section."""
    out = {}
    for s in CFG.sections():
        if s.startswith("window:"):
            w = CFG[s]
            out[s.split(":", 1)[1]] = dict(site=w["site"], x0=float(w["x0"]), y0=float(w["y0"]),
                                           size=float(w["size"]), crowns=path(w["crowns"]),
                                           role=w.get("role", ""))
    return out


def rel(pth):
    """Path written in logs: relative to 05_PlanA when possible, else as resolved (for source data outside)."""
    pth = Path(pth).resolve()
    try:
        return pth.relative_to(ROOT).as_posix()
    except ValueError:
        return str(pth)
