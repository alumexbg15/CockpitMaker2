"""Gestor de placas USB/Serie y sincronización de luces WS2812 (sin telemetría de juegos)."""

import copy
import json
import os
import threading
import time
import serial
import serial.tools.list_ports

from app.paths import get_data_dir

BAUDRATE = 115200

WS_LED_COLORS: dict[str, int] = {
    "Verde": 1,
    "Rojo": 2,
    "Azul": 3,
    "Amarillo": 4,
    "Cian": 5,
    "Blanco": 6,
    "Naranja": 7,
}
WS_LED_COLOR_ID_TO_LABEL: dict[int, str] = {v: k for k, v in WS_LED_COLORS.items()}
WS_LED_COLOR_HEX: dict[int, str] = {
    1: "#00DC00",
    2: "#FF2828",
    3: "#1E6EFF",
    4: "#FFC800",
    5: "#00DCFF",
    6: "#E6E6E6",
    7: "#FF5A00",
}

DEFAULT_CONFIG: dict = {
    "arduinos": [],
    "btn_led_map": {},
}


def normalize_btn_led_entry(key: str, raw: object) -> dict | None:
    """Normaliza una entrada de btn_led_map (clave 'btn' o 'COMx:btn')."""
    key_str = str(key or "").strip()
    key_port = ""
    btn_str = key_str
    if ":" in key_str:
        p_part, b_part = key_str.split(":", 1)
        key_port = p_part.strip().upper()
        btn_str = b_part.strip()

    btn_val = int(btn_str) if btn_str.isdigit() else 0
    if isinstance(raw, dict):
        if btn_val <= 0:
            try:
                btn_val = int(raw.get("btn", 0))
            except (TypeError, ValueError):
                btn_val = 0
        port_raw = str(raw.get("port", key_port) or "").strip().upper()
        port_val = "" if port_raw in ("", "*", "ALL", "TODAS") else port_raw
        try:
            led_val = int(raw.get("led", 0))
        except (TypeError, ValueError):
            return None
        try:
            col_val = int(raw.get("color", 2))
        except (TypeError, ValueError):
            col_val = 2
        invert_val = bool(raw.get("invert", False))
    else:
        port_val = "" if key_port in ("", "*", "ALL", "TODAS") else key_port
        try:
            led_val = int(raw)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None
        col_val = 2
        invert_val = False

    if not (1 <= btn_val <= 30) or not (1 <= led_val <= 30):
        return None
    if not (1 <= col_val <= 7):
        col_val = 2
    return {
        "btn": btn_val,
        "led": led_val,
        "color": col_val,
        "port": port_val,
        "invert": invert_val,
    }


def get_config_path() -> str:
    return os.path.join(get_data_dir(), "config.json")


def load_config() -> dict:
    cfg_path = get_config_path()
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                data.setdefault("arduinos", [])
                data.setdefault("btn_led_map", {})
                return data
        except Exception:
            pass
    return copy.deepcopy(DEFAULT_CONFIG)


def save_config(cfg: dict) -> None:
    cfg_path = get_config_path()
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def _is_esp32_native_usb(port: str) -> bool:
    port_u = (port or "").strip().upper()
    if not port_u:
        return False
    try:
        for p in serial.tools.list_ports.comports():
            if (p.device or "").strip().upper() == port_u and getattr(p, "vid", None) == 0x303A:
                return True
    except Exception:
        pass
    return False


def _is_esp32_port(port: str) -> bool:
    port_u = (port or "").strip().upper()
    if not port_u:
        return False
    try:
        for p in serial.tools.list_ports.comports():
            if (p.device or "").strip().upper() != port_u:
                continue
            vid = getattr(p, "vid", None)
            desc = (p.description or "").upper()
            if vid == 0x303A or "CP210" in desc or "CH9102" in desc:
                return True
    except Exception:
        pass
    return False


