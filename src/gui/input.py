# src/gui/input.py
import logging
import os
import sys
import threading
import time

from pynput import mouse

from src.config.config import config, IS_LINUX, IS_MACOS, IS_WAYLAND

if IS_LINUX:
    from Xlib import display as xlib_display
    from Xlib.error import XError
    from Xlib import XK
elif IS_MACOS:
    import Quartz
    from AppKit import NSEvent
else:
    import keyboard


logger = logging.getLogger(__name__)

class LinuxX11KeyboardController:
    def __init__(self, hotkey_str):
        self.hotkey_str = hotkey_str.lower()
        try:
            self.display = xlib_display.Display()
            self._setup_keycodes()
        except (XError, Exception) as e:
            logger.critical("Could not connect to X server. Is DISPLAY environment variable set? Error: %s", e)
            logger.critical("Meikipop cannot run without a graphical session.")
            sys.exit(1)

    def _setup_keycodes(self):
        self.keycodes_to_check = set()
        modifier_map = {
            'shift': ['Shift_L', 'Shift_R'],
            'ctrl': ['Control_L', 'Control_R'],
            'alt': ['Alt_L', 'Alt_R']
        }
        target_keysyms = modifier_map.get(self.hotkey_str)
        if not target_keysyms:
            logger.critical(f"Unsupported hotkey '{self.hotkey_str}' for Linux/X11. Use 'shift', 'ctrl', or 'alt'.")
            sys.exit(1)
        for keysym_str in target_keysyms:
            keysym = XK.string_to_keysym(keysym_str)
            if keysym:
                keycode = self.display.keysym_to_keycode(keysym)
                if keycode:
                    self.keycodes_to_check.add(keycode)
        if not self.keycodes_to_check:
            logger.critical(f"Could not find keycodes for hotkey '{self.hotkey_str}'.")
            sys.exit(1)
    def is_hotkey_pressed(self) -> bool:
        try:
            key_map = self.display.query_keymap()
            for keycode in self.keycodes_to_check:
                if (key_map[keycode // 8] >> (keycode % 8)) & 1:
                    return True
            return False
        except XError:
            return False

    def is_key_pressed(self, key_str: str) -> bool:
        # Basic implementation for Linux - might need expansion for combos
        # For now, just return False to avoid crashes if called
        return False

class WindowsKeyboardController:
    def __init__(self, hotkey_str):
        self.hotkey_str = hotkey_str.lower()

    def is_hotkey_pressed(self) -> bool:
        try:
            return keyboard.is_pressed(self.hotkey_str)
        except ImportError:
            logger.critical("FATAL: The 'keyboard' library failed to import a backend. This often means it needs to be run with administrator/sudo privileges.")
            sys.exit(1)
        except Exception:
            return False

    def is_key_pressed(self, key_str: str) -> bool:
        try:
            return keyboard.is_pressed(key_str)
        except:
            return False

class MacOSKeyboardController:
    def __init__(self, hotkey_str):
        self.hotkey_str = hotkey_str.lower()
        self._setup_keycodes()

    def _setup_keycodes(self):
        # Map common hotkey strings to macOS key codes
        key_mapping = {
            'shift': [56, 60],  # Left and Right Shift
            'ctrl': [59, 62],   # Left and Right Control
            'alt': [58, 61],    # Left and Right Option/Alt
            'cmd': [55, 54],    # Left and Right Command
        }
        self.keycodes_to_check = key_mapping.get(self.hotkey_str, [])
        if not self.keycodes_to_check:
            logger.critical(f"Unsupported hotkey '{self.hotkey_str}' for macOS. Use 'shift', 'ctrl', 'alt', or 'cmd'.")
            sys.exit(1)

    def is_hotkey_pressed(self) -> bool:
        try:
            # Get current modifier flags
            flags = NSEvent.modifierFlags()

            # Check if any of our target keys are pressed
            if self.hotkey_str == 'shift':
                return bool(flags & (1 << 17) or flags & (1 << 18))  # NSShiftKeyMask
            elif self.hotkey_str == 'ctrl':
                return bool(flags & (1 << 12))  # NSControlKeyMask
            elif self.hotkey_str == 'alt':
                return bool(flags & (1 << 19))  # NSAlternateKeyMask
            elif self.hotkey_str == 'cmd':
                return bool(flags & (1 << 20))  # NSCommandKeyMask
            return False
        except Exception as e:
            logger.warning(f"Error checking hotkey state: {e}")
            return False

    def is_key_pressed(self, key_str: str) -> bool:
        # Basic implementation for macOS
        return False

_kwin_tracker = None
if IS_WAYLAND and 'KDE' in os.environ.get('XDG_CURRENT_DESKTOP', '').upper():
    # pynput only sees the pointer over XWayland windows; ask KWin for the real position
    from src.gui.kwin_cursor import create_tracker
    _kwin_tracker = create_tracker()


class InputLoop(threading.Thread):
    _mouse_controller = None

    def __init__(self, shared_state):
        super().__init__(daemon=True, name="InputLoop")
        self.shared_state = shared_state

        self.hotkey_str = config.hotkey.lower()
        if IS_LINUX:
            self.keyboard_controller = LinuxX11KeyboardController(self.hotkey_str)
        elif IS_MACOS:
            self.keyboard_controller = MacOSKeyboardController(self.hotkey_str)
        else: # IS_WINDOWS
            self.keyboard_controller = WindowsKeyboardController(self.hotkey_str)

        self.started_auto_mode = False

        self.scroll_dy = 0
        self.scroll_lock = threading.Lock()
        
        # Track mouse button states
        self.mouse_buttons_pressed = set()
        self.mouse_button_lock = threading.Lock()
        
        # Start mouse listener for scroll and click events
        self.mouse_listener = mouse.Listener(
            on_scroll=self.on_scroll,
            on_click=self.on_click
        )
        self.mouse_listener.start()

    def on_click(self, x, y, button, pressed):
        with self.mouse_button_lock:
            if pressed:
                self.mouse_buttons_pressed.add(button)
            else:
                self.mouse_buttons_pressed.discard(button)

    def on_scroll(self, x, y, dx, dy):
        with self.scroll_lock:
            self.scroll_dy += dy

    def get_and_reset_scroll_delta(self):
        with self.scroll_lock:
            delta = self.scroll_dy
            self.scroll_dy = 0
        return delta


    def run(self):
        logger.debug("Input thread started.")
        last_mouse_pos = (0, 0)
        hotkey_was_pressed = False

        while self.shared_state.running:
            if not config.is_enabled:
                time.sleep(0.1)
                continue
            try:
                current_mouse_pos = self.get_mouse_pos()
                try:
                    hotkey_is_pressed = self.keyboard_controller.is_hotkey_pressed()
                except Exception:
                    hotkey_is_pressed = False

                # trigger screenshots + ocr in manual mode
                if hotkey_is_pressed and not hotkey_was_pressed and not config.auto_scan_mode:
                    logger.info(f"Input: Hotkey '{config.hotkey}' pressed. Triggering screenshot.")
                    self.shared_state.screenshot_trigger_event.set()

                # trigger initial screenshots + ocr in auto mode
                if not self.started_auto_mode and config.auto_scan_mode:
                    self.shared_state.screenshot_trigger_event.set()
                self.started_auto_mode = config.auto_scan_mode

                # trigger hit_scans + lookups
                if current_mouse_pos != last_mouse_pos:
                    self.shared_state.hit_scan_queue.put((False, None))

                if hotkey_was_pressed and not hotkey_is_pressed:
                    logger.info(f"Input: Hotkey '{config.hotkey}' released.")

                last_mouse_pos = current_mouse_pos
                hotkey_was_pressed = hotkey_is_pressed
                self.hotkey_is_pressed = hotkey_is_pressed
            except:
                logger.exception("An unexpected error occurred in the input loop. Continuing...")
            finally:
                time.sleep(0.01)
        logger.debug("Input thread stopped.")

    def is_virtual_hotkey_down(self):
        return self.keyboard_controller.is_hotkey_pressed() or (
                config.auto_scan_mode and config.auto_scan_mode_lookups_without_hotkey)

    def is_key_pressed(self, key_str: str) -> bool:
        key_lower = key_str.lower()
        
        # Check for mouse button shortcuts (e.g., "mouse4", "mouse5", "xbutton1", "xbutton2")
        # pynput names the side buttons x1/x2 on Windows and button8/button9 on Linux (X11)
        back_button = getattr(mouse.Button, 'x1', None) or getattr(mouse.Button, 'button8', None)
        forward_button = getattr(mouse.Button, 'x2', None) or getattr(mouse.Button, 'button9', None)
        mouse_button_map = {
            'mouse4': back_button,
            'mouse5': forward_button,
            'xbutton1': back_button,
            'xbutton2': forward_button,
            'middlemouse': mouse.Button.middle,
            'mouse3': mouse.Button.middle,
        }
        
        if key_lower in mouse_button_map:
            with self.mouse_button_lock:
                return mouse_button_map[key_lower] in self.mouse_buttons_pressed
        
        # Otherwise, fall back to keyboard check
        return self.keyboard_controller.is_key_pressed(key_str)

    def reapply_settings(self):
        logger.debug(f"InputLoop: Re-applying settings. New hotkey: '{config.hotkey}'.")
        self.hotkey_str = config.hotkey.lower()
        if IS_LINUX:
            self.keyboard_controller = LinuxX11KeyboardController(self.hotkey_str)
        elif IS_MACOS:
            self.keyboard_controller = MacOSKeyboardController(self.hotkey_str)
        else: # IS_WINDOWS
            self.keyboard_controller = WindowsKeyboardController(self.hotkey_str)

    @staticmethod
    def get_mouse_pos():
        if _kwin_tracker and _kwin_tracker.position:
            return _kwin_tracker.position
        try:
            pos = InputLoop._mouse_controller.position
        except Exception:
            InputLoop._mouse_controller = mouse.Controller()
            pos = InputLoop._mouse_controller.position
        # Convert floats to integers for QPoint compatibility
        return int(pos[0]), int(pos[1])
