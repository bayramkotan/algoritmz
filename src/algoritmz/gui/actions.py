"""What the main window does with files: export (PDF, PNG, SVG, GIF, MP4), sessions, recent files and updates."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox, QProgressDialog

from .. import __version__
from ..core import topics
from ..core.i18n import ui
from ..settings import add_recent
from . import export as ex

RELEASES = "https://github.com/bayramkotan/algoritmz/releases"
ISSUES = "https://github.com/bayramkotan/algoritmz/issues"


def vtuple(v: str):
    out = []
    for part in v.split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out)


class _Bridge(QObject):
    latest = Signal(str, str, bool)       # version, error, quiet
    installed = Signal(bool, str)         # ok, output


class ActionsMixin:
    """Mixed into MainWindow; uses self.s (settings), self.topic, self.lang, self.trace, self.views, self.player."""

    def _init_bridge(self) -> None:
        self._bridge = _Bridge()
        self._bridge.latest.connect(self._update_result)
        self._bridge.installed.connect(self._install_result)

    # ================================================================== export
    def _save_name(self, title: str, name: str, filt: str) -> str:
        start = str(Path(self.s.get("last_dir") or Path.home()) / name)
        path, _ = QFileDialog.getSaveFileName(self, title, start, filt)
        if path:
            self.s["last_dir"] = str(Path(path).parent)
            self.s.save()
        return path

    def _done(self, path: str) -> None:
        self.statusBar().showMessage(ui(self.lang, "export_done", f=path), 6000)

    def _stamp(self) -> str:
        return f"algoritmz-{self.topic}-{self.player.index + 1:03d}"

    def _progress(self, title: str):
        dlg = QProgressDialog(title, None, 0, 100, self)
        dlg.setWindowModality(Qt.WindowModality.WindowModal)
        dlg.setMinimumDuration(200)
        dlg.setValue(0)

        def step(k, n):
            dlg.setValue(int(100 * k / max(1, n)))
            QApplication.processEvents()
        return dlg, step

    def _export_palette(self, view, light: bool):
        from .theme import Palette
        old = view.pal
        if light:
            view.pal = Palette("paper")
        return old

    def export_png(self) -> None:
        path = self._save_name(ui(self.lang, "export_png"), self._stamp() + ".png", "PNG (*.png)")
        if path:
            ex.save_png(self.views[self.topic], self.player.index, path, int(self.s.get("export_scale", 2)))
            self._done(path)

    def export_svg(self) -> None:
        path = self._save_name(ui(self.lang, "export_svg"), self._stamp() + ".svg", "SVG (*.svg)")
        if path:
            ex.save_svg(self.views[self.topic], self.player.index, path, ui(self.lang, self.topic))
            self._done(path)

    def export_gif(self) -> None:
        path = self._save_name(ui(self.lang, "export_gif"), f"algoritmz-{self.topic}.gif", "GIF (*.gif)")
        if not path:
            return
        dlg, step = self._progress(ui(self.lang, "export_gif"))
        try:
            ex.save_gif(self.views[self.topic], path, int(self.s.get("gif_width", 960)), int(self.s.get("gif_fps", 4)),
                        step)
        except ImportError:
            QMessageBox.warning(self, ui(self.lang, "export_gif"), ui(self.lang, "export_need_pillow"))
            return
        finally:
            dlg.close()
        self._done(path)

    def export_mp4(self) -> None:
        if not ex.ffmpeg_path():
            QMessageBox.information(self, ui(self.lang, "export_mp4"), ui(self.lang, "export_need_ffmpeg"))
            return
        path = self._save_name(ui(self.lang, "export_mp4"), f"algoritmz-{self.topic}.mp4", "MP4 (*.mp4)")
        if not path:
            return
        dlg, step = self._progress(ui(self.lang, "export_mp4"))
        try:
            ex.save_mp4(self.views[self.topic], path, max(640, int(self.s.get("gif_width", 960))),
                        int(self.s.get("gif_fps", 4)), step)
        except (OSError, subprocess.CalledProcessError) as e:
            QMessageBox.warning(self, ui(self.lang, "export_mp4"), str(e))
            return
        finally:
            dlg.close()
        self._done(path)

    def export_pdf(self) -> None:
        path = self._save_name(ui(self.lang, "export_pdf"), f"algoritmz-{self.topic}-{self.lang}.pdf", "PDF (*.pdf)")
        if not path:
            return
        view = self.views[self.topic]
        old = self._export_palette(view, bool(self.s.get("pdf_light", True)))
        dlg, step = self._progress(ui(self.lang, "export_pdf"))
        try:
            ex.save_pdf(view, path, topic=self.topic, lang=self.lang, params=self.params(),
                        custom=False, level=self.s.get("level", "detail"),
                        every=bool(self.s.get("pdf_all_frames", False)), explain=bool(self.s.get("pdf_explain", True)),
                        progress=step)
        finally:
            view.pal = old
            view.update()
            dlg.close()
        self._done(path)

    # ================================================================== sessions
    def new_session(self) -> None:
        if QMessageBox.question(self, ui(self.lang, "new_session"), ui(self.lang, "new_session_q")) != \
                QMessageBox.StandardButton.Yes:
            return
        self.s["params"] = {}
        self.s.save()
        self.session_path = None
        self.select_topic(self.topic)

    def save_session(self, as_new: bool = False) -> None:
        path = getattr(self, "session_path", None)
        if as_new or not path:
            path = self._save_name(ui(self.lang, "save_session_as"), f"algoritmz-{self.topic}.algoritmz", "algoritmz (*.algoritmz)")
            if not path:
                return
            if not path.endswith(".algoritmz"):
                path += ".algoritmz"
        sess = ex.session_dict(topic=self.topic, lang=self.lang, params=dict(self.s.get("params") or {}),
                               data={}, index=self.player.index,
                               level=self.s.get("level", "simple"))
        ex.save_session(path, sess)
        self.session_path = path
        add_recent(self.s, path)
        self._build_menu()
        self._done(path)

    def open_session(self, path: str | None = None) -> None:
        if not path:
            path, _ = QFileDialog.getOpenFileName(self, ui(self.lang, "open_session"), self.s.get("last_dir", ""),
                                                  "algoritmz (*.algoritmz);;JSON (*.json)")
            if not path:
                return
        try:
            sess = ex.load_session(path)
        except (OSError, ValueError) as e:
            QMessageBox.warning(self, ui(self.lang, "open_session"), f"{ui(self.lang, 'data_bad_file')}\n{e}")
            self.s["recent"] = [r for r in self.s.get("recent", []) if r != path]
            self.s.save()
            self._build_menu()
            return
        self.s["params"] = {k: dict(v) for k, v in sess["params"].items() if k in topics.TOPICS and isinstance(v, dict)}
        self.s["last_dir"] = str(Path(path).parent)
        if sess.get("level") in ("simple", "detail", "math"):
            self.s["level"] = sess["level"]
        self.session_path = path
        add_recent(self.s, path)
        if sess.get("lang") and sess["lang"] != self.lang:
            self.lang = sess["lang"]
            self.s["lang"] = self.lang
            self.retranslate()
        self._build_menu()
        self.select_topic(sess["topic"] if sess["topic"] in topics.TOPICS else self.topic)
        self.player.seek(min(int(sess.get("index", 0)), len(self.trace) - 1), animate=False)
        self.statusBar().showMessage(ui(self.lang, "data_loaded", f=Path(path).name), 4000)

    def _fill_recent(self, menu) -> None:
        menu.clear()
        recent = [r for r in self.s.get("recent", []) if r]
        for r in recent:
            a = menu.addAction(Path(r).name)
            a.setToolTip(r)
            a.triggered.connect(lambda _=False, r=r: self.open_session(r))
        if recent:
            menu.addSeparator()
            menu.addAction(ui(self.lang, "recent_clear")).triggered.connect(self._clear_recent)
        else:
            a = menu.addAction(ui(self.lang, "recent_none"))
            a.setEnabled(False)

    def _clear_recent(self) -> None:
        self.s["recent"] = []
        self.s.save()
        self._build_menu()

    # ================================================================== updates
    def check_updates(self, quiet: bool = False) -> None:
        if not quiet:
            self.statusBar().showMessage(ui(self.lang, "upd_checking"), 3000)
        self.s["last_update_check"] = int(time.time())
        self.s.save()

        def work():
            try:
                with urllib.request.urlopen("https://pypi.org/pypi/algoritmz/json", timeout=8) as r:
                    latest = json.load(r)["info"]["version"]
                self._bridge.latest.emit(latest, "", quiet)
            except Exception as e:  # noqa: BLE001 - shown to the user
                self._bridge.latest.emit("", str(e), quiet)

        threading.Thread(target=work, daemon=True).start()

    def auto_check_updates(self) -> None:
        if self.s.get("auto_update", True) and time.time() - float(self.s.get("last_update_check", 0)) > 86400:
            self.check_updates(quiet=True)

    def _update_result(self, latest: str, err: str, quiet: bool) -> None:
        L = self.lang
        self.latest_version = latest or None
        if err:
            if not quiet:
                QMessageBox.warning(self, ui(L, "check_updates"), ui(L, "upd_fail", err=err))
            return
        if vtuple(latest) > vtuple(__version__):
            box = QMessageBox(self)
            box.setWindowTitle(ui(L, "check_updates"))
            box.setText(ui(L, "upd_new", new=latest, cur=__version__))
            b_now = box.addButton(ui(L, "upd_install"), QMessageBox.ButtonRole.AcceptRole)
            box.addButton(ui(L, "upd_later"), QMessageBox.ButtonRole.RejectRole)
            box.exec()
            if box.clickedButton() is b_now:
                self.install_update()
        elif not quiet:
            QMessageBox.information(self, ui(L, "check_updates"), ui(L, "upd_latest", v=__version__))

    def install_update(self) -> None:
        """pip install --upgrade algoritmz with this Python (pipx and venv installs included); the portable
        builds open the releases page instead."""
        if getattr(sys, "frozen", False):
            QDesktopServices.openUrl(QUrl(RELEASES))
            return
        self.statusBar().showMessage(ui(self.lang, "upd_installing"))

        def work():
            cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "algoritmz"]
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=600,
                                   env={**os.environ, "PIP_DISABLE_PIP_VERSION_CHECK": "1"})
                self._bridge.installed.emit(r.returncode == 0, (r.stdout + r.stderr)[-1500:])
            except Exception as e:  # noqa: BLE001
                self._bridge.installed.emit(False, str(e))

        threading.Thread(target=work, daemon=True).start()

    def _install_result(self, ok: bool, out: str) -> None:
        L = self.lang
        self.statusBar().clearMessage()
        if ok:
            if QMessageBox.question(self, ui(L, "upd_install"), ui(L, "upd_done")) == QMessageBox.StandardButton.Yes:
                self.s.save()
                subprocess.Popen([sys.executable, "-m", "algoritmz"])
                QApplication.quit()
        else:
            QMessageBox.warning(self, ui(L, "upd_install"), ui(L, "upd_install_fail") + "\n\n" + out)

    def open_url(self, url: str) -> None:
        QDesktopServices.openUrl(QUrl(url))
