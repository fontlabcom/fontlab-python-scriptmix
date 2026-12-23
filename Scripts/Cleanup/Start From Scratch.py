# this_file: Scripts/Cleanup/Start From Scratch.py
# SPDX-License-Identifier: Apache-2.0
"""Start From Scratch: clear parts of a glyph without deleting the glyph.
What: Clear outlines, backgrounds, images, stickers, anchors or layer guides.
You can also remove colour marks, kerning class memberships or entire
non-master layers, or clear metric expressions and set widths to 600 units.
How: Choose glyphs, masters and layers. Tick only what you want to clear.
Marks affect whole glyphs. Kerning classes change in every master.
Use: Press Preview, check the counts, then confirm what to clear.
For a table of whole backgrounds, choose Whole font and All masters,
tick only Backgrounds and choose Master layers or All foreground layers.
The latter includes unassociated layers. Preview lists protected skips.
Edit > Undo reverses this cleanup in one step. Setup: App>=1.2.44 via Fly.
Independent behaviour rewrite after Pedro Arilla, glyphs-scripts,
Cleaning/Start-from-scratch.py, Apache-2.0.
Repository: https://github.com/pedroarilla/glyphs-scripts . No source code
copied.
"""

from textwrap import fill
from typing import Any

import fly.ap.glyphs.catalog.model as catalog
import fly.ap.core.history.glyphs as history  # noqa: PLR0402
import fly.ap.masters.background.mask as masks
import fly.ap.masters.inspect.model as masters  # noqa: PLR0402
import fly.ap.core.scripting as scripting  # noqa: PLR0402

TITLE = "Start From Scratch"
KEY = "cleaning_start_from_scratch"
OPTIONS = {
    "stickers": "Stickers",
    "anchors": "Anchors",
    "guides": "Layer guides",
    "backgrounds": "Backgrounds",
    "images": "Images",
    "marks": "Colour marks",
    "groups": "Kerning class memberships in all masters",
    "metrics": "Metric expressions (set widths to 600)",
    "auxiliary": "Non-master layers and their contents",
    "shapes": "Paths and components",
}
OPTION_HELP = {
    "stickers": "Remove text stickers, arrows and symbols from the chosen layers.",
    "anchors": "Remove all anchors from the chosen layers, including mark anchors.",
    "guides": "Remove guides on the chosen layers. Font guides stay in place.",
    "backgrounds": "Remove both embedded and separate backgrounds of the chosen layers.",
    "images": "Delete the image layers linked to the chosen foreground layers.",
    "marks": "Remove the colour mark from each chosen glyph, across all masters.",
    "groups": "Remove glyphs from every master's kerning classes. Feature classes stay.",
    "metrics": "Clear sidebearing and width expressions. Set widths to 600 font units.",
    "auxiliary": "Delete non-master layers, including backups and embedded backgrounds. "
    "Choose All foreground layers first.",
    "shapes": "Remove contours and components from the chosen foreground layers.",
}
Job = tuple[Any, Any]


def scope(
    package: Any, names: list[str], all_masters: bool, auxiliaries: bool
) -> list[Job]:
    """Return current live foreground layers in the explicit glyph/master scope."""
    if not names:
        raise ValueError("Select glyphs or choose Whole font.")
    wanted = list(package.masters) if all_masters else [str(package.master)]
    result = []
    for name in dict.fromkeys(names):
        glyph = package.findName(name)
        if glyph is None or glyph.isNull:
            raise ValueError(f"{name}: the glyph is no longer in this font.")
        for layer in glyph.layers:
            if layer.isMaskLayer or layer.isService:
                continue
            owner = masters.associated_master(str(layer.name), list(package.masters))
            if owner in wanted and (auxiliaries or str(layer.name) in wanted):
                result.append((glyph, layer))
    if not result:
        raise ValueError("No foreground layers in this scope.")
    return result


def sticker_kind() -> Any:
    """Resolve the native sticker enum, including padded dictionary keys."""
    from fly import ap

    for name, value in ap.fontlab.ShapeType.items():
        if str(name).strip() == "ShapeSticker":
            return value
    raise ValueError("FontLab does not expose the ShapeSticker enum.")


def fingerprint(package: Any, jobs: list[Job], options: set[str]) -> tuple:
    """Bind a Preview to the font, glyphs, layer content identities and options."""
    return (
        int(package.id),
        str(package.master),
        tuple(sorted(options)),
        tuple(
            (
                str(glyph.name),
                int(layer.id),
                tuple(int(s.id) for s in layer.shapes),
                tuple(
                    (int(mask.id), tuple(int(s.id) for s in mask.shapes))
                    for mask in (masks.embedded(layer), masks.separate(layer))
                    if mask is not None
                )
                if "backgrounds" in options
                or ("auxiliary" in options and str(layer.name) not in package.masters)
                else (),
                len(layer.anchors),
                len(layer.guidelines),
            )
            for glyph, layer in jobs
        ),
    )


