from PySide6 import QtCore, QtWidgets, QtGui

from modcore.manager import ModManager
from modcore.mod import ModInfo


class ModInfoWindow(QtWidgets.QDialog):
    def __init__(self, mod:ModInfo, parent_window):
        super().__init__()

        self.mod:ModInfo = mod
        self.modmanager:ModManager = parent_window.modmanager
        self.parent_window = parent_window

        self.setWindowTitle("Mod Info - "+mod.ModName)
        self.mainlayout = QtWidgets.QVBoxLayout(self)
        self.lbl_name = QtWidgets.QLabel(mod.ModName)
        self.lbl_name.setFont(QtGui.QFont("Arial", 14, QtGui.QFont.Bold))
        self.lbl_version = QtWidgets.QLabel("Version: "+mod.Version)
        self.lbl_pckid = QtWidgets.QLabel("Package ID: "+mod.PackageID)
        self.lbl_wgid = QtWidgets.QLabel("wgmods ID: "+mod.ModID)
        self.lbl_desc = QtWidgets.QLabel(mod.Description, wordWrap=True)
        # buttons for uninstalling and toggling
        self.btn_uninstall = QtWidgets.QPushButton("Uninstall")
        self.btn_toggle = QtWidgets.QPushButton("Toggle (Active/Inactive)")
        self.btn_wgmods = QtWidgets.QPushButton("Show on wgmods.net")
        

        self.mainlayout.addWidget(self.lbl_name)
        self.mainlayout.addWidget(self.lbl_version)
        self.mainlayout.addWidget(self.lbl_wgid)
        self.mainlayout.addWidget(self.lbl_pckid)
        self.mainlayout.addWidget(self.lbl_desc)
        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.addWidget(self.btn_uninstall)
        self.hlayout.addWidget(self.btn_toggle)
        self.mainlayout.addLayout(self.hlayout)
        self.setLayout(self.mainlayout)
        self.mainlayout.addWidget(self.btn_wgmods)

        self.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.setFixedSize(self.sizeHint())  # Makes the window non-resizable and just large enough to fit content

        # connect magic
        self.btn_uninstall.clicked.connect(self.uninstall_mod)
        self.btn_toggle.clicked.connect(self.toggle_mod)
        self.btn_wgmods.clicked.connect(self.show_wgmods) 

    @QtCore.Slot()
    def uninstall_mod(self):
        # show confirmation dialog
        msg = QtWidgets.QMessageBox()
        msg.setIcon(QtWidgets.QMessageBox.Question)
        msg.setText("Are you sure you want to uninstall this mod?")
        msg.setWindowTitle("Uninstall "+self.mod.PackageID)
        msg.setStandardButtons(QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        msg.setDefaultButton(QtWidgets.QMessageBox.No)
        ret = msg.exec()

        if ret == QtWidgets.QMessageBox.Yes:
            print("Uninstalling mod: ", self.mod.PackageID)
            resp = self.modmanager.uninstall_mod(self.mod.PackageID)
            msg, err, act = self.modmanager.output_split(resp)
            self.parent_window.update_action_log(msg, err.value, act.value)

            self.close()
        pass

    @QtCore.Slot()
    def toggle_mod(self):
        out = self.modmanager.toggle_mod(self.mod.PackageID)
        resp, err, act = self.modmanager.output_split(out)
        self.parent_window.update_action_log(resp, err.value, act.value)
        self.parent_window.reload_mods()


    @QtCore.Slot()
    def show_wgmods(self):
        if self.mod.ModID != "unknown":
            QtGui.QDesktopServices.openUrl(QtCore.QUrl("https://wgmods.net/"+self.mod.ModID))
        else:
            msg = QtWidgets.QMessageBox()
            msg.setIcon(QtWidgets.QMessageBox.Information)
            msg.setText("This mod is not available on wgmods.net.\nThis may occur if you installed the mod manually.")
            msg.setWindowTitle("Mod not available")
            msg.exec()
