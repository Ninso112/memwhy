# memwhy

memwhy is a small Linux command-line tool that explains why your memory is full. It breaks down RAM and swap usage by process and cache, highlights top consumers, and clarifies how much memory is really available versus used for page cache and buffers.

## Description

When your Linux system is running low on memory, it's not always obvious what's consuming it. Is it application processes? The page cache? Swap? memwhy answers these questions by:

- Displaying RAM usage per process (RSS - Resident Set Size)
- Showing swap usage per process (if available)
- Explaining page cache, buffers, and truly free memory
- Highlighting the top N memory consumers
- Providing human-readable summaries that explain the memory state

memwhy reads directly from the Linux `/proc` filesystem (`/proc/meminfo` and `/proc/[pid]/status`), requiring no special permissions for basic information and gracefully handling cases where detailed process information isn't accessible.

## Installation

Install memwhy locally from the project directory:

```bash
pip install .
```

After installation, the `memwhy` command will be available in your PATH.

Alternatively, you can run memwhy as a Python module without installation:

```bash
python -m memwhy
```

(Note: You may need to set `PYTHONPATH` or run from the project root for this to work.)

## Usage

### Basic Usage

Run memwhy without arguments to see a summary with the top 5 processes:

```bash
memwhy
```

Output includes:
- Memory summary (total, used, free, available, cached, buffers)
- Swap information (if available)
- Top processes by RSS
- Human-readable summary explaining the memory state

### Show More Processes

Display the top 10 processes instead of the default 5:

```bash
memwhy --top 10
```

### Include Swap Information

Highlight swap usage in the process list:

```bash
memwhy --include-swap
```

### JSON Output

Get output in JSON format (useful for scripting):

```bash
memwhy --json
```

Combine with other options:

```bash
memwhy --json --top 10 --include-swap
```

### Disable Colors

Disable colored output (useful for logging or when colors aren't supported):

```bash
memwhy --no-color
```

### Help

View all available options:

```bash
memwhy --help
```

## Field Explanations

### Memory Fields

- **Total**: Total physical RAM installed in the system
- **Used**: Memory currently in use by applications and the kernel
- **Free**: Memory that is completely unused
- **Available**: Memory available for new applications (includes cache that can be freed)
- **Cached**: Memory used for page cache (file system cache)
- **Buffers**: Memory used for block device buffers

### Process Fields

- **RSS (Resident Set Size)**: Physical RAM currently used by the process
- **Swap**: Virtual memory swapped out to disk (only shown with `--include-swap`)

### Understanding Memory Usage

Linux uses available RAM for caching file system data. This is a good thing - it speeds up access to frequently used files. When applications need memory, the kernel can quickly free cached memory, so "cached" memory is effectively available.

- **"Available"** is the best indicator of how much memory is truly free for new applications
- High cache usage is normal and beneficial - it doesn't indicate a problem
- Swap usage becomes relevant when physical RAM is exhausted
- RSS (Resident Set Size) shows how much physical RAM a process is actually using

## Limitations

- **Linux-specific**: memwhy only works on Linux systems with the `/proc` filesystem
- **Permission-dependent**: Some process details may not be available if you lack permissions to read `/proc/[pid]/status` files
- **Container environments**: In containerized environments, `/proc/meminfo` may show host memory rather than container limits
- **No real-time monitoring**: memwhy shows a snapshot at the time of execution, not continuous monitoring

## Requirements

- Python 3.7 or later
- Linux operating system
- `/proc` filesystem mounted
- No external dependencies (uses only Python standard library)

## License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0-or-later).

See the [LICENSE](LICENSE) file for details.
