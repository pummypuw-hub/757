MATERIAL_STYLE = """
/* Material Design 风格样式表 */

QMainWindow {
    background-color: #FAFAFA;
}

/* 侧边栏样式 */
QWidget#sidebarWidget {
    background-color: #FFFFFF;
    border-right: 1px solid #E0E0E0;
}

/* 导航按钮样式 */
QPushButton#navButton {
    background-color: transparent;
    border: none;
    border-radius: 4px;
    padding: 12px 20px;
    text-align: left;
    font-size: 14px;
    font-weight: 500;
    color: #424242;
}

QPushButton#navButton:hover {
    background-color: #F5F5F5;
}

QPushButton#navButton:pressed {
    background-color: #EEEEEE;
}

QPushButton#navButton:checked {
    background-color: #E3F2FD;
    color: #1976D2;
    border-left: 3px solid #1976D2;
}

/* 内容区域样式 */
QWidget#contentWidget {
    background-color: #FAFAFA;
}

/* 标题栏样式 */
QLabel#pageTitle {
    font-size: 20px;
    font-weight: 600;
    color: #212121;
    padding: 10px;
}

/* 卡片样式 */
QWidget#cardWidget {
    background-color: #FFFFFF;
    border-radius: 8px;
    border: 1px solid #E0E0E0;
}

/* 主要按钮样式 */
QPushButton#primaryButton {
    background-color: #1976D2;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#primaryButton:hover {
    background-color: #1565C0;
}

QPushButton#primaryButton:pressed {
    background-color: #0D47A1;
}

/* 次要按钮样式 */
QPushButton#secondaryButton {
    background-color: #FFFFFF;
    color: #1976D2;
    border: 1px solid #1976D2;
    border-radius: 4px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#secondaryButton:hover {
    background-color: #E3F2FD;
}

/* 危险按钮样式 */
QPushButton#dangerButton {
    background-color: #D32F2F;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#dangerButton:hover {
    background-color: #C62828;
}

/* 成功按钮样式 */
QPushButton#successButton {
    background-color: #388E3C;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#successButton:hover {
    background-color: #2E7D32;
}

/* 表格样式 */
QTableWidget {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    gridline-color: #EEEEEE;
    selection-background-color: #BBDEFB;
    selection-color: #212121;
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #EEEEEE;
}

QTableWidget::item:selected {
    background-color: #BBDEFB;
}

QHeaderView::section {
    background-color: #F5F5F5;
    color: #424242;
    padding: 10px;
    border: none;
    border-bottom: 2px solid #E0E0E0;
    font-weight: 600;
}

/* 输入框样式 */
QLineEdit {
    padding: 10px;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    background-color: white;
    font-size: 14px;
}

QLineEdit:focus {
    border: 2px solid #1976D2;
}

/* 文本编辑框样式 */
QTextEdit {
    padding: 10px;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    background-color: white;
    font-size: 14px;
}

QTextEdit:focus {
    border: 2px solid #1976D2;
}

/* 下拉框样式 */
QComboBox {
    padding: 10px;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    background-color: white;
    font-size: 14px;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #757575;
    margin-right: 10px;
}

/* 复选框样式 */
QCheckBox {
    spacing: 10px;
    font-size: 14px;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #E0E0E0;
    border-radius: 4px;
}

QCheckBox::indicator:checked {
    background-color: #1976D2;
    border-color: #1976D2;
}

/* 单选框样式 */
QRadioButton {
    spacing: 10px;
    font-size: 14px;
}

QRadioButton::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #E0E0E0;
    border-radius: 10px;
}

QRadioButton::indicator:checked {
    background-color: #1976D2;
    border-color: #1976D2;
}

/* 标签样式 */
QLabel {
    font-size: 14px;
    color: #424242;
}

/* 分组框样式 */
QGroupBox {
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    margin-top: 16px;
    padding: 16px;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: #212121;
}

/* 滚动条样式 */
QScrollBar:vertical {
    background-color: #F5F5F5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9E9E9E;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #F5F5F5;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #9E9E9E;
}

/* 消息框样式 */
QMessageBox {
    background-color: white;
}

/* 状态标签 */
QLabel#statusLabel {
    font-size: 12px;
    color: #757575;
}

/* 统计卡片 */
QWidget#statCard {
    background-color: #FFFFFF;
    border-radius: 8px;
    border: 1px solid #E0E0E0;
}

QLabel#statValue {
    font-size: 28px;
    font-weight: 600;
    color: #1976D2;
}

QLabel#statLabel {
    font-size: 14px;
    color: #757575;
}

/* 搜索框样式 */
QLineEdit#searchEdit {
    padding-left: 35px;
    background-image: none;
}

/* 进度条样式 */
QProgressBar {
    border: none;
    border-radius: 4px;
    background-color: #E0E0E0;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #1976D2;
    border-radius: 4px;
}

/* 滑块样式 */
QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background-color: #E0E0E0;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background-color: #1976D2;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::sub-page:horizontal {
    background-color: #1976D2;
    border-radius: 3px;
}
"""
