# src/gui/settings_dialog.py
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (QWidget, QDialog, QFormLayout, QComboBox,
                             QSpinBox, QCheckBox, QPushButton, QColorDialog, QVBoxLayout, QHBoxLayout,
                             QGroupBox, QDialogButtonBox, QLabel, QSlider, QLineEdit, QDoubleSpinBox)

from src.config.config import config, APP_NAME, IS_WINDOWS
from src.gui.input import InputLoop
from src.gui.popup import Popup
from src.ocr.ocr import OcrProcessor

THEMES = {
    "Nazeka": {
        "color_background": "#2E2E2E", "color_foreground": "#F0F0F0",
        "color_highlight_word": "#88D8FF", "color_highlight_reading": "#90EE90",
        "color_definitions": "#d4d4d4",
        "background_opacity": 245,
    },
    "Celestial Indigo": {
        "color_background": "#281E50", "color_foreground": "#EAEFF5",
        "color_highlight_word": "#D4C58A", "color_highlight_reading": "#c3afe5",
        "color_definitions": "#E0DDE8",
        "background_opacity": 245,
    },
    "Neutral Slate": {
        "color_background": "#5D5C5B", "color_foreground": "#EFEBE8",
        "color_highlight_word": "#b3d4b3", "color_highlight_reading": "#b3d4b3",
        "color_definitions": "#dedede",
        "background_opacity": 245,
    },
    "Academic": {
        "color_background": "#FDFBF7", "color_foreground": "#212121",
        "color_highlight_word": "#8C2121", "color_highlight_reading": "#005A9C",
        "color_definitions": "#585858",
        "background_opacity": 245,
    },
    "Custom": {}
}


