from PySide6 import QtCore, QtWidgets

from modcore.manager import ModManager


# Window popup to export mods to a previous version
class ExportPrevModsWindow(QtWidgets.QDialog):
    def __init__(self, parent_window):
        super().__init__()

        self.modmanager: ModManager = parent_window.modmanager
        self.parent_window = parent_window

        self.setWindowTitle("Export mods to a previous version")
        
        # Main layout
        self.mainlayout = QtWidgets.QVBoxLayout(self)
        self.mainlayout.setContentsMargins(10, 10, 10, 10)  # Adjust margins (left, top, right, bottom)
        self.mainlayout.setSpacing(5)  # Adjust spacing between widgets

        self.lbl_title = QtWidgets.QLabel("Export mods to a previous version")
        self.cbb_mod_folders = QtWidgets.QComboBox()
        self.btn_export = QtWidgets.QPushButton("Export")
        self.btn_cancel = QtWidgets.QPushButton("Cancel")

        # Set QLabel to avoid expanding unnecessarily
        self.lbl_title.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)

        # Add widgets to layout
        self.mainlayout.addWidget(self.lbl_title)
        self.mainlayout.addWidget(self.cbb_mod_folders)
        
        # Button layout
        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.setSpacing(5)  # Reduce spacing between buttons
        self.hlayout.addWidget(self.btn_export)
        self.hlayout.addWidget(self.btn_cancel)
        self.mainlayout.addLayout(self.hlayout)
        
        # Set layout to the dialog
        self.setLayout(self.mainlayout)

        # Adjust the window size to fit contents tightly
        self.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.setFixedSize(self.sizeIncrement())  
        
        self.update_mod_folders()

        # Connect signals
        self.btn_export.clicked.connect(self.export_mods)
        self.btn_cancel.clicked.connect(self.close)

    def update_mod_folders(self):
        folders, err, act = self.modmanager.output_split_json(self.modmanager.get_folders())
        self.cbb_mod_folders.clear()
        for folder in folders:
            self.cbb_mod_folders.addItem(folder)

        # set the current index to the newest version
        self.cbb_mod_folders.setCurrentIndex(len(folders)-1)

    @QtCore.Slot()
    def export_mods(self):
        folder = self.cbb_mod_folders.currentText()
        response = self.modmanager.move_from_newest_to(folder)
        msg, err, act = self.modmanager.output_split(response)
        if err.value != 0:
            self.parent_window.show_error(f"An error occurred.\n{msg}", "Error: Could not move mods")
        self.parent_window.update_action_log(msg, err.value, act.value)
        self.close()
