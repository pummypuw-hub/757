class Styles:
    PRIMARY_COLOR = "#1976D2"
    PRIMARY_LIGHT = "#BBDEFB"
    PRIMARY_DARK = "#1565C0"
    ACCENT_COLOR = "#FF4081"
    
    SUCCESS_COLOR = "#388E3C"
    WARNING_COLOR = "#FF9800"
    DANGER_COLOR = "#D32F2F"
    
    BACKGROUND_COLOR = "#FAFAFA"
    SURFACE_COLOR = "#FFFFFF"
    DIVIDER_COLOR = "#E0E0E0"
    
    TEXT_PRIMARY = "#212121"
    TEXT_SECONDARY = "#757575"
    TEXT_HINT = "#BDBDBD"
    
    FONT_FAMILY = "Microsoft YaHei"
    
    @staticmethod
    def get_button_style(btn_type: str = "primary") -> dict:
        if btn_type == "primary":
            return {
                "bg": Styles.PRIMARY_COLOR,
                "fg": "white",
                "font": (Styles.FONT_FAMILY, 10, "bold"),
                "padx": 20,
                "pady": 8,
                "relief": "flat",
                "cursor": "hand2"
            }
        elif btn_type == "secondary":
            return {
                "bg": Styles.SURFACE_COLOR,
                "fg": Styles.PRIMARY_COLOR,
                "font": (Styles.FONT_FAMILY, 10, "bold"),
                "padx": 20,
                "pady": 8,
                "relief": "solid",
                "bd": 1,
                "cursor": "hand2"
            }
        elif btn_type == "danger":
            return {
                "bg": Styles.DANGER_COLOR,
                "fg": "white",
                "font": (Styles.FONT_FAMILY, 10, "bold"),
                "padx": 20,
                "pady": 8,
                "relief": "flat",
                "cursor": "hand2"
            }
        elif btn_type == "success":
            return {
                "bg": Styles.SUCCESS_COLOR,
                "fg": "white",
                "font": (Styles.FONT_FAMILY, 10, "bold"),
                "padx": 20,
                "pady": 8,
                "relief": "flat",
                "cursor": "hand2"
            }
        return {}
    
    @staticmethod
    def get_label_style(label_type: str = "normal") -> dict:
        if label_type == "title":
            return {
                "font": (Styles.FONT_FAMILY, 18, "bold"),
                "fg": Styles.TEXT_PRIMARY,
                "bg": Styles.BACKGROUND_COLOR
            }
        elif label_type == "subtitle":
            return {
                "font": (Styles.FONT_FAMILY, 14),
                "fg": Styles.TEXT_SECONDARY,
                "bg": Styles.BACKGROUND_COLOR
            }
        elif label_type == "stat_value":
            return {
                "font": (Styles.FONT_FAMILY, 28, "bold"),
                "fg": Styles.PRIMARY_COLOR,
                "bg": Styles.SURFACE_COLOR
            }
        elif label_type == "stat_label":
            return {
                "font": (Styles.FONT_FAMILY, 12),
                "fg": Styles.TEXT_SECONDARY,
                "bg": Styles.SURFACE_COLOR
            }
        return {
            "font": (Styles.FONT_FAMILY, 10),
            "fg": Styles.TEXT_PRIMARY
        }
    
    @staticmethod
    def get_entry_style() -> dict:
        return {
            "font": (Styles.FONT_FAMILY, 10),
            "relief": "solid",
            "bd": 1,
            "highlightthickness": 1,
            "highlightcolor": Styles.PRIMARY_COLOR,
            "highlightbackground": Styles.DIVIDER_COLOR
        }
    
    @staticmethod
    def get_frame_style(frame_type: str = "card") -> dict:
        if frame_type == "card":
            return {
                "bg": Styles.SURFACE_COLOR,
                "relief": "solid",
                "bd": 1,
                "highlightbackground": Styles.DIVIDER_COLOR
            }
        elif frame_type == "sidebar":
            return {
                "bg": Styles.SURFACE_COLOR,
                "relief": "flat"
            }
        elif frame_type == "content":
            return {
                "bg": Styles.BACKGROUND_COLOR
            }
        return {}
    
    @staticmethod
    def get_nav_button_style(is_active: bool = False) -> dict:
        if is_active:
            return {
                "bg": Styles.PRIMARY_LIGHT,
                "fg": Styles.PRIMARY_COLOR,
                "font": (Styles.FONT_FAMILY, 11, "bold"),
                "anchor": "w",
                "padx": 20,
                "pady": 12,
                "relief": "flat",
                "cursor": "hand2"
            }
        return {
            "bg": Styles.SURFACE_COLOR,
            "fg": Styles.TEXT_PRIMARY,
            "font": (Styles.FONT_FAMILY, 11),
            "anchor": "w",
            "padx": 20,
            "pady": 12,
            "relief": "flat",
            "cursor": "hand2"
        }
