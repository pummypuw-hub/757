import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from src.ui.main_window import MainWindow
from src.utils.logger import setup_logger
import logging


def main():
    setup_logger()
    logger = logging.getLogger(__name__)
    logger.info("高中数学题库管理系统启动中...")

    app = QApplication(sys.argv)
    app.setApplicationName("高中数学题库管理系统")
    app.setApplicationVersion("1.0.0")
    app.setStyle('Fusion')

    try:
        window = MainWindow()
        window.show()
        logger.info("系统启动成功")
        sys.exit(app.exec())
    except Exception as e:
        logger.error(f"系统启动失败: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
