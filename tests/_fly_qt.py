# this_file: tests/_fly_qt.py
"""Qt doubles for the real ``fontui.fly_page`` in tests that replace Qt.

The panels of the studios build a real ``FlyPage``. This module gives that one
App module the few Qt classes it uses, so each test file keeps its own doubles
for the controls it checks. The layout itself is tested over real Qt in FontLab
App (test_fontui_fly.py).
"""

from types import SimpleNamespace as NS
from typing import Any


class _Signal:
    def __init__(self) -> None:
        self.slots: list[Any] = []

    def connect(self, slot: Any) -> None:
        self.slots.append(slot)

    def disconnect(self, slot: Any) -> None:
        self.slots.remove(slot)

    def emit(self, *args: Any) -> None:
        for slot in list(self.slots):
            slot(*args)


class _Widget:
    """A widget, or a layout on a widget; drawing and sizing calls do nothing."""

    SIGNALS = ("destroyed", "textChanged", "clicked", "toggled", "itemChanged")

    def __init__(self, *args: Any) -> None:
        self._text = next((a for a in args if isinstance(a, str)), "")
        self._checked = False
        self._layout: Any = None
        for name in self.SIGNALS:
            setattr(self, name, _Signal())

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        return lambda *args, **kwargs: None

    def layout(self) -> Any:
        return self._layout

    def sizeHint(self) -> Any:
        return NS(width=lambda: 0, height=lambda: 0)

    def text(self) -> str:
        return self._text

    def setText(self, text: str) -> None:
        self._text = text
        self.textChanged.emit(text)

    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, checked: bool) -> None:
        changed = self._checked != bool(checked)
        self._checked = bool(checked)
        if changed:
            self.toggled.emit(self._checked)


class _Layout(_Widget):
    def __init__(self, parent: Any = None) -> None:
        super().__init__()
        if parent is not None:
            parent._layout = self


class _Item:
    def __init__(self, text: str) -> None:
        self._text, self._check = text, 0

    def text(self) -> str:
        return self._text

    def setFlags(self, flags: Any) -> None:
        pass

    def checkState(self) -> int:
        return self._check

    def setCheckState(self, state: int) -> None:
        self._check = state


class _List(_Widget):
    def __init__(self, *args: Any) -> None:
        super().__init__(*args)
        self.items: list[_Item] = []
        self.row, self.blocked = -1, False
        self.currentTextChanged = _Signal()

    def addItem(self, item: _Item) -> None:
        self.items.append(item)

    def addItems(self, texts: Any) -> None:
        self.items.extend(_Item(text) for text in texts)

    def clear(self) -> None:
        self.items, self.row = [], -1

    def count(self) -> int:
        return len(self.items)

    def item(self, row: int) -> _Item:
        return self.items[row]

    def currentItem(self) -> _Item | None:
        return self.items[self.row] if 0 <= self.row < len(self.items) else None

    def setCurrentRow(self, row: int) -> None:
        self.row = row
        if not self.blocked and self.currentItem() is not None:
            self.currentTextChanged.emit(self.currentItem().text())

    def blockSignals(self, blocked: bool) -> bool:
        before, self.blocked = self.blocked, bool(blocked)
        return before

    def sizeHintForRow(self, row: int) -> int:
        return 16

    def frameWidth(self) -> int:
        return 0


def install_fly_page(monkeypatch: Any) -> None:
    """Point the loaded ``fly_page`` module at these doubles until the test ends."""
    from fontlabapp.fontui.fly import FlyPage

    gui = NS(
        QWidget=_Widget,
        QSplitter=_Widget,
        QVBoxLayout=_Layout,
        QHBoxLayout=_Layout,
        QLabel=_Widget,
        QLineEdit=_Widget,
        QPushButton=_Widget,
        QCheckBox=_Widget,
        QListWidget=_List,
        QListWidgetItem=_Item,
    )
    qt = NS(
        Horizontal=1,
        ItemIsUserCheckable=16,
        ItemIsEnabled=32,
        ItemIsSelectable=1,
        Unchecked=0,
        Checked=2,
    )
    module = FlyPage.__init__.__globals__
    monkeypatch.setitem(module, "QtGui", gui)
    monkeypatch.setitem(module, "QtCore", NS(Qt=qt))
