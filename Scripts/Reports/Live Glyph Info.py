# this_file: Scripts/Reports/Live Glyph Info.py
# SPDX-License-Identifier: Apache-2.0
"""Live Glyph Info: compare a glyph across masters as you draw.
What: See the width, left and right sidebearings and bounds in font units.
Each row also lists the component names and counts the contours, nodes
and anchors in one master. A dash replaces a missing sidebearing.
How: The panel follows the first glyph selected in the Font window.
With no selection it follows the glyph you are editing. It checks twice
a second and highlights differences in contour and node counts and in
component lists. The glyph name appears beside its Unicode values.
Use: Run Reports > Live Glyph Info. Select a glyph and compare the rows.
Tick Pause to keep the figures on screen while you try a different shape
or spacing. Clear Pause to see the new values. The report makes no edits.
"""

from typing import Any

from fly import ap, qt
from fly.ap.core.scripting import current_package

fontlab = ap.fontlab
(QtCore, QtGui) = (qt.QtCore, qt.QtGui)
TITLE = "Live Glyph Info"
KEY = "report_glyph_info_live"
POLL_MS = 500
COLUMNS = [
    "Master",
    "Width",
    "LSB",
    "RSB",
    "Bounds (x, y, w, h)",
    "Contours",
    "Nodes",
    "Components",
    "Anchors",
]


def focused_name() -> Any:
    """First glyph selected in the Font window, else the current glyph."""
    try:
        FL = ap.FL
        font = FL.fl.font
        for i in range(len(font)):
            if FL.fl.Selected(i):
                return font[i].name
    except (AttributeError, RuntimeError, TypeError):
        pass
    glyph = fontlab.CurrentGlyph()
    return glyph.name if glyph is not None else None


def component_names(layer: Any) -> Any:
    """Return component base names in the layer shape order."""
    names = []
    for shape in layer.shapes:
        base = shape.shapeData.componentGlyph if shape.shapeData is not None else ""
        if base:
            names.append(base)
    return names


def layer_info(layer: Any) -> Any:
    """[width, lsb, rsb, bounds, contours, nodes, components, anchors] for one layer (display strings)."""
    box = layer.boundingBox
    width = layer.advanceWidth
    contours = layer.getContours()
    drawn = box.width() > 0 or box.height() > 0
    lsb = f"{box.x():g}" if drawn else "–"
    rsb = f"{width - box.x() - box.width():g}" if drawn else "–"
    bounds = (
        f"{box.x():g}, {box.y():g}, {box.width():g}, {box.height():g}"
        if drawn
        else "empty"
    )
    nodes = sum(len(c.nodes()) for c in contours)
    components = ", ".join(component_names(layer)) or "–"
    return [
        f"{width:g}",
        lsb,
        rsb,
        bounds,
        str(len(contours)),
        str(nodes),
        components,
        str(len(layer.anchors)),
    ]


def glyph_info(package: Any, name: Any) -> Any:
    """[(master, values)] for every master of the glyph."""
    glyph = package.findName(name)
    if glyph is None:
        return []
    rows = []
    for master in package.masters:
        layer = glyph.findLayer(master)
        if layer is not None:
            rows.append((master, layer_info(layer)))
    return rows


def muted(widget: Any) -> Any:
    """Muted."""
    color = QtGui.QColor(widget.palette.color(QtGui.QPalette.WindowText))
    color.setAlpha(150)
    return color.name(QtGui.QColor.HexArgb)