class BoardWorker:
    """Mantiene enlace serie con una placa configurada para detectar botones BTN: y sincronizar luces BLED:."""

    def __init__(self, board_cfg: dict, btn_led_map: dict, on_button_cb, owner_mgr=None):
        self.cfg = board_cfg
        self.btn_led_map = btn_led_map
        self.on_button_cb = on_button_cb
        self.owner_mgr = owner_mgr
        self.conn = None
        self.paused = False
        port_lbl = (board_cfg.get("port") or "").strip() or "sin COM"
        self.status = f"{port_lbl}: conectando…"
        self.color = "orange"
        self.last_retry = 0.0
        self.open_time = 0.0
        self.cfg_sent = False
        self.bled_sent = False
        self.stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self.lock = threading.Lock()

    @staticmethod
    def _build_bled_line(btn_led_map: dict, board_port: str = "") -> str:
        port_u = (board_port or "").strip().upper()
        resolved: dict[int, dict] = {}
        if isinstance(btn_led_map, dict):
            for k, raw in btn_led_map.items():
                entry = normalize_btn_led_entry(k, raw)
                if entry and entry["port"] == "":
                    resolved[entry["btn"]] = entry
            if port_u:
                for k, raw in btn_led_map.items():
                    entry = normalize_btn_led_entry(k, raw)
                    if entry and entry["port"] == port_u:
                        resolved[entry["btn"]] = entry
        pairs = [
            f"{bid}={e['led']},{e['color']},{1 if e['invert'] else 0}"
            for bid, e in sorted(resolved.items())
        ]
        return "BLED:" + ";".join(pairs) + ";\n"

    def start_thread(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return

        def _loop():
            while not self.stop_event.is_set():
                try:
                    self.step()
                except Exception:
                    pass
                time.sleep(0.03)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def set_paused(self, paused: bool) -> None:
        with self.lock:
            self.paused = paused
            if paused and self.conn:
                try:
                    self.conn.close()
                except Exception:
                    pass
                self.conn = None
                self.status = f"{self.cfg.get('port', '')}: pausado"
                self.color = "orange"
            elif not paused:
                self.last_retry = 0.0

    def reconnect(self) -> None:
        with self.lock:
            if self.conn:
                try:
                    self.conn.close()
                except Exception:
                    pass
                self.conn = None
            self.last_retry = 0.0

    def _try_open(self, port: str):
        port = (port or "").strip()
        if not port:
            with self.lock:
                self.status = "Sin COM asignado"
                self.color = "orange"
            return None
        try:
            c = serial.Serial()
            c.port = port
            c.baudrate = BAUDRATE
            c.timeout = 0.01
            c.write_timeout = 0.6
            if _is_esp32_native_usb(port):
                c.dtr = True
                c.rts = False
            elif _is_esp32_port(port):
                c.dtr = False
                c.rts = False
            c.open()
            with self.lock:
                self.status = f"{port}: conectado"
                self.color = "green"
            return c
        except serial.SerialException as e:
            msg = str(e)
            if "Acceso denegado" in msg or "PermissionError" in msg or "Access is denied" in msg:
                st, col = f"{port}: ocupado (cierra otro puerto)", "orange"
            else:
                st, col = f"{port}: no conectado", "gray"
            with self.lock:
                self.status = st
                self.color = col
            return None

    def _write_serial(self, conn, payload: bytes, port: str) -> bool:
        try:
            conn.write(payload)
            return True
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            with self.lock:
                if self.conn is conn:
                    self.conn = None
                self.status = f"{port}: desconectado, reintentando…"
                self.color = "red"
            return False

    def step(self) -> None:
        with self.lock:
            if self.paused:
                return
            cfg = self.cfg
            bled_map = self.btn_led_map
        port = (cfg.get("port") or "").strip()

        now = time.time()
        if self.conn is None and (now - self.last_retry) >= 3.0:
            self.last_retry = now
            self.conn = self._try_open(port)
            if self.conn:
                self.open_time = now
                self.cfg_sent = False
                self.bled_sent = False

        conn = self.conn
        if conn and not self.cfg_sent and (now - self.open_time) >= 2.2:
            self._write_serial(conn, b"QBTN\n", port)
            self.cfg_sent = True
            self.bled_sent = False

        conn = self.conn
        if conn and self.cfg_sent and not self.bled_sent:
            self._write_serial(conn, self._build_bled_line(bled_map, port).encode(), port)
            self.bled_sent = True

        conn = self.conn
        if conn:
            try:
                reads = 0
                while conn.in_waiting > 0 and reads < 16:
                    reads += 1
                    line = conn.readline().decode(errors="ignore").strip()
                    if line.startswith("BTN:"):
                        payload = line[4:].strip()
                        if ":" in payload:
                            btn_id, st_str = payload.split(":", 1)
                            btn_id = btn_id.strip()
                            state = 1 if st_str.strip() == "1" else 0
                            self.on_button_cb(cfg.get("name", port), btn_id, state)
                        elif payload:
                            self.on_button_cb(cfg.get("name", port), payload, 1)
            except Exception:
                self._write_serial(conn, b"", port)

    def close(self) -> None:
        self.stop_event.set()
        with self.lock:
            if self.conn:
                try:
                    self.conn.close()
                except Exception:
                    pass
                self.conn = None


class DeviceManager:
    """Gestiona las placas conectadas y la sincronización Botón → LED de Panel de Luces."""

    def __init__(self, cli_port: str | None = None):
        self.config = load_config()
        if cli_port:
            ports_u = {(b.get("port") or "").strip().upper() for b in self.config.get("arduinos", [])}
            if cli_port.strip().upper() not in ports_u:
                self.config.setdefault("arduinos", []).append({"name": f"Placa {cli_port}", "port": cli_port.strip().upper()})
                save_config(self.config)

        self.lock = threading.Lock()
        self.workers_lock = threading.Lock()
        self.last_btn_msg = "Ningún botón pulsado aún"
        self.last_btn_id = ""
        self.last_btn_board = ""
        self.workers: list[BoardWorker] = []
        self.sync_workers()

    def _on_button_event(self, board_name: str, btn_id: str, state: int) -> None:
        with self.lock:
            self.last_btn_id = str(btn_id)
            self.last_btn_board = str(board_name)
            st_txt = "PULSADO" if state else "SOLTADO"
            self.last_btn_msg = f"[{board_name}] Botón {btn_id} ({st_txt})"

    def sync_workers(self) -> None:
        bled_map = self.config.get("btn_led_map", {})
        arduinos = self.config.get("arduinos", [])
        with self.workers_lock:
            remaining = list(self.workers)
            assigned: list[BoardWorker | None] = [None] * len(arduinos)

            for idx, b in enumerate(arduinos):
                b_port = (b.get("port") or "").strip().upper()
                for w in remaining:
                    if (w.cfg.get("port") or "").strip().upper() == b_port:
                        with w.lock:
                            w.cfg = b
                            w.btn_led_map = bled_map
                            w.bled_sent = False
                        assigned[idx] = w
                        remaining.remove(w)
                        break

            for idx, b in enumerate(arduinos):
                if assigned[idx] is None:
                    w = BoardWorker(b, bled_map, self._on_button_event, owner_mgr=self)
                    w.start_thread()
                    assigned[idx] = w

            for old_w in remaining:
                old_w.close()

            self.workers = [w for w in assigned if w is not None]

    def add_board(self, name: str, port: str) -> None:
        port_u = (port or "").strip().upper()
        if not port_u:
            return
        arduinos = self.config.setdefault("arduinos", [])
        for b in arduinos:
            if (b.get("port") or "").strip().upper() == port_u:
                b["name"] = name.strip() or b.get("name") or f"Placa {port_u}"
                save_config(self.config)
                self.sync_workers()
                return
        arduinos.append({"name": name.strip() or f"Placa {port_u}", "port": port_u})
        save_config(self.config)
        self.sync_workers()

    def remove_board(self, port: str) -> None:
        port_u = (port or "").strip().upper()
        self.config["arduinos"] = [
            b for b in self.config.get("arduinos", [])
            if (b.get("port") or "").strip().upper() != port_u
        ]
        save_config(self.config)
        self.sync_workers()

    def update_btn_led_map(self, new_map: dict) -> None:
        self.config["btn_led_map"] = new_map
        for w in self.workers:
            with w.lock:
                w.btn_led_map = new_map
                w.bled_sent = False
        save_config(self.config)

    def resend_btn_led_map(self) -> None:
        for w in self.workers:
            with w.lock:
                w.bled_sent = False

    def pause_port(self, port: str, paused: bool) -> None:
        port_u = (port or "").strip().upper()
        for w in self.workers:
            if (w.cfg.get("port") or "").strip().upper() == port_u:
                w.set_paused(paused)

    def stop(self) -> None:
        for w in list(self.workers):
            w.close()
