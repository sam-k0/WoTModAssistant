#type:ignore
import webbrowser
import os
import zipfile
import shutil
import xml.etree.ElementTree as ET

from PySide6 import QtCore, QtWidgets, QtGui

from modcore.manager import ModManager
from modcore.config import ConfigIO
from wgmods import download_from_url


# Download dialog window class
class DownloadDialog(QtWidgets.QDialog):
    def __init__(self, download_url:str, mod_name:str, game_version:str, author:str, modid:int, manager:ModManager,parent=None):
        super(DownloadDialog, self).__init__(parent)
        self.modmanager = manager
        self.download_url = download_url
        self.mod_name = mod_name
        self.game_version = game_version
        self.author = author
        self.modid = modid

        #download things
        self.download_methods = {"wotmod": self.download_install_wotmod,
                                 "zip": self.download_install_zip}
        
        # window stuff
        self.setWindowTitle(f"Download mod?")
        self.mainlayout = QtWidgets.QVBoxLayout(self)
        #self.lbl_info = QtWidgets.QLabel("Download information for:")
        self.lbl_name = QtWidgets.QLabel(self.mod_name, wordWrap=True)
        self.lbl_name.setFont(QtGui.QFont("Arial", 14, QtGui.QFont.Bold))
        self.lbl_version = QtWidgets.QLabel("<b>For Game Version</b>: "+self.game_version)
        self.lbl_wgid = QtWidgets.QLabel("<b>wgmods ID</b>: "+str(self.modid))
        self.lbl_author = QtWidgets.QLabel("<b>Author</b>: "+self.author)
        # get the last part of the download URL, the filetype
        self.lbl_download_url = QtWidgets.QLabel("<b>Download type</b>: "+self.download_url.split(".")[-1], wordWrap=True)
        # progressbar for download
        self.progressbar = QtWidgets.QProgressBar(self)
        # set to hidden by default
        self.progressbar.hide()

        # buttons
        self.download_button = QtWidgets.QPushButton("Download and install", self)
        self.wgmodspage_button = QtWidgets.QPushButton("Show on wgmods.net", self)

        # add widgets to layout
        #self.mainlayout.addWidget(self.lbl_info)
        self.mainlayout.addWidget(self.lbl_name)
        self.mainlayout.addWidget(self.lbl_version)
        self.mainlayout.addWidget(self.lbl_wgid)
        self.mainlayout.addWidget(self.lbl_author)
        self.mainlayout.addWidget(self.lbl_download_url)

        self.mainlayout.addWidget(self.download_button)
        self.mainlayout.addWidget(self.wgmodspage_button)
        self.mainlayout.addWidget(self.progressbar)
        # spacing policy
        self.setSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Preferred)
        self.setMinimumWidth(400)  # Set a minimum width for better spacing
        self.resize(self.sizeHint())
        
        # connect signals
        self.download_button.clicked.connect(self.download_mod)
        self.wgmodspage_button.clicked.connect(self.open_wgmods_page)

        # set download button to disabled if download is not a .wotmod or .zip file
        #if not self.download_url.endswith(".wotmod"):
        #    self.download_button.setEnabled(False)
        #    self.download_button.setToolTip("Not available yet.")

        if not self.download_url.split(".")[-1] in self.download_methods.keys():
            self.download_button.setEnabled(False)
            self.download_button.setToolTip("Not available yet.")
    
    @QtCore.Slot()
    def download_mod(self):
        print("Downloading mod from URL:", self.download_url)
        # get the download directory
        download_dir = ConfigIO.get_download_folder()
        # clear download directory
        print("Clearing download directory at ", download_dir)
        ConfigIO.clear_download_folder()

        self.download_methods[self.download_url.split(".")[-1].replace(".","")](download_url=self.download_url)

    @QtCore.Slot()
    def open_wgmods_page(self):
        print("Opening mod page on WGMods for mod ID:", self.modid)
        webbrowser.open(f"https://wgmods.net/{self.modid}")

    # Unpacks a .wotmod file, injects the mod ID into the meta.xml file, and repacks the .wotmod file
    def inject_wgmodid_to_meta(self, localpath:str):
        print("Extracting mod to ", ConfigIO.get_extract_folder())
        target = ConfigIO.get_extract_folder() + os.sep + self.mod_name
        with zipfile.ZipFile(localpath, 'r') as zip_ref:
            zip_ref.extractall(target)
        
        # find the meta.xml file
        metafile = None
        for root, dirs, files in os.walk(target):
            for file in files:
                if file == "meta.xml":
                    metafile = os.path.join(root, file)
                    break
            if metafile != None:
                break
        # add the mod ID to the meta.xml file
        if metafile != None:
            tree = ET.parse(metafile)
            root = tree.getroot()
            existing = root.find("wgid")
            if existing is not None:
                existing.text = str(self.modid)
            else:
                modid = ET.SubElement(root, "wgid")
                modid.text = str(self.modid)
            tree.write(metafile)
            print("Added mod ID to meta.xml file for mod:", self.mod_name)
        else:
            raise FileNotFoundError(f"Failed to add mod ID to meta.xml file for mod: {self.mod_name}")
        
                # repack the mod back to a .wotmod file
        with zipfile.ZipFile(localpath, 'w') as zip_ref:
            for root, dirs, files in os.walk(target):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, target)
                    zip_ref.write(file_path, arcname)
        
        print("Repacked mod to ", localpath)

    # Injects the wgmods id into the meta.xml of every .wotmod found in a directory
    def inject_wgmodid_to_all_meta(self, directory:str):
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith(".wotmod"):
                    wotmod_path = os.path.join(root, file)
                    target = ConfigIO.get_extract_folder() + os.sep + file
                    with zipfile.ZipFile(wotmod_path, 'r') as zip_ref:
                        zip_ref.extractall(target)
                    
                    # find the meta.xml file
                    metafile = None
                    for r, d, f in os.walk(target):
                        for mf in f:
                            if mf == "meta.xml":
                                metafile = os.path.join(r, mf)
                                break
                        if metafile is not None:
                            break
                    
                    if metafile is not None:
                        tree = ET.parse(metafile)
                        root_el = tree.getroot()
                        existing = root_el.find("wgid")
                        if existing is not None:
                            existing.text = str(self.modid)
                        else:
                            modid = ET.SubElement(root_el, "wgid")
                            modid.text = str(self.modid)
                        tree.write(metafile)
                        print("Added mod ID to meta.xml file for:", file)
                    else:
                        raise FileNotFoundError(f"Failed to add mod ID to meta.xml file for: {file}")
                    
                    # repack the mod back to a .wotmod file
                    with zipfile.ZipFile(wotmod_path, 'w') as zip_ref:
                        for r, d, f in os.walk(target):
                            for ff in f:
                                file_path = os.path.join(r, ff)
                                arcname = os.path.relpath(file_path, target)
                                zip_ref.write(file_path, arcname)
                    
                    shutil.rmtree(target, ignore_errors=True)

    def callback_progress(self, downloaded:int, total:int):
        self.progressbar.show()
        self.progressbar.setMaximum(total)
        self.progressbar.setValue(downloaded)
        if downloaded == total:
            self.progressbar.hide()
            # set the download button to disabled
            self.download_button.setEnabled(False)
            self.download_button.setText("Installed!")
            self.download_button.setToolTip("Already installed!")

    def download_install_wotmod(self, download_url:str):
        localfilename = download_url.split("/")[-1] # get the filename from the URL
        localpath = os.path.join(ConfigIO.get_download_folder(), localfilename)
        # download the file
        download_from_url(download_url, localpath, self.callback_progress)
        
        # inject the mod ID into the meta.xml file
        self.inject_wgmodid_to_meta(localpath)

        # install the mod
        self.modmanager.install_mod(localpath)
        # Clean up the download directory
        ConfigIO.clear_download_folder()

    def download_install_zip(self, download_url:str):
        # extract zip file to the download directory and try to install all mods in it
        localfilename = self.download_url.split("/")[-1]  # get the filename from the URL
        localpath = os.path.join(ConfigIO.get_download_folder(), localfilename)
        # download the file
        download_from_url(self.download_url, localpath, self.callback_progress)

        # extract the zip file
        with zipfile.ZipFile(localpath, 'r') as zip_ref:
            zip_ref.extractall(ConfigIO.get_download_folder())

        # inject the wgmods id into every wotmod's meta.xml in the archive
        self.inject_wgmodid_to_all_meta(ConfigIO.get_download_folder())

        # install all mods in the extracted directory
        for root, dirs, files in os.walk(ConfigIO.get_download_folder()):
            for file in files:
                if file.endswith(".wotmod"):
                    self.modmanager.install_mod(os.path.join(root, file))
        # Clean up the download directory
        ConfigIO.clear_download_folder()
