# this_file: tests/_help_widget.py
"""QWidget properties used by App's F1 help on stand-alone test controls."""


class HelpWidget:
    statusTip = ""
    toolTip = ""
    parentWidget = None

    def inherits(self, name: str) -> bool:
        return name in ("QWidget", "QObject")

    def setStatusTip(self, text: str) -> None:
        self.statusTip = text

    def setToolTip(self, text: str) -> None:
        self.toolTip = text

    def setProperty(self, name: str, value: object) -> bool:
        setattr(self, name, value)
        return False  # Qt returns false for dynamic properties.

    def setMaximumHeight(self, height: int) -> None:
        self.maximumHeight = height