class SettingsDialog(QDialog):
    def __init__(self, ocr_processor: OcrProcessor, popup_window: Popup, input_loop: InputLoop, tray_icon, parent=None):
        super().__init__(parent)
        self.ocr_processor = ocr_processor
        self.popup_window = popup_window
        self.input_loop = input_loop
        self.tray_icon = tray_icon

        self.setWindowTitle(f"{APP_NAME} Settings")
        self.setWindowIcon(QIcon("icon.ico"))
        layout = QVBoxLayout(self)
        general_group = QGroupBox("General")
        general_layout = QFormLayout()
        self.hotkey_combo = QComboBox()
        self.hotkey_combo.addItems(['shift', 'ctrl', 'alt'])
        self.hotkey_combo.setCurrentText(config.hotkey)
        general_layout.addRow("Hotkey:", self.hotkey_combo)
        self.ocr_provider_combo = QComboBox()
        self.ocr_provider_combo.addItems(self.ocr_processor.available_providers.keys())
        self.ocr_provider_combo.setCurrentText(config.ocr_provider)
        general_layout.addRow("OCR Provider:", self.ocr_provider_combo)
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(['fast', 'balanced', 'quality'])
        self.quality_combo.setCurrentText(config.quality_mode)
        general_layout.addRow("Quality Mode:", self.quality_combo)
        self.max_lookup_spin = QSpinBox()
        self.max_lookup_spin.setRange(5, 100)
        self.max_lookup_spin.setValue(config.max_lookup_length)
        general_layout.addRow("Max Lookup Length:", self.max_lookup_spin)
        self.auto_scan_check = QCheckBox()
        self.auto_scan_check.setChecked(config.auto_scan_mode)
        general_layout.addRow("Auto Scan Mode:", self.auto_scan_check)
        self.auto_scan_interval_spin = QDoubleSpinBox()
        self.auto_scan_interval_spin.setRange(0.0, 60.0)
        self.auto_scan_interval_spin.setDecimals(1)
        self.auto_scan_interval_spin.setSingleStep(0.1)
        self.auto_scan_interval_spin.setValue(config.auto_scan_interval_seconds)
        self.auto_scan_interval_spin.setSuffix(" s")
        general_layout.addRow("Auto Scan Interval:", self.auto_scan_interval_spin)
        self.auto_scan_no_hotkey_check = QCheckBox()
        self.auto_scan_no_hotkey_check.setChecked(config.auto_scan_mode_lookups_without_hotkey)
        general_layout.addRow("Lookups without Hotkey (in Auto Scan):", self.auto_scan_no_hotkey_check)
        if IS_WINDOWS:
            self.magpie_check = QCheckBox()
            self.magpie_check.setChecked(config.magpie_compatibility)
            self.magpie_check.setToolTip("Enable transformations for compatibility with Magpie game scaler.")
            general_layout.addRow("Magpie Compatibility:", self.magpie_check)
        general_group.setLayout(general_layout)
        layout.addWidget(general_group)
        theme_group = QGroupBox("Popup")
        theme_layout = QFormLayout()
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(THEMES.keys())
        self.theme_combo.setCurrentText(config.theme_name if config.theme_name in THEMES else "Custom")
        self.theme_combo.currentTextChanged.connect(self._apply_theme)
        theme_layout.addRow("Theme:", self.theme_combo)
        self.opacity_slider_container = QWidget()
        opacity_layout = QHBoxLayout(self.opacity_slider_container)
        opacity_layout.setContentsMargins(0, 0, 0, 0)
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(50, 255)
        self.opacity_slider.setValue(config.background_opacity)
        self.opacity_label = QLabel(f"{config.background_opacity}")
        self.opacity_label.setMinimumWidth(30)
        self.opacity_slider.valueChanged.connect(lambda val: self.opacity_label.setText(str(val)))
        self.opacity_slider.valueChanged.connect(self._mark_as_custom)
        opacity_layout.addWidget(self.opacity_slider)
        opacity_layout.addWidget(self.opacity_label)
        theme_layout.addRow("Background Opacity:", self.opacity_slider_container)
        theme_layout.addRow(QLabel("Customize Colors:"))
        self.color_widgets = {}
        color_settings_map = {"Background": "color_background", "Foreground": "color_foreground",
                              "Highlight Word": "color_highlight_word", "Highlight Reading": "color_highlight_reading",
                              "Definitions": "color_definitions"}
        for name, key in color_settings_map.items():
            btn = QPushButton(getattr(config, key))
            btn.clicked.connect(lambda _, k=key, b=btn: self.pick_color(k, b))
            self.color_widgets[key] = btn
            theme_layout.addRow(f"  {name}:", btn)
        theme_layout.addRow(QLabel("Customize Layout:"))
        self.popup_position_combo = QComboBox()
        self.popup_position_combo.addItems(["Flip Both", "Flip Vertically", "Flip Horizontally", "Visual Novel Mode"])
        self.popup_mode_map = {
            "Flip Both": "flip_both",
            "Flip Vertically": "flip_vertically",
            "Flip Horizontally": "flip_horizontally",
            "Visual Novel Mode": "visual_novel_mode"
        }
        # Find the friendly name for the current config value to set the combo box
        current_friendly_name = next(
            (k for k, v in self.popup_mode_map.items() if v == config.popup_position_mode), "Flip Vertically"
        )
        self.popup_position_combo.setCurrentText(current_friendly_name)
        theme_layout.addRow("  Popup Position Mode:", self.popup_position_combo)
        self.font_family_edit = QLineEdit(config.font_family)
        theme_layout.addRow("  Font Family:", self.font_family_edit)
        self.font_size_header_spin = QSpinBox();
        self.font_size_header_spin.setRange(8, 72)
        self.font_size_header_spin.setValue(config.font_size_header)
        theme_layout.addRow("  Font Size (Header):", self.font_size_header_spin)
        self.font_size_def_spin = QSpinBox()
        self.font_size_def_spin.setRange(8, 72)
        self.font_size_def_spin.setValue(config.font_size_definitions)
        theme_layout.addRow("  Font Size (Definitions):", self.font_size_def_spin)
        self.compact_check = QCheckBox()
        self.compact_check.setChecked(config.compact_mode)
        theme_layout.addRow("  Compact Mode:", self.compact_check)
        self.show_deconj_check = QCheckBox()
        self.show_deconj_check.setChecked(config.show_deconjugation)
        theme_layout.addRow("  Show Deconjugation:", self.show_deconj_check)
        self.show_pos_check = QCheckBox()
        self.show_pos_check.setChecked(config.show_pos)
        theme_layout.addRow("  Show Part of Speech:", self.show_pos_check)
        self.show_tags_check = QCheckBox()
        self.show_tags_check.setChecked(config.show_tags)
        theme_layout.addRow("  Show Tags:", self.show_tags_check)
        self.show_frequency_check = QCheckBox()
        self.show_frequency_check.setChecked(config.show_frequency)
        theme_layout.addRow("  Show Frequency:", self.show_frequency_check)
        self.show_pitch_accent_check = QCheckBox()
        self.show_pitch_accent_check.setChecked(config.show_pitch_accent)
        self.show_pitch_accent_check.setToolTip("Show pitch accent information in the popup header.")
        theme_layout.addRow("  Show Pitch Accent:", self.show_pitch_accent_check)
        self.anki_hover_status_check = QCheckBox()
        self.anki_hover_status_check.setChecked(config.anki_show_hover_status)
        self.anki_hover_status_check.setToolTip("Show a small indicator when hovering if the word is already in your Anki deck.")
        theme_layout.addRow("  Show Anki Hover Status:", self.anki_hover_status_check)
        self.show_keyboard_shortcuts_check = QCheckBox()
        self.show_keyboard_shortcuts_check.setChecked(config.show_keyboard_shortcuts)
        self.show_keyboard_shortcuts_check.setToolTip("Show keyboard shortcuts in the popup footer (Alt+A, Alt+C, etc.).")
        self.show_keyboard_shortcuts_check.setToolTip("Show keyboard shortcuts in the popup footer (Alt+A, Alt+C, etc.).")
        theme_layout.addRow("  Show Keyboard Shortcuts:", self.show_keyboard_shortcuts_check)
        self.prevent_bg_scroll_check = QCheckBox()
        self.prevent_bg_scroll_check.setChecked(config.prevent_background_scroll)
        self.prevent_bg_scroll_check.setToolTip("Prevent scrolling in the background window when the popup is open.")
        theme_layout.addRow("  Prevent Background Scroll:", self.prevent_bg_scroll_check)
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.save_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._update_color_buttons()

    def _mark_as_custom(self):
        if self.theme_combo.currentText() != "Custom":
            self.theme_combo.setCurrentText("Custom")

    def _apply_theme(self, theme_name):
        if theme_name in THEMES and theme_name != "Custom":
            # Block signals to prevent feedback loop from _mark_as_custom
            self.opacity_slider.blockSignals(True)
            self.theme_combo.blockSignals(True)
            try:
                theme_data = THEMES[theme_name]
                for key, value in theme_data.items():
                    setattr(config, key, value)
                self._update_color_buttons()
                self.opacity_slider.setValue(config.background_opacity)
                self.popup_window.reapply_settings()
            finally:
                self.opacity_slider.blockSignals(False)
                self.theme_combo.blockSignals(False)

    def _update_color_buttons(self):
        for key, btn in self.color_widgets.items():
            color_hex = getattr(config, key)
            btn.setText(color_hex)
            q_color = QColor(color_hex)
            text_color = "#000000" if q_color.lightness() > 127 else "#FFFFFF"
            btn.setStyleSheet(f"background-color: {color_hex}; color: {text_color};")

    def pick_color(self, key, btn):
        color = QColorDialog.getColor(QColor(getattr(config, key)), self)
        if color.isValid():
            setattr(config, key, color.name())
            self._update_color_buttons()
            self._mark_as_custom()
            self.popup_window.reapply_settings()

    def save_and_accept(self):
        # Update OCR Provider
        selected_provider = self.ocr_provider_combo.currentText()
        if selected_provider != config.ocr_provider:
            self.ocr_processor.switch_provider(selected_provider)
        config.ocr_provider = selected_provider

        # Update all other config values
        config.hotkey = self.hotkey_combo.currentText()
        config.quality_mode = self.quality_combo.currentText()
        config.max_lookup_length = self.max_lookup_spin.value()
        config.auto_scan_mode = self.auto_scan_check.isChecked()
        config.auto_scan_interval_seconds = self.auto_scan_interval_spin.value()
        config.auto_scan_mode_lookups_without_hotkey = self.auto_scan_no_hotkey_check.isChecked()
        if IS_WINDOWS:
            config.magpie_compatibility = self.magpie_check.isChecked()
        config.compact_mode = self.compact_check.isChecked()
        config.show_deconjugation = self.show_deconj_check.isChecked()
        config.show_pos = self.show_pos_check.isChecked()
        config.show_tags = self.show_tags_check.isChecked()
        config.show_frequency = self.show_frequency_check.isChecked()
        config.show_pitch_accent = self.show_pitch_accent_check.isChecked()
        config.anki_show_hover_status = self.anki_hover_status_check.isChecked()
        config.show_keyboard_shortcuts = self.show_keyboard_shortcuts_check.isChecked()
        config.prevent_background_scroll = self.prevent_bg_scroll_check.isChecked()
        selected_friendly_name = self.popup_position_combo.currentText()
        config.popup_position_mode = self.popup_mode_map.get(selected_friendly_name, "flip_vertically")
        config.theme_name = self.theme_combo.currentText()
        config.background_opacity = self.opacity_slider.value()
        config.font_family = self.font_family_edit.text()
        config.font_size_header = self.font_size_header_spin.value()
        config.font_size_definitions = self.font_size_def_spin.value()
        config.save()

        # Tell the live components to re-apply settings
        self.input_loop.reapply_settings()
        self.popup_window.reapply_settings()
        self.tray_icon.reapply_settings()
        self.ocr_processor.shared_state.screenshot_trigger_event.set()

        self.accept()