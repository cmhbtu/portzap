def get_listening_ports(port_filter: Optional[int] = None) -> list[dict]:
    """Return a deduplicated list of processes listening on TCP/UDP ports."""
    entries = {}
    for conn in psutil.net_connections(kind="inet"):
        if conn.status != psutil.CONN_LISTEN or not conn.laddr:
            continue
        port = conn.laddr.port
        if port_filter and port != port_filter:
            continue

        pid = conn.pid
        key = (port, pid)
        if key in entries:
            continue

        name = "System / Kernel"
        memory_mb = 0.0
        if pid:
            try:
                proc = psutil.Process(pid)
                cmdline = proc.cmdline()
                if cmdline:
                    # Show concise command (e.g., "python3 -m http.server")
                    short_cmd = " ".join(cmdline[:3])
                    name = short_cmd[:35] + ("…" if len(short_cmd) > 35 else "")
                else:
                    name = proc.name()
                memory_mb = proc.memory_info().rss / (1024 * 1024)
            except psutil.AccessDenied:
                name = "Root / Other User (use sudo)"
            except psutil.NoSuchProcess:
                name = "Exited"

        entries[key] = {
            "port": port,
            "pid": pid,
            "name": name,
            "memory_mb": round(memory_mb, 1),
        }

    return sorted(entries.values(), key=lambda x: x["port"])
