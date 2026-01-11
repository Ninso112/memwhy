"""
Core module for collecting memory information from /proc filesystem.
"""

import os
from collections import namedtuple
from dataclasses import dataclass
from typing import List, Optional, Dict


@dataclass
class ProcessMemory:
    """Memory information for a single process."""
    pid: int
    name: str
    rss_kb: int  # Resident Set Size in KiB
    swap_kb: int  # Swap usage in KiB


@dataclass
class MemoryInfo:
    """System memory information."""
    total_kb: int
    used_kb: int
    free_kb: int
    available_kb: int
    cached_kb: int
    buffers_kb: int
    swap_total_kb: int
    swap_used_kb: int
    swap_free_kb: int
    processes: List[ProcessMemory]


def read_meminfo() -> Dict[str, int]:
    """
    Read and parse /proc/meminfo into a dictionary.
    
    Returns:
        Dictionary mapping memory field names to values in KiB.
        Returns empty dict if file cannot be read.
    """
    meminfo = {}
    try:
        with open('/proc/meminfo', 'r') as f:
            for line in f:
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    # Extract numeric value (remove "kB" suffix if present)
                    value = value.strip().split()[0]
                    try:
                        meminfo[key] = int(value)
                    except ValueError:
                        continue
    except (IOError, OSError):
        pass
    return meminfo


def get_process_name(pid: int) -> Optional[str]:
    """
    Get process name for a given PID.
    
    Args:
        pid: Process ID
        
    Returns:
        Process name or None if not accessible
    """
    # Try /proc/[pid]/comm first (simpler)
    try:
        comm_path = f'/proc/{pid}/comm'
        with open(comm_path, 'r') as f:
            return f.read().strip()
    except (IOError, OSError):
        pass
    
    # Fallback to /proc/[pid]/status
    try:
        status_path = f'/proc/{pid}/status'
        with open(status_path, 'r') as f:
            for line in f:
                if line.startswith('Name:'):
                    return line.split(':', 1)[1].strip()
    except (IOError, OSError):
        pass
    
    return None


def get_process_memory(pid: int) -> Optional[ProcessMemory]:
    """
    Get memory information for a process from /proc/[pid]/status.
    
    Args:
        pid: Process ID
        
    Returns:
        ProcessMemory object or None if not accessible
    """
    status_path = f'/proc/{pid}/status'
    rss_kb = 0
    swap_kb = 0
    
    try:
        with open(status_path, 'r') as f:
            for line in f:
                if line.startswith('VmRSS:'):
                    # Format: "VmRSS:     12345 kB"
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            rss_kb = int(parts[1])
                        except ValueError:
                            pass
                elif line.startswith('VmSwap:'):
                    # Format: "VmSwap:     1234 kB"
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            swap_kb = int(parts[1])
                        except ValueError:
                            pass
    except (IOError, OSError):
        return None
    
    name = get_process_name(pid)
    if name is None:
        return None
    
    return ProcessMemory(pid=pid, name=name, rss_kb=rss_kb, swap_kb=swap_kb)


def scan_processes() -> List[ProcessMemory]:
    """
    Scan all processes in /proc and collect memory information.
    
    Returns:
        List of ProcessMemory objects, sorted by RSS (descending)
    """
    processes = []
    
    try:
        pids = [int(entry) for entry in os.listdir('/proc') 
                if entry.isdigit()]
    except (OSError, ValueError):
        return processes
    
    for pid in pids:
        proc_mem = get_process_memory(pid)
        if proc_mem is not None:
            processes.append(proc_mem)
    
    # Sort by RSS descending
    processes.sort(key=lambda p: p.rss_kb, reverse=True)
    return processes


def collect_memory_data() -> MemoryInfo:
    """
    Collect system memory information from /proc.
    
    Returns:
        MemoryInfo object with system and process memory data
    """
    meminfo = read_meminfo()
    
    # Extract memory values (default to 0 if not found)
    total_kb = meminfo.get('MemTotal', 0)
    free_kb = meminfo.get('MemFree', 0)
    available_kb = meminfo.get('MemAvailable', 0)
    cached_kb = meminfo.get('Cached', 0)
    buffers_kb = meminfo.get('Buffers', 0)
    
    # Calculate used memory (total - free - cached - buffers)
    # Alternative: total - available (if MemAvailable exists)
    if available_kb > 0:
        used_kb = total_kb - available_kb
    else:
        used_kb = total_kb - free_kb - cached_kb - buffers_kb
    
    swap_total_kb = meminfo.get('SwapTotal', 0)
    swap_free_kb = meminfo.get('SwapFree', 0)
    swap_used_kb = swap_total_kb - swap_free_kb
    
    processes = scan_processes()
    
    return MemoryInfo(
        total_kb=total_kb,
        used_kb=used_kb,
        free_kb=free_kb,
        available_kb=available_kb,
        cached_kb=cached_kb,
        buffers_kb=buffers_kb,
        swap_total_kb=swap_total_kb,
        swap_used_kb=swap_used_kb,
        swap_free_kb=swap_free_kb,
        processes=processes
    )
