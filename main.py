import sys
import logging
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from src.utils.logger import setup_logger
from src.ui.main_window import MainWindow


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
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
