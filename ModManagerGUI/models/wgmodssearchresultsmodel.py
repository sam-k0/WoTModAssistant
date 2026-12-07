from PySide6 import QtCore

from wgmods.data import WGModsSearchResults


class WGModsSearchResultsModel(QtCore.QAbstractTableModel):
    def __init__(self, search_results:WGModsSearchResults, parent=None, search_type:str="start_page"):
        if search_type not in ["start_page", "search_results"]:
            raise ValueError("Invalid search type. Must be 'start_page' or 'search_results'.")
        super(WGModsSearchResultsModel, self).__init__(parent)
        self.search_results = search_results
        self.result_type = search_type

        # Initialize lists based on the search results
        if search_type == "start_page":        
            self.new_mods_list = self.search_results.new_mods_list
            self.recommended_mods_list = self.search_results.recommended_mods_list
            self.updated_mods_list = self.search_results.updated_mods_list
        elif search_type == "search_results": # use the recommended mods list for search results
            self.recommended_mods_list = self.search_results.search_mods_list
            self.new_mods_list = []
            self.updated_mods_list = []

        self.header_labels = ["Mod Name", "Author", "Game Version", "Download URL", "Mod ID"]
    
    def rowCount(self, parent):
        if self.result_type == "start_page":
            return len(self.new_mods_list) + len(self.recommended_mods_list) + len(self.updated_mods_list)
        elif self.result_type == "search_results":
            return len(self.recommended_mods_list)  # search results are stored in recommended_mods_list
        return 0
    
    def columnCount(self, parent):
        return len(self.header_labels)
    
    def data(self, index, role):
        if not index.isValid():
            return None
        if role == QtCore.Qt.DisplayRole:
            # Handle different result types
            if self.result_type == "search_results":
                # For search results, everything is in recommended_mods_list
                if index.row() < len(self.recommended_mods_list):
                    mod = self.recommended_mods_list[index.row()]
                    if index.column() == 0:
                        return mod.mod_name_eng
                    elif index.column() == 1:
                        return mod.author_name
                    elif index.column() == 2:
                        return mod.game_version_human
                    elif index.column() == 3:
                        return mod.download_url
                    elif index.column() == 4:
                        return mod.mod_id
            else:
                # For start_page results, use the original logic
                if index.column() == 0: # The real count of mods is determined by list length.
                    if index.row() < len(self.new_mods_list):
                        return self.new_mods_list[index.row()].mod_name_eng
                    elif index.row() < len(self.new_mods_list) + len(self.recommended_mods_list):
                        return self.recommended_mods_list[index.row() - len(self.new_mods_list)].mod_name_eng
                    else:
                        return self.updated_mods_list[index.row() - len(self.new_mods_list) - len(self.recommended_mods_list)].mod_name_eng
                    
                elif index.column() == 1:
                    if index.row() < len(self.new_mods_list):
                        return self.new_mods_list[index.row()].author_name
                    elif index.row() < len(self.new_mods_list) + len(self.recommended_mods_list):
                        return self.recommended_mods_list[index.row() - len(self.new_mods_list)].author_name
                    else:
                        return self.updated_mods_list[index.row() - len(self.new_mods_list) - len(self.recommended_mods_list)].author_name
                    
                elif index.column() == 2:
                    if index.row() < len(self.new_mods_list):
                        return self.new_mods_list[index.row()].game_version_human
                    elif index.row() < len(self.new_mods_list) + len(self.recommended_mods_list):
                        return self.recommended_mods_list[index.row() - len(self.new_mods_list)].game_version_human
                    else:
                        return self.updated_mods_list[index.row() - len(self.new_mods_list) - len(self.recommended_mods_list)].game_version_human
                    
                elif index.column() == 3:
                    if index.row() < len(self.new_mods_list):
                        return self.new_mods_list[index.row()].download_url
                    elif index.row() < len(self.new_mods_list) + len(self.recommended_mods_list):
                        return self.recommended_mods_list[index.row() - len(self.new_mods_list)].download_url
                    else:
                        return self.updated_mods_list[index.row() - len(self.new_mods_list) - len(self.recommended_mods_list)].download_url
                    
                elif index.column() == 4:
                    if index.row() < len(self.new_mods_list):
                        return self.new_mods_list[index.row()].mod_id
                    elif index.row() < len(self.new_mods_list) + len(self.recommended_mods_list):
                        return self.recommended_mods_list[index.row() - len(self.new_mods_list)].mod_id
                    else:
                        return self.updated_mods_list[index.row() - len(self.new_mods_list) - len(self.recommended_mods_list)].mod_id
        return None
    
    def headerData(self, section, orientation, role):
        if role == QtCore.Qt.DisplayRole:
            if orientation == QtCore.Qt.Horizontal:
                return self.header_labels[section]
        return None
    
    def flags(self, index):
        return QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable
    
    def sort(self, column, order):
        self.layoutAboutToBeChanged.emit()
        if self.result_type == "search_results":
            # For search results, only sort the recommended_mods_list
            if column == 0:
                self.recommended_mods_list.sort(key=lambda x: x.mod_name_eng)
            elif column == 1:
                self.recommended_mods_list.sort(key=lambda x: x.author_name)
            elif column == 2:
                self.recommended_mods_list.sort(key=lambda x: x.game_version_human)
            elif column == 3:
                self.recommended_mods_list.sort(key=lambda x: x.download_url)
            elif column == 4:
                self.recommended_mods_list.sort(key=lambda x: x.mod_id)
            
            if order == QtCore.Qt.DescendingOrder:
                self.recommended_mods_list.reverse()
        else:
            # For start_page results, sort all lists
            if column == 0:
                self.new_mods_list.sort(key=lambda x: x.mod_name_eng)
                self.recommended_mods_list.sort(key=lambda x: x.mod_name_eng)
                self.updated_mods_list.sort(key=lambda x: x.mod_name_eng)
            elif column == 1:
                self.new_mods_list.sort(key=lambda x: x.author_name)
                self.recommended_mods_list.sort(key=lambda x: x.author_name)
                self.updated_mods_list.sort(key=lambda x: x.author_name)
            elif column == 2:
                self.new_mods_list.sort(key=lambda x: x.game_version_human)
                self.recommended_mods_list.sort(key=lambda x: x.game_version_human)
                self.updated_mods_list.sort(key=lambda x: x.game_version_human)
            elif column == 3:
                self.new_mods_list.sort(key=lambda x: x.download_url)
                self.recommended_mods_list.sort(key=lambda x: x.download_url)
                self.updated_mods_list.sort(key=lambda x: x.download_url)
            elif column == 4:
                self.new_mods_list.sort(key=lambda x: x.mod_id)
                self.recommended_mods_list.sort(key=lambda x: x.mod_id)
                self.updated_mods_list.sort(key=lambda x: x.mod_id)
            
            if order == QtCore.Qt.DescendingOrder:
                self.new_mods_list.reverse()
                self.recommended_mods_list.reverse()
                self.updated_mods_list.reverse()
        self.layoutChanged.emit()

