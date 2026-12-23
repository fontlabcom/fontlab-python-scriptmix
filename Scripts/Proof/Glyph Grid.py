# this_file: Scripts/Proof/Glyph Grid.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Proof · Glyph Grid
"""Compare selected glyphs across masters at one scale.

Select glyphs in the Font window. The preview shows one glyph on each line,
one master after the other, so you can read weight, width and proportions.
The table lists the advance widths; a dash means the layer is missing. The
preview leaves a missing layer out, so the next masters move to the left. The
keys + and - zoom in the preview. The mouse wheel zooms too, or scrolls when
there are more lines than fit. Click Refresh after editing. The font
stays unchanged.
"""

from typing import Any

from fly import ap, qt
from fly.ap.core.scripting import (
    current_package,
    proof_api,
)
from fly.ap.core.scripting import (
    names_muted as muted,  # noqa: F401 - original public interface
)

QtCore, QtGui = (qt.QtCore, qt.QtGui)
fontlab = ap.fontlab
_api = proof_api()
selected_glyphs = _api.selected_glyphs
TITLE = "Glyph Grid"
KEY = "proof_glyph_grid"
STALE = "The original font is no longer current; click Refresh."


class GlyphGrid(ap.ui.FlyWidget):
    """Compare glyphs across masters at one scale."""

    return_presses = True  # Return reads the selection again

    def __init__(self, parent: Any = None) -> None:
        """Show the current selection and let the designer reload it."""
        from fly.ap.ui import set_help

        super().__init__(TITLE, "text", parent=parent)
        self._connections: list = []
        self.glyphs, self.masters, self.cells = [], [], []
        self.bound_package, self._bound_id = None, None
        self._preview_id = None  # the font the preview reads
        page = self.add_page("Grid")
        self.subtitle = QtGui.QLabel()
        self.subtitle.setWordWrap(True)
        page.process.addWidget(self.subtitle)
        set_help(
            self.subtitle,
            "Selection",
            "The grid uses the selected glyphs or, if none are selected, the current glyph. "
            "In the preview, the keys + and - zoom. The mouse wheel zooms too, or scrolls "
            "when there are more lines than fit.",
        )
        self.table = QtGui.QTableWidget(0, 1)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QtGui.QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QtGui.QAbstractItemView.NoSelection)
        self.table.setAlternatingRowColors(True)
        page.process.addWidget(self.table, 1)
        set_help(
            self.table,
            "Advance widths",
            "One row for each glyph and one column for each master, in font units. "
            "A dash marks a missing layer; the preview leaves it out.",
        )
        set_help(
            self.status,
            "Cell count",
            "Counts one cell per glyph and master, including missing layers.",
        )
        self.reload_button = QtGui.QPushButton("Refresh")
        set_help(
            self.reload_button,
            "Refresh",
            "Reads the current font and selection again to show your latest edits.",
        )
        set_help(
            self.close_button, "Close", "Closes the grid without changing the font."
        )
        ap.core.scripting.connect_guarded(
            self, self.reload_button.clicked, lambda *a: self.reload()
        )
        self.set_actions(page, more=[self.reload_button], primary=self.reload_button)
        try:
            self.reload()
        except Exception as error:  # noqa: BLE001 - keep a closable window
            self.slot_error = repr(error)
            self.set_status("Error: " + self.slot_error)

    def reload(self) -> None:
        """Read the current font and selection again without changing either."""
        package = self.bound_package = current_package()
        self._bound_id = None if package is None else package.id
        self._clear()
        if package is not None:
            self.glyphs = selected_glyphs(package)
            self.masters = list(package.masters)
        self.refresh()

    def _clear(self) -> None:
        """Forget every glyph wrapper, the widths and the drawn lines."""
        self.glyphs, self.masters, self.cells = [], [], []
        self.table.setRowCount(0)
        if self.preview is not None:
            self.preview.set_lines([])

    def refresh(self) -> None:
        """Draw every glyph on its own line, one master after the other."""
        if self._bound_id is not None and current_package(self._bound_id) is None:
            self._clear()
            raise ValueError(STALE)
        count = len(self.glyphs)
        self.table.setVisible(bool(count))
        if self.bound_package is None:
            self.subtitle.setText(
                "Open a font, select glyphs and click Refresh."
            )
        elif not count:
            self.subtitle.setText(
                "Select glyphs in the Font window, then click Refresh."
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
                    row.append((master, False, 0))
                else:
                    row.append((master, True, layer.advanceWidth))
            cells.append((glyph.name, row))
        self._show_table(cells)
        self._show_lines(cells)
        self.cells = cells
        total = count * len(self.masters)
        self.set_status(f"{total} cell{'s' if total != 1 else ''}" if total else "")

    def _show_table(self, cells: list) -> None:
        self.table.setColumnCount(1 + len(self.masters))
        self.table.setHorizontalHeaderLabels(["Glyph", *self.masters])
        self.table.setRowCount(len(cells))
        for row, (name, widths) in enumerate(cells):
            self.table.setItem(row, 0, QtGui.QTableWidgetItem(name))
            for column, (_, drawn, width) in enumerate(widths, start=1):
                text = f"{width:g}" if drawn else "–"
                item = QtGui.QTableWidgetItem(text)
                item.setTextAlignment(
                    int(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
                )
                self.table.setItem(row, column, item)

    def _show_lines(self, cells: list) -> None:
        """One preview line for each glyph; the preview needs a current font."""
        if self.preview is None:
            if not cells or self.font is None:
                return
            self.set_preview(ap.ui.TText(self.font, self.preview_box, mode="text"))
            self._preview_id = self._bound_id
        elif cells and self._preview_id != self._bound_id:
            self.preview.font = self.font  # reloaded on another font
            self.preview.refresh()
            self._preview_id = self._bound_id
        lines = []
        for name, widths in cells:
            drawn = [master for master, present, _ in widths if present]
            lines.append(ap.ui.Line(f"/{name}" * len(drawn), layers=tuple(drawn)))
        self.preview.set_lines(lines)

    def close(self) -> None:
        """Release the captured font and every owned slot."""
        if not self.closed:
            self._clear()
            self.bound_package = self._bound_id = None
            ap.core.scripting.release_script_tool(self, KEY)
        super().close()


def main() -> Any:
    """Open the grid for the current selection."""
    return ap.core.scripting.show_script_tool(GlyphGrid, KEY)


if __name__ == "__main__":
    main()