def clean(
    package: Any,
    jobs: list[Job],
    options: set[str],
    *,
    disclosure: dict[str, Any] | None = None,
) -> int:
    """Validate the complete plan, then clear it through one shared commit."""
    if not options or options - OPTIONS.keys():
        raise ValueError("Choose at least one supported cleanup option.")
    if not jobs:
        raise ValueError("No layers to clear.")
    geometry = bool(options - {"marks", "groups", "stickers"})
    operation = "geometry" if geometry else "metadata"
    sticker_type = sticker_kind() if "stickers" in options else None
    glyphs = list({str(glyph.name): glyph for glyph, _ in jobs}.values())
    doomed: dict[int, Job] = {}
    embedded: list[Job] = []
    affected = {int(layer.id): layer for _, layer in jobs}
    for glyph, layer in jobs:
        if layer.autoLayer or layer.isLocked:
            raise ValueError(f"{glyph.name} · {layer.name}: automatic or locked layer.")
        if "auxiliary" in options and str(layer.name) not in package.masters:
            doomed[int(layer.id)] = (glyph, layer)
        if "backgrounds" in options or int(layer.id) in doomed:
            view = masks.embedded(layer)
            if view is not None:
                # The view shares its owner's id, so it cannot go in doomed.
                embedded.append((glyph, view))
        for key, getter in (
            ("backgrounds", masks.separate),
            ("images", lambda item: item.getImgLayer(False)),
        ):
            if key not in options:
                continue
            mapped = getter(layer)
            if mapped is None or mapped.isNull:
                continue
            if mapped.autoLayer or mapped.isLocked:
                raise ValueError(f"{glyph.name}: mapped layer is automatic or locked.")
            # The same physical mask must not also serve a foreground layer
            # outside the scope: clearing it would reach an excluded layer.
            for other in glyph.layers:
                if other.isMaskLayer or other.isService or int(other.id) in affected:
                    continue
                sibling = getter(other)
                if (
                    sibling is not None
                    and not sibling.isNull
                    and sibling.id == mapped.id
                ):
                    raise ValueError(
                        f"{glyph.name}: shared {key} crosses the chosen scope."
                    )
            doomed[int(mapped.id)] = (glyph, mapped)
    carriers = []
    for glyph in glyphs:
        kept = [
            layer
            for layer in glyph.layers
            if not layer.autoLayer
            and not layer.isService
            and not layer.isMaskLayer
            and int(layer.id) not in doomed
        ]
        if not kept:
            raise ValueError(f"{glyph.name}: needs one kept layer to record history.")
        edited = [
            layer
            for owner, layer in jobs
            if owner is glyph and int(layer.id) not in doomed
        ]
        carriers.extend(edited or kept[:1])
    retained = [
        obj
        for _, layer in [*jobs, *doomed.values(), *embedded]
        for shape in layer.shapes
        for obj in history.component_history(shape)
    ]
    groups: dict[str, dict[str, Any]] = {}
    if "groups" in options:
        targets = {str(glyph.name) for glyph in glyphs}
        for master in package.masters:
            changed = {}
            for name, (members, mode) in package.kerning(master).groups.items():
                if mode in {"KernLeft", "KernRight", "KernBothSide"}:
                    remaining = [name for name in members if name not in targets]
                    if remaining != list(members):
                        changed[str(name)] = (remaining, mode)
            groups[str(master)] = changed
        retained.extend(
            [package, package.mastersContainer(), package.kerningContainer()]
        )

    removed = [
        (glyph, layer, int(layer.id), str(layer.name))
        for glyph, layer in doomed.values()
    ]
    retained.extend(
        item
        for _, layer in jobs
        for shape in layer.shapes
        if sticker_type is not None and shape.shapeType == sticker_type
        for item in (shape, shape.shapeData)
    )
    retained = list({id(item): item for item in retained}.values())

    def mutate() -> None:
        if "groups" in options:
            package.checkInitHistoryState(0)
            package.kerningContainer().checkInitHistoryState(0)
        for glyph, view in embedded:
            if int(view.id) not in doomed:
                masks.remove(glyph, view)
        for glyph, layer in jobs:
            if int(layer.id) in doomed:
                continue
            if "anchors" in options:
                layer.clearAnchors()
            if "guides" in options:
                layer.guidelines = []
            for shape in list(layer.shapes):
                if (
                    "shapes" in options
                    and (shape.isComponent or bool(shape.contours))
                    or "stickers" in options
                    and shape.shapeType == sticker_type
                ):
                    layer.removeShape(shape)
            if "metrics" in options:
                layer.resetMetricsLeft()
                layer.resetMetricsRight()
                layer.resetMetricsWidth()
                layer.advanceWidth = 600
            if geometry:
                layer.changed()
            if geometry and layer.update() is False:
                raise RuntimeError(
                    f"FontLab could not update {glyph.name} · {layer.name}."
                )
        if "marks" in options:
            for glyph in glyphs:
                glyph.mark = 0
        for master, changes in groups.items():
            for name, value in changes.items():
                package.kerning(master).groups[name] = value
        for glyph, layer in doomed.values():
            if layer.isMaskLayer:
                masks.remove(glyph, layer)
            else:
                glyph.removeLayer(layer)

    def read_back() -> list[str]:
        missed = []
        for glyph, layer in jobs:
            if int(layer.id) in doomed:
                continue
            bad = (
                "backgrounds" in options
                and masks.find(layer) is not None
                or "anchors" in options
                and bool(layer.anchors)
                or "guides" in options
                and bool(layer.guidelines)
                or "shapes" in options
                and any(shape.isComponent or shape.contours for shape in layer.shapes)
                or "stickers" in options
                and any(shape.shapeType == sticker_type for shape in layer.shapes)
                or "metrics" in options
                and (
                    layer.advanceWidth != 600
                    or layer.metricsLeft
                    or layer.metricsRight
                    or layer.metricsWidth
                )
            )
            if bad:
                missed.append(f"{glyph.name} · {layer.name}")
        missed.extend(
            str(glyph.name)
            for glyph in glyphs
            if "marks" in options and glyph.mark != 0
        )
        missed.extend(
            name
            for glyph, _, layer_id, name in removed
            if any(other.id == layer_id for other in glyph.layers)
        )
        for master, changes in groups.items():
            now = dict(package.kerning(master).groups.items())
            missed.extend(
                f"{master}: class {name}"
                for name, value in changes.items()
                if name not in now or (list(now[name][0]), now[name][1]) != value
            )
        return missed

    result = history.commit(
        TITLE,
        carriers,
        glyphs,
        mutate,
        operation=operation,
        facts=history.scan_auto_facts(package),
        retain=retained,
        read_back=read_back,
    )
    import fly.ap.core.edit_guards as _guards

    _guards.disclose(result, disclosure)
    if result.mismatches:
        raise RuntimeError(
            "Some data remain. Native changes may remain; use Edit > Undo."
        )
    return len(jobs)


