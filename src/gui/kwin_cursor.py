# src/gui/kwin_cursor.py
"""
Global cursor position on KDE Plasma (Wayland).

Under Wayland, X11 clients (pynput, Qt on xcb) only see the pointer while it is
over an XWayland window; over native Wayland windows the position goes stale.
KWin knows the real position, so we load a tiny KWin script that pushes every
cursor move to us over D-Bus.
"""
import atexit
import logging
import os
import tempfile
import threading
import uuid

from gi.repository import GLib, Gio

logger = logging.getLogger(__name__)

_OBJECT_PATH = '/org/meikipop/Cursor'
_INTERFACE = 'org.meikipop.Cursor'
_INTROSPECTION = f"""
<node>
  <interface name="{_INTERFACE}">
    <method name="Update">
      <arg type="s" name="pos" direction="in"/>
    </method>
  </interface>
</node>
"""

# workspace.cursorPos is in global logical coordinates, the same space XWayland/Qt use.
# The position is sent as "x,y" so the D-Bus signature doesn't depend on how KWin
# converts JS numbers.
_SCRIPT = """
function send() {
    var p = workspace.cursorPos;
    callDBus("%(bus)s", "%(path)s", "%(iface)s", "Update", Math.round(p.x) + "," + Math.round(p.y));
}
workspace.cursorPosChanged.connect(send);
send();
"""


class KWinCursorTracker:
    def __init__(self):
        self.position = None
        self._ready = threading.Event()
        self._plugin_name = f'meikipop_cursor_{uuid.uuid4().hex[:8]}'
        self._script_path = None
        self._bus = None
        self._error = None
        threading.Thread(target=self._run, daemon=True, name='KWinCursor').start()
        self._ready.wait(timeout=5)
        if self._error:
            raise self._error

    def _on_method_call(self, connection, sender, object_path, interface_name, method_name, parameters, invocation):
        try:
            x, y = parameters.unpack()[0].split(',')
            self.position = (int(x), int(y))
        except Exception:
            pass
        invocation.return_value(None)

    def _kwin_call(self, method, args, reply_type):
        return self._bus.call_sync(
            'org.kde.KWin', '/Scripting', 'org.kde.kwin.Scripting', method,
            args, GLib.VariantType.new(reply_type) if reply_type else None,
            Gio.DBusCallFlags.NONE, -1, None,
        )

    def _run(self):
        context = GLib.MainContext.new()
        context.push_thread_default()
        try:
            # A private connection, so incoming calls are dispatched on this thread's loop.
            address = Gio.dbus_address_get_for_bus_sync(Gio.BusType.SESSION, None)
            self._bus = Gio.DBusConnection.new_for_address_sync(
                address,
                Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
                None, None,
            )
            node = Gio.DBusNodeInfo.new_for_xml(_INTROSPECTION)
            self._bus.register_object(_OBJECT_PATH, node.interfaces[0], self._on_method_call, None, None)

            fd, self._script_path = tempfile.mkstemp(prefix='meikipop-kwin-', suffix='.js')
            with os.fdopen(fd, 'w') as f:
                f.write(_SCRIPT % {'bus': self._bus.get_unique_name(), 'path': _OBJECT_PATH, 'iface': _INTERFACE})

            self._kwin_call('loadScript', GLib.Variant('(ss)', (self._script_path, self._plugin_name)), '(i)')
            self._kwin_call('start', None, None)
            atexit.register(self.stop)
            logger.info("Tracking the cursor through KWin (Wayland).")
        except Exception as e:
            self._error = e
            self._ready.set()
            context.pop_thread_default()
            return
        self._ready.set()
        GLib.MainLoop.new(context).run()

    def stop(self):
        try:
            if self._bus and not self._bus.is_closed():
                self._kwin_call('unloadScript', GLib.Variant('(s)', (self._plugin_name,)), '(b)')
        except Exception:
            pass
        if self._script_path:
            try:
                os.remove(self._script_path)
            except OSError:
                pass
            self._script_path = None


def create_tracker():
    """Returns a running tracker, or None if KWin scripting is unavailable."""
    try:
        return KWinCursorTracker()
    except Exception as e:
        logger.warning("Could not track the cursor through KWin, falling back to XWayland (popups only work over "
                       "XWayland windows): %s", e)
        return None