class GlyphInfoLive(QtGui.QDialog):
    def __init__(self, parent: Any = None) -> None:
        """Show the current glyph and start following the selection."""
        from fly.ap.ui import set_help

        QtGui.QDialog.__init__(self, parent)
        self.setWindowTitle(TITLE)
        self.resize(660, 240)
        self._connections = []
        (self.shown_name, self.rows) = (None, [])
        root = QtGui.QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(4)
        self.subtitle = QtGui.QLabel()
        self.subtitle.setWordWrap(True)
        self.subtitle.setStyleSheet(f"color: {muted(self)};")
        set_help(
            self.subtitle,
            "Live comparison",
            "Follows the first glyph selected in the Font window, or the glyph you are editing if none is selected.",
        )
        root.addWidget(self.subtitle)
        self.glyph_label = QtGui.QLabel()
        self.glyph_label.setTextFormat(QtCore.Qt.PlainText)
        self.glyph_label.setStyleSheet(
            f"color: {self.palette.color(QtGui.QPalette.Link).name()};"
        )
        set_help(
            self.glyph_label,
            "Glyph",
            "Shows the glyph name and any Unicode values assigned to it.",
        )
        root.addWidget(self.glyph_label)
        self.context = QtGui.QLabel()
        self.context.setTextFormat(QtCore.Qt.PlainText)
        self.context.setWordWrap(True)
        self.context.setStyleSheet(f"color: {muted(self)};")
        set_help(
            self.context,
            "Current layer",
            "Check which font, glyph and layer you are editing.",
        )
        root.addWidget(self.context)
        self.table = QtGui.QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QtGui.QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QtGui.QAbstractItemView.NoSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QtGui.QHeaderView.ResizeToContents)
        set_help(
            self.table,
            "Master comparison",
            "Compare width, left and right sidebearings and bounds in font units. "
            "Bounds give the left edge, bottom edge, width and height. "
            "Colour marks differences in contour counts, node counts and component lists.",
        )
        root.addWidget(self.table, 1)
        footer = QtGui.QHBoxLayout()
        self.status = QtGui.QLabel()
        self.status.setStyleSheet(f"color: {muted(self)};")
        set_help(
            self.status, "Last update", "Shows when the panel last read the glyph."
        )
        footer.addWidget(self.status, 1)
        self.pause = QtGui.QCheckBox("Pause")
        set_help(
            self.pause,
            "Pause",
            "Keeps these values on screen while you edit. Clear the tick to follow the current glyph again.",
        )
        self.close_button = QtGui.QPushButton("Close")
        self.close_button.setDefault(True)
        set_help(
            self.close_button, "Close", "Stops live updates and closes the report."
        )
        footer.addWidget(self.pause)
        footer.addWidget(self.close_button)
        root.addLayout(footer)
        self.close_button.setFocus()
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(POLL_MS)
        self._connect(self.timer.timeout, lambda *a: self.poll())
        self._connect(
            self.pause.toggled,
            lambda checked, *a: self.timer.stop() if checked else self.timer.start(),
        )
        self._connect(self.close_button.clicked, lambda *a: self.close())
        self.refresh()
        self.timer.start()

    def _connect(self, signal: Any, slot: Any) -> None:
        """Connect through the shared guarded native lifecycle."""
        ap.core.scripting.connect_guarded(self, signal, slot)

    def poll(self) -> None:
        """Refresh from the current font on each timer tick."""
        self.refresh()

    def refresh(self, name: Any = None) -> None:
        """Rebuild the current snapshot and publish it only after display succeeds."""
        self.package_id = None
        self.shown_name = None
        self.rows = []
        self.glyph_label.setText("–")
        self.context.setText("")
        self.table.setRowCount(0)
        try:
            package = current_package()
            name = name or (focused_name() if package else None)
            rows = glyph_info(package, name) if package and name else []
            self.glyph_label.setVisible(bool(rows))
            self.context.setVisible(bool(rows))
            (result_shown_name, result_rows) = (name, rows)
            if package is None or not rows:
                self.status.setText("")
                self.subtitle.setText(
                    "Open a font and select a glyph."
                    if package is None
                    else "Select a glyph in the Font window."
                )
                return
            # Reading flGlyph.fgGlyph can erase the glyph note (fl#8525).
            codes = " ".join(f"U+{c:04X}" for c in package.fgPackage[name].unicodes)
            self.glyph_label.setText(f"{name}  {codes}")
            font = f"{package.info.familyName} {package.info.styleName}".strip()
            layer = package.findName(name).activeLayer.name
            self.context.setText(f"Font: {font} · Glyph: {name} · Layer: {layer}")
            self.subtitle.setText(
                "Updates twice a second. Colour marks differences in contours, nodes and components."
            )
            accent = QtGui.QColor(self.palette.color(QtGui.QPalette.Link))
            self.table.setRowCount(len(rows))
            for row, (master, values) in enumerate(rows):
                self.table.setItem(row, 0, QtGui.QTableWidgetItem(master))
                for column, text in enumerate(values, start=1):
                    item = QtGui.QTableWidgetItem(text)
                    if column in {1, 2, 3, 5, 6, 8}:
                        item.setTextAlignment(
                            int(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
                        )
                    if (
                        column in {5, 6, 7}
                        and len({v[column - 1] for (_, v) in rows}) > 1
                    ):
                        item.setForeground(QtGui.QBrush(accent))
                    self.table.setItem(row, column, item)
            self.status.setText(
                f"Updated {QtCore.QTime.currentTime().toString('HH:mm:ss')}"
            )
            self.shown_name = result_shown_name
            self.rows = result_rows
            self.package_id = package.id
        except Exception:
            self.package_id = None
            self.shown_name = None
            self.rows = []
            self.glyph_label.setText("–")
            self.context.setText("")
            self.table.setRowCount(0)
            raise

    def closeEvent(self, event: Any) -> None:
        """Release the owned report and its connections."""
        ap.core.scripting.close_script_dialog(self, event, KEY, timers=(self.timer,))


def main() -> Any:
    """Show the persistent modeless report."""
    return ap.core.scripting.show_script_dialog(GlyphInfoLive, KEY)


if __name__ == "__main__":
    main()
