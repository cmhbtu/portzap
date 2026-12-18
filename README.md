# ⚡ portzap

A fast, cross-platform CLI tool to inspect what is running on your local ports and kill stuck processes with a single command.

No more memorizing `lsof -i :3000` or `netstat -ano | findstr :3000`.

## ✨ Features
- **Interactive Mode:** View all listening local ports, PIDs, process names, and RAM usage in a clean table.
- **One-Shot Kill:** Instantly free up a specific port (`portzap 3000 -k`).
- **Cross-Platform:** Works natively on macOS, Linux, and Windows.

## 📦 Installation

Install globally using [pipx](https://pypa.io) (recommended) or `pip`:

```bash
pipx install portzap
```

Or install from source:

```bash
git clone https://github.com
cd portzap
pip install -e .
```

## 🚀 Usage

### Interactive Mode
List all active listening ports and choose which one to stop:
```bash
portzap
```

### Inspect a Specific Port
Check what is currently occupying port `8000`:
```bash
portzap 8000
```

### Kill a Port Immediately
Terminate whatever is running on port `3000`:
```bash
portzap 3000 --kill
# or shorthand:
portzap 3000 -k
```

### Force Kill (`SIGKILL`)
```bash
portzap 3000 -k -f
```

## 🤝 Contributing
Contributions are welcome! Feel free to open an issue or submit a pull request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feat/filter-by-name`)
3. Install dev dependencies (`pip install -e ".[dev]"`)
4. Run linter (`ruff check src`)
5. Push and open a Pull Request

## 📄 License
MIT
