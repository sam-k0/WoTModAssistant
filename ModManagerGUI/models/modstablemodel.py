from PySide6 import QtCore

from modcore.mod import ModInfo


class ModsTableModel(QtCore.QAbstractTableModel):
    def __init__(self, mods:list, parent=None):
        super(ModsTableModel, self).__init__(parent)
        self.mods = mods
        self.header_labels = ["Name", "Mod Version", "Enabled"]

    def rowCount(self, parent):
        return len(self.mods)

    def columnCount(self, parent):
        return len(self.header_labels)

    def data(self, index, role):
        if not index.isValid():
            return None
        mod:ModInfo= self.mods[index.row()]
        if role == QtCore.Qt.DisplayRole:
            if index.column() == 0:
                return mod.ModName
            elif index.column() == 1:
                return mod.Version
            elif index.column() == 2:
                return "Yes" if mod.IsEnabled else "No"
        elif role == QtCore.Qt.UserRole:
            return mod
        return None

    def headerData(self, section, orientation, role):
        if role == QtCore.Qt.DisplayRole:
            if orientation == QtCore.Qt.Horizontal:
                return self.header_labels[section]
        return None

    def sort(self, column, order):
        self.layoutAboutToBeChanged.emit()
        if column == 0:
            self.mods.sort(key=lambda x: x.ModName)
        elif column == 1:
            self.mods.sort(key=lambda x: x.Version)
        elif column == 2:
            self.mods.sort(key=lambda x: x.IsEnabled)
        if order == QtCore.Qt.DescendingOrder:
            self.mods.reverse()
        self.layoutChanged.emit()
