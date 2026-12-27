import re

PROCESS = "denied for safety: starts processes or changes the machine outside Godot"
FILES = "denied for safety: writes files"
NETWORK = "denied for safety: uses the network"
DEVICE = "denied for safety: uses a device, the clipboard, speech or the screen"
NATIVE = "denied for safety: loads native code or drives native system parts"
EDITOR = "denied for safety: editor class, can change projects and settings on disk"
STOPS = "denied for safety: quits, swaps the scene, blocks or replaces parts the oracle runs on"

CLASSES = [
    (FILES, r"DirAccess|FileAccess|ResourceSaver|ResourceFormatSaver|ZIPPacker|PCKPacker|MovieWriter|EditorSettings"),
    (NETWORK, r"HTTP.*|IP|TCPServer|UDPServer|UDSServer|SocketServer|DTLSServer|TLSOptions|StreamPeer(TCP|TLS|UDS|Socket)|PacketPeer.*"),
    (NETWORK, r"WebSocket.*|WebRTC.*|ENet.*|.*Multiplayer.*|UPNP.*|JavaScript.*|GDScriptLanguageProtocol|GDScriptWorkspace|GDScriptTextDocument"),
    (DEVICE, r"DisplayServer|AccessibilityServer|CameraServer|CameraFeed.*|CameraTexture|AudioStreamMicrophone"),
    (DEVICE, r"XRInterface.*|OpenXRInterface|OpenXRAPIExtension|OpenXR.*Extension.*|WebXR.*|MobileVRInterface"),
    (NATIVE, r"GDExtension.*|NativeMenu|JavaClass.*|JavaObject|JNISingleton|GodotInstance"),
]

OS_ALLOWED = {
    "find_keycode_from_string", "get_keycode_string", "is_keycode_unicode", "has_feature",
    "set_low_processor_usage_mode", "set_low_processor_usage_mode_sleep_usec", "set_delta_smoothing",
}

METHODS = [
    (FILES, r".*\.save(_.*)?(?<!_to_buffer)(?<!_to_string)"),
    (FILES, r".*\.(write_to_filesystem|set_use_file_access_save_and_swap)"),
    (NATIVE, r"ProjectSettings\.load_resource_pack"),
    (NETWORK, r"Node\.rpc.*|SceneTree\.set_multiplayer.*"),
    (DEVICE, r"Input\.(warp_mouse|vibrate.*|set_mouse_mode|set_custom_mouse_cursor|set_default_cursor_shape|set_joy_light|.*joy_vibration|.*calibration|set_joy_motion.*)"),
    (DEVICE, r"AudioServer\.(set_input_device.*|set_output_device)"),
    (STOPS, r"(SceneTree|MainLoop)\.(quit|set_quit.*|set_auto_accept_quit|change_scene.*|reload_current_scene|unload_current_scene)"),
    (STOPS, r"EngineDebugger\.(debug|script_debug|line_poll|send_message|set_lines_left|set_depth)"),
    (STOPS, r"Engine\.(un)?register_.*|Engine\.set_print_.*"),
    (STOPS, r"(TextServerManager|XRServer)\.(add|remove)_interface|(TextServerManager|XRServer)\.set_primary_interface"),
    (STOPS, r"(Physics|Navigation)Server[23]DManager\.(register_server|set_default_server)|(Physics|Navigation|Rendering)Server(2D|3D)?\.(finish|init)"),
    (STOPS, r"Semaphore\.wait|Mutex\.(try_)?lock|AudioServer\.(un)?lock|Thread\.start|OS\.(add|remove)_logger"),
]


def class_reason(name):
    return next((reason for reason, pattern in CLASSES if re.fullmatch(pattern, name)), None)


def reason(api_class, method, target=""):
    if method.is_const and not method.arguments and method.return_type:
        return None
    if api_class.name == "OS" and method.name not in OS_ALLOWED:
        return PROCESS
    if api_class.api_type != "core":
        return EDITOR
    full = f"{api_class.name}.{method.name}"
    named = next((reason for reason, pattern in METHODS if re.fullmatch(pattern, full)), None)
    return class_reason(api_class.name) or named or class_reason(target)
