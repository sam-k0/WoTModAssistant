import sys

from PySide6 import QtCore, QtWidgets, QtGui

from modcore.manager import ModManager
from models.wgmodssearchresultsmodel import WGModsSearchResultsModel
from views.downloaddialog import DownloadDialog
from wgmods import WGModsRequest, WGModsSearchResults


class WGModsSearchResultsView(QtWidgets.QWidget):
    def __init__(self,manager:ModManager, parent=None):
        super(WGModsSearchResultsView, self).__init__(parent)
        
        self.modmanager = manager
        self.mainlayout = QtWidgets.QVBoxLayout(self)
        
        # Create the search bar layout
        self.search_layout = QtWidgets.QHBoxLayout()
        self.search_bar = QtWidgets.QLineEdit(self)
        self.search_bar.setPlaceholderText("Search mods...")
        self.search_bar.setClearButtonEnabled(True)
        # Text color follows the active theme stylesheet (dark text in light mode)
        
        # Create search button with spyglass icon
        self.search_button = QtWidgets.QPushButton(self)
        self.search_button.setToolTip("Search for mods")
        self.search_button.setMaximumWidth(40)
        
        # Set spyglass icon based on platform
        if sys.platform == "linux":
            self.search_button.setIcon(QtGui.QIcon.fromTheme("system-search"))
        else:
            self.search_button.setText("🔍")  # Unicode spyglass as fallback
        
        # Add numberic input for version number
        self.game_version_input = QtWidgets.QSpinBox(self)
        self.game_version_input.setRange(0, 999) 
        self.game_version_input.setValue(0)

        # Button for showing default start page
        self.show_start_page_button = QtWidgets.QPushButton("Start Page", self)
        self.show_start_page_button.setToolTip("Show default start page")

        # Add widgets to the search layout
        self.search_layout.addWidget(self.search_bar)
        self.search_layout.addWidget(self.search_button)
        self.search_layout.addWidget(self.game_version_input)
        self.search_layout.addWidget(self.show_start_page_button)
        self.mainlayout.addLayout(self.search_layout)
        
        # Create the table view
        self.table_view = QtWidgets.QTableView(self)
        self.mainlayout.addWidget(self.table_view)
        
        # Create the model and proxy model, empty by default
        empty_json = '{"new": {"count": 0, "results": []}, "recommended": {"count": 0, "results": []}, "updated": {"count": 0, "results": []}}'
        empty_results = WGModsSearchResults(empty_json, "start_page")
        self.model = WGModsSearchResultsModel(empty_results)
        
        self.proxy_model = QtCore.QSortFilterProxyModel(self)
        self.proxy_model.setSourceModel(self.model)
        self.proxy_model.setFilterCaseSensitivity(QtCore.Qt.CaseInsensitive)
        self.proxy_model.setFilterKeyColumn(-1)  # Filter all columns
        
        self.table_view.setModel(self.proxy_model)
        self.table_view.setSortingEnabled(True)
        self.table_view.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table_view.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.table_view.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.table_view.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.table_view.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table_view.setShowGrid(True)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSortingEnabled(True)
        self.table_view.sortByColumn(0, QtCore.Qt.AscendingOrder)
        self.table_view.resizeColumnsToContents()
        self.table_view.resizeRowsToContents()
        self.table_view.setWordWrap(True)
        self.table_view.verticalHeader().setVisible(False)
        
        # connect signals
        self.search_bar.textChanged.connect(self.filter_mods)
        self.search_bar.returnPressed.connect(self.perform_search)
        self.search_button.clicked.connect(self.perform_search)
        self.table_view.clicked.connect(self.table_view_left_click)
        self.show_start_page_button.clicked.connect(self.show_start_page)

        # Show the start page by default
        self.show_start_page()

    def get_start_page(self):
        try:
            search_results = WGModsRequest().get_start_page("en", 20,20,20, self.game_version_input.value())
            if search_results is None:
                raise Exception("Failed to get search results from wgmods.net")
        except Exception as e:
            print(f"Error loading mod browser data: {e}")
            # Create empty search results as fallback with proper structure
            empty_json = '{"new": {"count": 0, "results": []}, "recommended": {"count": 0, "results": []}, "updated": {"count": 0, "results": []}}'
            search_results = WGModsSearchResults(empty_json, "start_page")
        return search_results

    
    def filter_mods(self, text):
        self.proxy_model.setFilterFixedString(text)

    @QtCore.Slot()
    def perform_search(self):
        search_text = self.search_bar.text().strip()
        if search_text:
            print(f"Searching wgmods for: {search_text}")
            # Perform the search using wgmods.WGModsRequest().get_search_results()

            search_results = WGModsRequest().get_search_results(search_text, "en", 20, self.game_version_input.value())
            if search_results:
                self.model = WGModsSearchResultsModel(search_results, search_type="search_results")
                self.proxy_model.setSourceModel(self.model)
                self.table_view.setModel(self.proxy_model)
                self.table_view.resizeColumnsToContents()
                self.table_view.resizeRowsToContents()  
        else:
            # Clear filter if search is empty
            self.proxy_model.setFilterFixedString("")

    @QtCore.Slot()
    def show_start_page(self):
        results = self.get_start_page()
        self.model = WGModsSearchResultsModel(results, search_type="start_page")
        self.proxy_model.setSourceModel(self.model)
        self.table_view.setModel(self.proxy_model)
        self.table_view.resizeColumnsToContents()
        self.table_view.resizeRowsToContents()

    @QtCore.Slot()
    def table_view_left_click(self):
        # get the associated download info
        index = self.table_view.currentIndex()
        download_url = self.proxy_model.data(self.proxy_model.index(index.row(), 3))
        mod_name = self.proxy_model.data(self.proxy_model.index(index.row(), 0))
        game_version = self.proxy_model.data(self.proxy_model.index(index.row(), 2))
        author = self.proxy_model.data(self.proxy_model.index(index.row(), 1))
        modid = self.proxy_model.data(self.proxy_model.index(index.row(), 4))

        if author == None:
            author = "Unknown"
        # create a download dialog window
        download_dialog = DownloadDialog(download_url, mod_name, game_version, author, modid, self.modmanager)
        download_dialog.exec()