import os
import sys
import pathlib

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = str(pathlib.Path(__file__).parent / ".cfg")
os.environ["APPDATA"] = str(pathlib.Path(__file__).parent / ".cfg")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
