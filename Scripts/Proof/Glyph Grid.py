# this_file: Scripts/Proof/Glyph Grid.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Proof · Glyph Grid
"""Glyph Grid: compare selected glyphs across masters at the same scale.

What: Each row shows one glyph. Read across to compare its weight, width
and proportions, or down a column to check several glyphs in one master.
How: The grid fits the widest and tallest drawings at one common scale.
You see composites with their components in place. Numbers give advance
widths in font units. A dash means the glyph has no layer for that master.
Use: Select glyphs in the Font window and choose Proof > Glyph Grid.
With no selection, the grid uses the current glyph if one is open.
Drag Zoom to enlarge every cell. Choose Reload selection after you edit
an outline, select other glyphs or switch fonts. The font stays unchanged.
"""

from typing import Any

from fly import ap, qt
from fly.ap.core.scripting import (
    current_package,  # noqa: F401 - original public interface
    proof_api,
    proof_dialog_type,
    proof_snapshot_refresh,
    proof_view_types,
    show_script_dialog,
)
from fly.ap.core.scripting import (
    names_muted as muted,  # noqa: F401 - original public interface
)
from fly.ap.ui import polish, set_help

QtCore, QtGui = (qt.QtCore, qt.QtGui)
fontlab = ap.fontlab
_api = proof_api()
selected_glyphs = _api.selected_glyphs
layer_path = _api.layer_path
metrics = _api.metrics
Grid = proof_view_types().Grid
TITLE = "Glyph Grid"
KEY = "proof_glyph_grid"


class GlyphGrid(proof_dialog_type()):
    """Compare glyphs across masters at one scale."""

    def __init__(self, parent: Any = None) -> None:
        """Show the current selection and let the designer reload it."""
        super().__init__(parent, TITLE, KEY)
        self.glyphs, self.masters = [], []
        root = self.root
        form = QtGui.QHBoxLayout()
        form.setSpacing(4)
        zoom_title = QtGui.QLabel("Zoom")
        form.addWidget(zoom_title)
        self.zoom = QtGui.QSlider(QtCore.Qt.Horizontal)
        self.zoom.setRange(48, 240)
        self.zoom.setValue(110)
        form.addWidget(self.zoom, 1)
        self.zoom_label = QtGui.QLabel()
        self.zoom_label.setMinimumWidth(48)
        form.addWidget(self.zoom_label)
        root.addLayout(form)
        self.grid = Grid()
        self.add_proof_view(self.grid)
        self.scroll_area.setWidgetResizable(True)
        self.add_proof_footer(reload_selection=True)
        self.status.setWordWrap(True)
        self.reload_button.setDefault(True)
        self.reload_button.setFocus()
        set_help(
            self.subtitle,
            "Selection",
            "The grid uses the selected glyphs or, if none are selected, the current glyph.",
        )
        set_help(
            self.zoom,
            "Zoom",
            "Sets the size of every cell in pixels. All masters stay at the same scale.",
            label=zoom_title,
        )
        set_help(
            self.zoom_label,
            "Cell size",
            "The width and height of each square in pixels.",
        )
        for view in (self.grid, self.scroll_area):
            set_help(
                view,
                "Glyph grid",
                "Each row shows one glyph across all masters. Numbers are advance widths in font units. A dash marks a missing layer.",
            )
        set_help(
            self.status,
            "Cell count",
            "Counts one cell per glyph and master, including missing layers.",
        )
        set_help(
            self.reload_button,
            "Reload selection",
            "Reads the current font and selection again to show your latest edits.",
        )
        set_help(
            self.close_button, "Close", "Closes the grid without changing the font."
        )
        self._connect(self.zoom.valueChanged, lambda *a: self.refresh())
        self._connect(self.reload_button.clicked, lambda *a: self.reload())
        self._connect(self.close_button.clicked, lambda *a: self.close())
        self.initial_refresh()
        polish(self)

    def load_initial(self) -> None:
        """Read the selected glyphs and master names together."""
        glyphs = selected_glyphs(self.package) if self.package else []
        masters = list(self.package.masters) if self.package else []
        self.glyphs, self.masters = glyphs, masters

    def reload(self) -> None:
        """Explicitly reload the current font and selection without changing either."""
        self._initial_ready = self._binding_set = False
        self.refresh()

    @proof_snapshot_refresh
    def refresh(self) -> None:
        """Draw every master at a common scale."""
        count = len(self.glyphs)
        first_rows = count and not self.grid.cells
        self.scroll_area.setVisible(bool(count))
        self.root.setStretch(0, int(not count))
        self.subtitle.setAlignment(
            QtCore.Qt.AlignLeft if count else QtCore.Qt.AlignCenter
        )
        self.zoom.setEnabled(bool(count))
        if self.package is None:
            self.subtitle.setText(
                "Open a font, select glyphs and click Reload selection."
            )
        elif not count:
            self.subtitle.setText(
                "Select glyphs in the Font window, then click Reload selection."
            )
        else:
            masters = len(self.masters)
            self.subtitle.setText(
                f"{count} glyph{'s' if count != 1 else ''} × {masters} master{'s' if masters != 1 else ''}. "
                "Numbers show advance widths in font units."
            )
        cells = []
        for glyph in self.glyphs:
            row = []
            for master in self.masters:
                layer = glyph.findLayer(master)
                if layer is None or layer.isNull:
                    row.append((master, None, 0))
                else:
                    row.append((master, layer_path(layer), layer.advanceWidth))
            cells.append((glyph.name, row))
        frame = metrics(self.package) if self.package else (-250, 750)
        for _, row in cells:
            for _, path, _ in row:
                if path is not None and (not path.isEmpty()):
                    box = path.boundingRect()
                    frame = (min(frame[0], box.top()), max(frame[1], box.bottom()))
        self.grid.set_content(cells, self.masters, frame, self.zoom.value)
        if not count:
            self.resize(520, 116)
        elif first_rows:
            self.resize(
                520 if len(self.masters) <= 3 else 640, min(540, self.grid.height + 96)
            )
        self.zoom_label.setText(f"{self.zoom.value} px")
        total = count * len(self.masters)
        self.status.setText(f"{total} cell{'s' if total != 1 else ''}" if total else "")


def main() -> Any:
    """Open the grid for the current selection."""
    return show_script_dialog(GlyphGrid, KEY)


if __name__ == "__main__":
    main()