def summary(jobs: list[Job], options: set[str]) -> tuple[str, str]:
    """Use the same action and counts in Preview and confirmation."""
    from fly.ap.masters.layers.writer import plural

    glyphs = len({str(glyph.name) for glyph, _ in jobs})
    counts = f"{plural(glyphs, 'glyph')}, {plural(len(jobs), 'layer')}"
    labels = ", ".join(
        label.lower() for key, label in OPTIONS.items() if key in options
    )
    return labels, counts


def panel_type() -> type:
    """Small non-modal checklist with explicit scope and a counted preview."""
    from fly import qt
    from fly.ap.qt.properties import value
    from fly.ap.ui import polish, set_help

    gui = qt.QtGui

    class ResetPanel(gui.QDialog):
        """All deletion switches start off; read selection again for each action."""

        def __init__(self, parent: Any = None) -> None:
            gui.QDialog.__init__(self, parent)
            self._connections: list[Any] = []
            package = scripting.current_package()
            self.package_id = int(package.id) if package is not None else None
            self.preview_key: tuple | None = None
            self.setWindowTitle(TITLE)
            box = gui.QVBoxLayout(self)
            box.setContentsMargins(6, 6, 6, 6)
            box.setSpacing(4)
            choices = gui.QHBoxLayout()
            self.glyph_choice = gui.QComboBox()
            self.glyph_choice.addItems(["Selected glyphs", "Whole font"])
            set_help(
                self.glyph_choice,
                "Glyphs",
                "Use the Font window selection or the current glyph. Whole font includes every glyph.",
            )
            self.master_choice = gui.QComboBox()
            self.master_choice.addItems(["Current master", "All masters"])
            set_help(
                self.master_choice,
                "Masters",
                "Choose which masters to edit. Colour marks and kerning class changes always affect all masters.",
            )
            self.layer_choice = gui.QComboBox()
            self.layer_choice.addItems(["Master layers", "All foreground layers"])
            set_help(
                self.layer_choice,
                "Layers",
                "Use just master layers or include other foreground layers, such as backups, for the chosen masters.",
            )
            for widget in (self.glyph_choice, self.master_choice, self.layer_choice):
                choices.addWidget(widget)
                scripting.connect_guarded(
                    self, widget.currentIndexChanged, lambda *a: self.invalidate()
                )
            box.addLayout(choices)
            self.switches = {}
            grid = gui.QGridLayout()
            for index, (key, label) in enumerate(OPTIONS.items()):
                widget = gui.QCheckBox(label)
                widget.setChecked(False)
                set_help(widget, label, OPTION_HELP[key])
                self.switches[key] = widget
                grid.addWidget(widget, index % 5, index // 5)
                scripting.connect_guarded(
                    self, widget.toggled, lambda *a: self.invalidate()
                )
            box.addLayout(grid)
            self.table = None
            self.box = box
            self.status = gui.QLabel()
            set_help(
                self.status,
                "Preview and results",
                "Check how many glyphs and layers are in the preview. After cleanup this shows what changed.",
            )
            self.status.setWordWrap(True)
            box.addWidget(self.status)
            buttons = gui.QHBoxLayout()
            preview = gui.QPushButton("Preview")
            set_help(
                preview,
                "Preview",
                "Count the glyphs and layers and list what will go. Nothing changes until you confirm.",
            )
            buttons.addWidget(preview)
            buttons.addStretch(1)
            self.clear_button = gui.QPushButton()
            buttons.addWidget(self.clear_button)
            close = gui.QPushButton("Close")
            set_help(
                close,
                "Close",
                "Dismiss this window without applying any unconfirmed changes.",
            )
            buttons.addWidget(close)
            box.addLayout(buttons)
            for button, slot in (
                (preview, self.inspect_scope),
                (self.clear_button, self.execute),
                (close, self.close),
            ):
                scripting.connect_guarded(
                    self, button.clicked, lambda *a, action=slot: action()
                )
            self.invalidate()
            if package is None:
                self.status.setText("Open a font, then run Start From Scratch again.")
                preview.setEnabled(False)
            elif not scripting.names_selected_names():
                self.status.setText("Select glyphs or choose Whole font.")
            self.glyph_choice.setFocus()
            polish(self)

        def invalidate(self) -> None:
            self.preview_key = None
            self.backgrounds = None
            if self.table is not None:
                self.table.hide()
                self.table.setRowCount(0)
            self.clear_button.setEnabled(False)
            self.clear_button.setText("Clear ticked items")
            set_help(
                self.clear_button,
                "Clear ticked items",
                "Press Preview to see exactly what will go. You can still cancel at confirmation.",
            )
            if self.package_id is not None:
                self.status.setText("Tick what to clear, then press Preview.")

        def plan(self) -> tuple[Any, list[Job], set[str]]:
            package = scripting.current_package(self.package_id)
            if self.package_id is None or package is None:
                raise ValueError("Open the original font and run this tool again.")
            names = (
                [str(row[0]) for row in catalog.capture().rows]
                if value(self.glyph_choice, "currentIndex")
                else scripting.names_selected_names()
            )
            jobs = scope(
                package,
                names,
                bool(value(self.master_choice, "currentIndex")),
                bool(value(self.layer_choice, "currentIndex")),
            )
            options = {
                key for key, widget in self.switches.items() if widget.isChecked()
            }
            if not options:
                raise ValueError("Choose at least one cleanup option.")
            if "auxiliary" in options and not value(self.layer_choice, "currentIndex"):
                raise ValueError(
                    "To delete non-master layers, choose All foreground layers."
                )
            return package, jobs, options

        def background_scope(self) -> bool:
            return bool(
                value(self.glyph_choice, "currentIndex")
                and value(self.master_choice, "currentIndex")
                and {k for k, w in self.switches.items() if w.isChecked()} == {"backgrounds"}
            )

        def inspect_backgrounds(self) -> None:
            """Use App's complete mapping, including unassociated layers and shared masks."""
            from types import SimpleNamespace

            from fly.ap.masters.background.clear.controls import render
            from fly.ap.masters.background.clear.native import Backend

            if self.package_id is None or scripting.current_package(self.package_id) is None:
                raise ValueError("Open the original font and run this tool again.")
            if self.table is None:
                self.table = gui.QTableWidget(0, 4)
                self.table.setHorizontalHeaderLabels(["Glyph", "Layer", "Background", "Action"])
                self.table.setEditTriggers(gui.QAbstractItemView.NoEditTriggers)
                set_help(self.table, "Backgrounds", "Each row removes the entire background.")
                self.box.insertWidget(2, self.table)
            backend = Backend()
            self.backgrounds = SimpleNamespace(
                backend=backend, facts=backend.capture(), table=self.table,
                masters=not value(self.layer_choice, "currentIndex"),
                apply_button=self.clear_button, status=self.status,
            )
            render(self.backgrounds, gui)
            self.table.show()
            self.clear_button.setText("Clear backgrounds")

        def inspect_scope(self) -> None:
            self.invalidate()
            try:
                if self.background_scope():
                    self.inspect_backgrounds()
                    return
                package, jobs, options = self.plan()
                self.preview_key = fingerprint(package, jobs, options)
                labels, counts = summary(jobs, options)
                action = f"Clear {labels}"
                self.clear_button.setText(
                    fill(action, width=38, break_on_hyphens=False)
                )
                set_help(
                    self.clear_button,
                    action,
                    f"Ask before clearing these items for {counts}. Undo the cleanup with Edit > Undo.",
                )
                self.clear_button.setEnabled(True)
                self.status.setText(f"{counts}.")
            except Exception as error:  # noqa: BLE001 - discard partial native previews
                self.invalidate()
                self.status.setText(str(error))

        def confirm(self, message: str) -> bool:
            from fly.ap.qt.dialogs import run_standard_message_box

            return run_standard_message_box(
                qt, self, TITLE, message, "Question",
                gui.QMessageBox.StandardButtons(gui.QMessageBox.Yes | gui.QMessageBox.No),
                gui.QMessageBox.No,
            ) == gui.QMessageBox.Yes

        def clear_backgrounds(self, disclosure: dict[str, Any]) -> None:
            preview = self.backgrounds
            package = scripting.current_package(self.package_id)
            if package is None or preview is None or preview.facts is None:
                raise ValueError("Check the original font and press Preview again.")
            if not self.confirm(f'Clear entire backgrounds in "{package.name}"?\n{value(self.status, "text")}'):
                return
            if (self.backgrounds is not preview or not self.background_scope()
                    or preview.masters == bool(value(self.layer_choice, "currentIndex"))):
                raise ValueError("The scope changed. Press Preview again.")
            self.invalidate()
            result = preview.backend.apply(preview.facts, preview.masters, disclosure=disclosure)
            from fly.ap.core.edit_guards import append_note
            from fly.ap.masters.layers.writer import plural

            count = plural(result["backgrounds"], "background")
            layers = plural(result["layers"], "layer")
            note = f"Removed {count} from {layers}. " + result.get("skip_note", "")
            self.status.setText(append_note(note.strip(), disclosure))

        def execute(self) -> None:
            import fly.ap.core.edit_guards as result_guards

            disclosure = {"pending_updates": (), "pending_note": ""}
            try:
                if self.backgrounds is not None or self.background_scope():
                    self.clear_backgrounds(disclosure)
                    return
                package, jobs, options = self.plan()
                if (
                    self.preview_key is None
                    or fingerprint(package, jobs, options) != self.preview_key
                ):
                    raise ValueError(
                        "The selection or data changed. Press Preview again."
                    )
                labels, counts = summary(jobs, options)
                if not self.confirm(f'Clear {labels} in "{package.name}"?\n{counts}.'):
                    return
                package, jobs, options = self.plan()
                if fingerprint(package, jobs, options) != self.preview_key:
                    raise ValueError(
                        "The selection or data changed during confirmation. Press Preview again."
                    )
                clean(package, jobs, options, disclosure=disclosure)
                self.invalidate()
                self.status.setText(
                    result_guards.append_note(
                        f"Cleared {labels} for {counts}.", disclosure
                    )
                )
            except (ValueError, RuntimeError, TimeoutError) as error:
                self.invalidate()
                self.status.setText(result_guards.append_note(str(error), disclosure))

        def closeEvent(self, event: Any) -> None:
            scripting.close_script_dialog(self, event, KEY)

    return ResetPanel


def main() -> Any:
    """Open the cleanup checklist; no data change on opening."""
    try:
        return scripting.show_script_dialog(panel_type(), KEY)
    except (ValueError, RuntimeError, TimeoutError) as error:
        from fly import ap, qt

        from fly.ap.qt.dialogs import run_standard_message_box

        run_standard_message_box(
            qt,
            ap.fontlab.MainWindow(),
            TITLE,
            str(error),
            "Warning",
            qt.QtGui.QMessageBox.Ok,
        )
        return None


if __name__ == "__main__":
    main()
