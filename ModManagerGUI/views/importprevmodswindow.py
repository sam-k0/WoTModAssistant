from PySide6 import QtCore, QtWidgets

from modcore.manager import ModManager


class ImportPrevModsWindow(QtWidgets.QDialog):
    def __init__(self, parent_window):
        super().__init__()

        self.modmanager: ModManager= parent_window.modmanager
        self.parent_window = parent_window

        self.setWindowTitle("Import mods from previous version")
        
        # Main layout
        self.mainlayout = QtWidgets.QVBoxLayout(self)
        self.mainlayout.setContentsMargins(10, 10, 10, 10)  # Adjust margins (left, top, right, bottom)
        self.mainlayout.setSpacing(5)  # Adjust spacing between widgets

        self.lbl_title = QtWidgets.QLabel("Import mods to a version")
        self.cbb_mod_folders = QtWidgets.QComboBox()
        self.cbb_target_folders = QtWidgets.QComboBox()
        self.btn_import = QtWidgets.QPushButton("Import")
        self.btn_cancel = QtWidgets.QPushButton("Cancel")

        # Set QLabel to avoid expanding unnecessarily
        self.lbl_title.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)

        # Form layout for source and destination version selectors
        self.formlayout = QtWidgets.QFormLayout()
        self.formlayout.setFormAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.formlayout.addRow("Import from:", self.cbb_mod_folders)
        self.formlayout.addRow("Import to:", self.cbb_target_folders)

        # Add widgets to layout
        self.mainlayout.addWidget(self.lbl_title)
        self.mainlayout.addLayout(self.formlayout)

        # Button layout
        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.setSpacing(5)  # Reduce spacing between buttons
        self.hlayout.addWidget(self.btn_import)
        self.hlayout.addWidget(self.btn_cancel)
        self.mainlayout.addLayout(self.hlayout)
        
        # Set layout to the dialog
        self.setLayout(self.mainlayout)

        # Adjust the window size to fit contents tightly
        self.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.setFixedSize(self.sizeIncrement())  
        
        self.update_mod_folders()

        # Connect signals
        self.btn_import.clicked.connect(self.import_mods)
        self.btn_cancel.clicked.connect(self.close)

    def update_mod_folders(self):
        jsonobj, err, act = self.modmanager.output_split_json(self.modmanager.get_folders())
        folders = jsonobj
        self.cbb_mod_folders.clear()
        for folder in folders:
            self.cbb_mod_folders.addItem(folder)

        self.cbb_target_folders.clear()
        for folder in folders:
            self.cbb_target_folders.addItem(folder)
        # set the current index to the newest version
        self.cbb_target_folders.setCurrentIndex(len(folders)-1)

    @QtCore.Slot()
    def import_mods(self):
        folder = self.cbb_mod_folders.currentText()
        target = self.cbb_target_folders.currentText()
        if folder == target:
            self.parent_window.show_error("Source and target versions cannot be the same.", "Error: Invalid selection")
            return
        response = self.modmanager.move_to_newest_from(folder, target)
        msg, err, act = self.modmanager.output_split(response)
        if err.value != 0:
            self.parent_window.show_error(f"An error occurred.\n{msg}", "Error: Could not move mods")
        self.parent_window.update_action_log(msg, err.value, act.value)
        self.close()
