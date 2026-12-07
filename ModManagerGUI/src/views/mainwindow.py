#type: ignore
import sys

from PySide6 import QtCore, QtWidgets, QtGui

from modcore import ModManager, VERSION, ConfigIO, Config, ModInfo
from models import ModsTableModel
from views.settingstabview import SettingsTabView
from views.wgmodssearchresultsview import WGModsSearchResultsView
from views.modinfowindow import ModInfoWindow
from views.importprevmodswindow import ImportPrevModsWindow
from views.exportprevmodswindow import ExportPrevModsWindow


class MainWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.modmanager = None
        # Setup config
        try:
            self.modmanager = ModManager(json_output=True)
        except Exception as e: # not set up
            self.show_error(
                "There is no config file yet. Please select your World of Tanks install directory in the next step.\n(Where WorldOfTanks.exe is).",
                "Needs setting up config", 
                QtWidgets.QMessageBox.Icon.Warning)
            path = self.setup_game_dir()
            conf = Config(GameInstallDir=path)
            ConfigIO.write_config(config=conf)
            self.modmanager = ModManager(json_output=True)

        self.setWindowTitle(f"WoT Mod Manager {VERSION}")

        # Tabs
        self.tabs = QtWidgets.QTabWidget(self)
        self.main_tab = QtWidgets.QWidget()
        self.mainlayout = QtWidgets.QVBoxLayout(self.main_tab)

        #region Main Tab widgets
        self.lbl_installed = QtWidgets.QLabel("Installed", alignment=QtCore.Qt.AlignCenter)
        self.lbl_installed.setFont(QtGui.QFont("Arial", 20, QtGui.QFont.Bold))

        self.lbl_details = QtWidgets.QLabel("Details", alignment=QtCore.Qt.AlignCenter)
        self.lbl_description = QtWidgets.QLabel("Description", alignment=QtCore.Qt.AlignCenter, wordWrap=True)
        self.lbl_inspect_mod_help = QtWidgets.QLabel("Tip: Right click a list entry to see details.", alignment=QtCore.Qt.AlignCenter, wordWrap=True)
        self.lbl_action_log = QtWidgets.QLabel("Action log", alignment=QtCore.Qt.AlignCenter)
        self.lbl_action_log.setWordWrap(True)

        # Mod table view
        self.mod_table_view = QtWidgets.QTableView(self)
        self.mod_table_view.setModel(ModsTableModel([]))
        self.mod_table_view.setSortingEnabled(True)
        self.mod_table_view.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.mod_table_view.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.mod_table_view.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
    # Use ResizeToContents for rows so they don't stretch vertically
        self.mod_table_view.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.mod_table_view.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.mod_table_view.setShowGrid(True)
        self.mod_table_view.setAlternatingRowColors(False)
        self.mod_table_view.setSortingEnabled(True)
        self.mod_table_view.sortByColumn(0, QtCore.Qt.AscendingOrder)
        self.mod_table_view.resizeColumnsToContents()
        self.mod_table_view.resizeRowsToContents()
    # Allow the table to adjust itself to contents and expand when the window resizes
        self.mod_table_view.setSizeAdjustPolicy(QtWidgets.QAbstractScrollArea.AdjustToContents)
        self.mod_table_view.setWordWrap(True)
        self.mod_table_view.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.mod_table_view.verticalHeader().setVisible(False)  # Hide vertical header

        # Buttons
        self.btn_refresh = QtWidgets.QPushButton("Refresh mods")
        self.btn_refresh.setToolTip("Refresh the list of installed mods")

        self.btn_inspect = QtWidgets.QPushButton("Mod details...")
        self.btn_inspect.setToolTip("Manage the selected mod")

        self.btn_toggle = QtWidgets.QPushButton("Toggle (Active/Inactive)")
        self.btn_toggle.setToolTip("Toggle the selected mod between active and inactive")

        self.btn_install = QtWidgets.QPushButton("Install mod")
        self.btn_install.setToolTip("Install a mod from a .wotmod file")

        self.btn_moveall = QtWidgets.QPushButton("Import mods to a version")
        self.btn_moveall.setToolTip("Import mods from a previous game version to a chosen version")

        self.btn_disableall = QtWidgets.QPushButton("Disable all mods")
        self.btn_disableall.setToolTip("Disable all installed mods")

        self.btn_enableall = QtWidgets.QPushButton("Enable all mods")
        self.btn_enableall.setToolTip("Enable all installed mods")

        self.btn_moveall_to_prev = QtWidgets.QPushButton("Move all mods to a previous version")
        self.btn_moveall_to_prev.setToolTip("Move all mods to a previous game version")

        if sys.platform == "linux":
            self.btn_disableall.setIcon(QtGui.QIcon.fromTheme("edit-delete"))
            self.btn_enableall.setIcon(QtGui.QIcon.fromTheme("emblem-default"))
            self.btn_refresh.setIcon(QtGui.QIcon.fromTheme("view-refresh"))
            self.btn_toggle.setIcon(QtGui.QIcon.fromTheme("object-flip-horizontal"))
            self.btn_install.setIcon(QtGui.QIcon.fromTheme("list-add"))
            self.btn_moveall.setIcon(QtGui.QIcon.fromTheme("go-next"))
            self.btn_moveall_to_prev.setIcon(QtGui.QIcon.fromTheme("go-previous"))
            self.btn_inspect.setIcon(QtGui.QIcon.fromTheme("document-open"))

        # Set up main layout
        self.mainlayout.addSpacing(10)
        self.mainlayout.addWidget(self.lbl_installed)
        # Give the mod table all available vertical space
        self.mainlayout.addWidget(self.mod_table_view, 1)
        # Details
        self.mainlayout.addWidget(self.lbl_details)
        self.mainlayout.addWidget(self.lbl_description)
        self.mainlayout.addWidget(self.lbl_inspect_mod_help)

        # Button rows
        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.addWidget(self.btn_refresh)
        self.hlayout.addWidget(self.btn_inspect)
        self.mainlayout.addLayout(self.hlayout)

        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.addWidget(self.btn_toggle)
        self.hlayout.addWidget(self.btn_install)
        self.mainlayout.addLayout(self.hlayout)

        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.addWidget(self.btn_enableall)
        self.hlayout.addWidget(self.btn_disableall)
        self.mainlayout.addLayout(self.hlayout)

        self.hlayout = QtWidgets.QHBoxLayout()
        self.hlayout.addWidget(self.btn_moveall)
        self.hlayout.addWidget(self.btn_moveall_to_prev)
        self.mainlayout.addLayout(self.hlayout)
        self.mainlayout.addWidget(self.lbl_action_log)
        #endregion

        
        #region Settings Tab
        self.settings_tab = QtWidgets.QWidget()
        self.settings_layout = QtWidgets.QVBoxLayout(self.settings_tab)
        self.settings_view = SettingsTabView(self.modmanager, QtWidgets.QApplication.instance())
        self.settings_layout.addWidget(self.settings_view, alignment=QtCore.Qt.AlignCenter)
        #endregion

        #region Mod Browser Tab
        self.mod_browser_tab = QtWidgets.QWidget()
        self.mod_browser_layout = QtWidgets.QVBoxLayout(self.mod_browser_tab)
        self.mod_browser_view = WGModsSearchResultsView(self.modmanager)
        self.mod_browser_layout.addWidget(self.mod_browser_view)
        #endregion


        # Add tabs to the tab widget
        self.tabs.addTab(self.main_tab, "Main")
        self.tabs.addTab(self.settings_tab, "Settings")
        self.tabs.addTab(self.mod_browser_tab, "Mod Browser")

        # Set the main layout of the window
        self.mainlayout = QtWidgets.QVBoxLayout(self)
        self.mainlayout.addWidget(self.tabs)

        # Connect signals
        self.btn_refresh.clicked.connect(self.reload_mods_gui)
        self.btn_inspect.clicked.connect(self.show_mod_details_window_from_btn)
        self.btn_install.clicked.connect(self.install_mod)
        self.btn_toggle.clicked.connect(self.toggle_mod)
        self.btn_disableall.clicked.connect(self.disable_all)
        self.btn_enableall.clicked.connect(self.enable_all)
        self.btn_moveall.clicked.connect(self.move_all_mods)
        #register table view click event
        self.mod_table_view.clicked.connect(self.display_mod_details)
        
        self.mod_table_view.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.mod_table_view.customContextMenuRequested.connect(self.show_mod_details_window)
        self.btn_moveall_to_prev.clicked.connect(self.move_all_mods_to_prev)

        self.reload_mods()

        # detect drag and drop
        self.setAcceptDrops(True)
    
    def update_action_log(self, message:str, errcode:int=0,actioncode:int=-99):
        # only include error and action code if they are not the default
        errmessage = f"Error! Errcode: {errcode}\n" if errcode != 0 else "Success: " # default error code is 0
        actionmessage = f"Action code: {actioncode}" if actioncode != -99 else ""
        self.lbl_action_log.setText(f"{errmessage} {message} ({actionmessage})")

    @QtCore.Slot() # The actual function that will be called when the refresh button is clicked
    def reload_mods_gui(self):
        self.reload_mods(updateLog=True)

    # When having to reload the mods list internally, 
    # use this function to avoid updating the action log and possibly overwriting an error message
    def reload_mods(self, updateLog:bool=False):
        try:
            resp, err, action = self.modmanager.output_split(self.modmanager.list_mods())
            if err.value != 0:
                self.update_action_log(resp, err.value, action.value)
                return
            
            mods_list = self.modmanager.parse_mods_list(resp)

            self.mod_model = ModsTableModel(mods_list)
            self.mod_table_view.setModel(self.mod_model)

            if updateLog:
                self.update_action_log("Successfully refreshed mods", err.value, action.value)
        except Exception as e:
            # Show qt popup message box
            self.show_error("Could not refresh mods: "+str(e), "Error: Could not refresh mods")

            # Set some dummy mods
            mods = [ModInfo("Dummy Mod","wgi231", "com.dummy.mod", "1.0", "This is a dummy mod", "dummy.wotmod", True)]
            self.mod_model = ModsTableModel(mods)
            self.mod_table_view.setModel(self.mod_model)

    def setup_game_dir(self)->str:
        while True:
            # open file dialog
            folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Select game directory")
            if folder:
                return folder
            else:
                self.show_error("No directory selected. Please select the game directory.", "Error: No directory selected")

    def confirm_upgrade(self, package_id:str, installed_version:str, new_version:str)->bool:
        """Ask the user whether an already-installed version may be replaced."""
        msg = QtWidgets.QMessageBox(self)
        msg.setIcon(QtWidgets.QMessageBox.Question)
        msg.setText(f"Mod {package_id} is already installed with version {installed_version}\nYou are about to install {new_version}\nDo you want to uninstall the old version?")
        msg.setWindowTitle("Version upgrade: "+package_id)
        msg.setStandardButtons(QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        msg.setDefaultButton(QtWidgets.QMessageBox.Yes)
        return msg.exec() == QtWidgets.QMessageBox.Yes

    @QtCore.Slot()
    def install_mod(self):
        # open file dialog
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select mod file")
        if filename:
            try:
                out = self.modmanager.install_mod(filename, confirm_upgrade=self.confirm_upgrade)
                resp, err, act = self.modmanager.output_split(out)
                self.update_action_log(resp, err.value, act.value)
                self.reload_mods()
            except Exception as e:
                self.show_error("Could not install mod: "+str(e), "Error: Could not install mod")
        else:
            self.show_error("No file selected", "Error: No file selected")
    
    # show mod details when a mod is selected
    @QtCore.Slot()
    def display_mod_details(self):
        
        index = self.mod_table_view.currentIndex()
        # get mod from index
        mod:ModInfo = index.data(QtCore.Qt.UserRole)
        if mod is not None:
            mod:ModInfo = index.data(QtCore.Qt.UserRole)
            self.lbl_details.setText(f"{mod.ModName} (v{mod.Version}) - {mod.PackageID}")
            self.lbl_description.setText(mod.Description)

    # Handler for right-clicking a mod
    @QtCore.Slot(QtCore.QPoint)
    def show_mod_details_window(self, index):
        index = self.mod_table_view.indexAt(index)
        if not index.isValid():
            return

        mod:ModInfo= index.data(QtCore.Qt.UserRole)
        if mod is None:
            print("No mod selected")
            return
        secondary = ModInfoWindow(mod, self)
        secondary.exec()
        # Reload mods in case the mod was toggled or changed
        self.reload_mods()

    @QtCore.Slot()
    def show_mod_details_window_from_btn(self):
        index = self.mod_table_view.currentIndex()
        if not index.isValid():
            print("No mod selected")
            return

        #toggle
        mod:ModInfo = index.data(QtCore.Qt.UserRole)
        secondary = ModInfoWindow(mod, self)
        secondary.exec()
        # Reload mods in case the mod was toggled or changed
        self.reload_mods()

    @QtCore.Slot()
    def toggle_mod(self):
        index = self.mod_table_view.currentIndex()
        if not index.isValid():
            print("No mod selected")
            return

        #toggle
        mod:ModInfo = index.data(QtCore.Qt.UserRole)
        print("Toggling mod: ", mod.ModName)
        out = self.modmanager.toggle_mod(mod.PackageID)
        resp, err, act = self.modmanager.output_split(out)
        self.update_action_log(resp, err.value, act.value)
        # refresh the mod list
        self.reload_mods()
        
    @QtCore.Slot()
    def disable_all(self):
        out = self.modmanager.set_all(False)
        resp, err, act = self.modmanager.output_split(out)
        self.update_action_log(resp, err.value, act.value)
        self.reload_mods()
    
    @QtCore.Slot()
    def enable_all(self):
        out = self.modmanager.set_all(True)
        resp, err, act = self.modmanager.output_split(out)
        self.update_action_log(resp, err.value, act.value)
        self.reload_mods()

    @QtCore.Slot()
    def move_all_mods(self):
        # use the new ImportPrevModsWindow
        imp = ImportPrevModsWindow(self)
        imp.exec()
        self.reload_mods()

    @QtCore.Slot()
    def move_all_mods_to_prev(self):
        # use the new ExportPrevModsWindow
        exp = ExportPrevModsWindow(self)
        exp.exec()
        self.reload_mods()
        
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    # Reimplement dropEvent to handle the file drop
    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()  # List of QUrls
            file_paths = [url.toLocalFile() for url in urls]  # Convert QUrls to local file paths

            for file_path in file_paths:
                print("Dropped file: ", file_path)
                # check if its a wotmod file
                if file_path.endswith(".wotmod"):
                    out = self.modmanager.install_mod(file_path, confirm_upgrade=self.confirm_upgrade)
                    resp, err, act = self.modmanager.output_split(out)
                    if err.value != 0:
                        self.show_error(resp, "Error: Could not install mod")
                    self.update_action_log(resp, err.value, act.value)
                    self.reload_mods()
                else:
                    self.show_error("Only .wotmod files are supported yet", "Error: Unsupported file type")
        else:
            event.ignore()


    def show_error(self, message:str, title:str, icon=QtWidgets.QMessageBox.Critical):
        msg = QtWidgets.QMessageBox()
        msg.setIcon(icon)
        prefix = "Error: "
        if icon == QtWidgets.QMessageBox.Information:
            prefix = "Info: "
        msg.setText(prefix+message)
        msg.setWindowTitle(title)
        msg.exec()
