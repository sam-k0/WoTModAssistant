#type: ignore
import sys

from PySide6 import QtWidgets

from stylesheets import MATERIAL_LIGHT
from views import MainWindow


def main():
    argadd = []
    if sys.platform == "win32":
        argadd = ['-platform', 'windows:darkmode=2']
    elif sys.platform == "darwin":
        # show error if running on macOS
        print("This application is not supported on macOS. Please use a Linux or Windows system.")
        sys.exit(1)

    app = QtWidgets.QApplication(sys.argv + argadd)
    app.setStyleSheet(MATERIAL_LIGHT)

    window = MainWindow()
    window.resize(400, 500)
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
