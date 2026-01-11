"""
Formatting module for text and JSON output.
"""

import json
from typing import List

from .core import MemoryInfo, ProcessMemory


# ANSI color codes
COLOR_RESET = '\033[0m'
COLOR_BOLD = '\033[1m'
COLOR_DIM = '\033[2m'
COLOR_CYAN = '\033[36m'
COLOR_YELLOW = '\033[33m'
COLOR_GREEN = '\033[32m'
COLOR_RED = '\033[31m'


def format_human_readable(kb: int) -> str:
    """
    Convert KiB to human-readable format (KiB, MiB, GiB).
    
    Args:
        kb: Value in KiB
        
    Returns:
        Formatted string (e.g., "1.5 GiB")
    """
    if kb < 1024:
        return f"{kb} KiB"
    elif kb < 1024 * 1024:
        return f"{kb / 1024:.2f} MiB"
    else:
        return f"{kb / (1024 * 1024):.2f} GiB"


def format_bytes(kb: int) -> int:
    """Convert KiB to bytes."""
    return kb * 1024


def generate_summary(meminfo: MemoryInfo, top_n: int) -> str:
    """
    Generate a human-readable summary of memory usage.
    
    Args:
        meminfo: MemoryInfo object
        top_n: Number of top processes to consider
        
    Returns:
        Summary string (2-4 sentences)
    """
    total_mb = meminfo.total_kb / 1024
    used_mb = meminfo.used_kb / 1024
    cached_mb = meminfo.cached_kb / 1024
    buffers_mb = meminfo.buffers_kb / 1024
    
    # Calculate percentage
    used_percent = (used_mb / total_mb * 100) if total_mb > 0 else 0
    cache_percent = (cached_mb / total_mb * 100) if total_mb > 0 else 0
    
    summary_parts = []
    
    # Overall usage
    if used_percent > 80:
        summary_parts.append(f"Memory usage is high ({used_percent:.1f}% used).")
    elif used_percent > 50:
        summary_parts.append(f"Memory usage is moderate ({used_percent:.1f}% used).")
    else:
        summary_parts.append(f"Memory usage is low ({used_percent:.1f}% used).")
    
    # Cache usage
    if cache_percent > 30:
        summary_parts.append(f"Most memory is used by caches ({format_human_readable(meminfo.cached_kb)} cached, {format_human_readable(meminfo.buffers_kb)} buffers).")
    elif meminfo.cached_kb + meminfo.buffers_kb > 0:
        summary_parts.append(f"Some memory is used for caching ({format_human_readable(meminfo.cached_kb + meminfo.buffers_kb)} total).")
    
    # Top processes
    top_processes = meminfo.processes[:top_n]
    if top_processes:
        top_total_mb = sum(p.rss_kb for p in top_processes) / 1024
        top_percent = (top_total_mb / total_mb * 100) if total_mb > 0 else 0
        
        if top_percent > 40:
            process_names = ", ".join(p.name for p in top_processes[:3])
            if len(top_processes) > 3:
                process_names += f" and {len(top_processes) - 3} more"
            summary_parts.append(f"These {len(top_processes)} processes use most of your RAM ({format_human_readable(sum(p.rss_kb for p in top_processes))}): {process_names}.")
        elif top_percent > 20:
            summary_parts.append(f"Top {len(top_processes)} processes consume {format_human_readable(sum(p.rss_kb for p in top_processes))} of RAM.")
    
    # Swap usage
    if meminfo.swap_total_kb > 0:
        swap_percent = (meminfo.swap_used_kb / meminfo.swap_total_kb * 100) if meminfo.swap_total_kb > 0 else 0
        if swap_percent > 50:
            summary_parts.append(f"Swap is heavily used ({swap_percent:.1f}%, {format_human_readable(meminfo.swap_used_kb)} used).")
        elif swap_percent > 0:
            summary_parts.append(f"Swap is in use ({format_human_readable(meminfo.swap_used_kb)} used).")
    
    return " ".join(summary_parts)


def format_text_output(meminfo: MemoryInfo, top_n: int, include_swap: bool, use_color: bool) -> str:
    """
    Format memory information as human-readable text.
    
    Args:
        meminfo: MemoryInfo object
        top_n: Number of top processes to show
        include_swap: Whether to highlight swap usage
        use_color: Whether to use ANSI color codes
        
    Returns:
        Formatted text string
    """
    lines = []
    
    # Color helper
    def c(text: str, color_code: str) -> str:
        return f"{color_code}{text}{COLOR_RESET}" if use_color else text
    
    def bold(text: str) -> str:
        return c(text, COLOR_BOLD)
    
    # Memory Summary Section
    lines.append(bold("Memory Summary:"))
    lines.append(f"  Total:    {format_human_readable(meminfo.total_kb)}")
    
    used_str = format_human_readable(meminfo.used_kb)
    if use_color:
        used_percent = (meminfo.used_kb / meminfo.total_kb * 100) if meminfo.total_kb > 0 else 0
        if used_percent > 80:
            used_str = c(used_str, COLOR_RED)
        elif used_percent > 50:
            used_str = c(used_str, COLOR_YELLOW)
    lines.append(f"  Used:     {used_str}")
    
    lines.append(f"  Free:     {format_human_readable(meminfo.free_kb)}")
    
    if meminfo.available_kb > 0:
        lines.append(f"  Available: {format_human_readable(meminfo.available_kb)}")
    
    lines.append(f"  Cached:   {format_human_readable(meminfo.cached_kb)}")
    lines.append(f"  Buffers:  {format_human_readable(meminfo.buffers_kb)}")
    lines.append("")
    
    # Swap Section
    if meminfo.swap_total_kb > 0:
        lines.append(bold("Swap:"))
        swap_str = f"{format_human_readable(meminfo.swap_used_kb)} / {format_human_readable(meminfo.swap_total_kb)}"
        if include_swap and use_color and meminfo.swap_used_kb > 0:
            swap_str = c(swap_str, COLOR_YELLOW)
        lines.append(f"  Used: {swap_str}")
        lines.append("")
    
    # Top Processes Section
    top_processes = meminfo.processes[:top_n]
    if top_processes:
        lines.append(bold(f"Top {len(top_processes)} Processes (by RSS):"))
        
        # Calculate column widths
        max_name_len = max(len(p.name) for p in top_processes) if top_processes else 10
        max_name_len = max(max_name_len, 10)
        
        # Header
        header = f"  {'PID':<8} {'Name':<{max_name_len}} {'RSS':>12}"
        if include_swap:
            header += f" {'Swap':>12}"
        lines.append(header)
        lines.append("  " + "-" * (len(header) - 2))
        
        # Process rows
        for proc in top_processes:
            name = proc.name[:max_name_len] if len(proc.name) <= max_name_len else proc.name[:max_name_len-3] + "..."
            rss_str = format_human_readable(proc.rss_kb).rjust(12)
            row = f"  {proc.pid:<8} {name:<{max_name_len}} {rss_str}"
            if include_swap:
                swap_str = format_human_readable(proc.swap_kb).rjust(12)
                if use_color and proc.swap_kb > 0:
                    swap_str = c(swap_str, COLOR_YELLOW)
                row += f" {swap_str}"
            lines.append(row)
        lines.append("")
    
    # Summary
    summary = generate_summary(meminfo, top_n)
    lines.append(bold("Summary:"))
    lines.append(f"  {summary}")
    
    return "\n".join(lines)


def format_json_output(meminfo: MemoryInfo, top_n: int, include_swap: bool) -> str:
    """
    Format memory information as JSON.
    
    Args:
        meminfo: MemoryInfo object
        top_n: Number of top processes to include
        include_swap: Whether to include swap in process data
        
    Returns:
        JSON string
    """
    top_processes = meminfo.processes[:top_n]
    
    data = {
        "memory": {
            "total_bytes": format_bytes(meminfo.total_kb),
            "used_bytes": format_bytes(meminfo.used_kb),
            "free_bytes": format_bytes(meminfo.free_kb),
            "available_bytes": format_bytes(meminfo.available_kb),
            "cached_bytes": format_bytes(meminfo.cached_kb),
            "buffers_bytes": format_bytes(meminfo.buffers_kb),
            "total_kib": meminfo.total_kb,
            "used_kib": meminfo.used_kb,
            "free_kib": meminfo.free_kb,
            "available_kib": meminfo.available_kb,
            "cached_kib": meminfo.cached_kb,
            "buffers_kib": meminfo.buffers_kb,
        },
        "swap": {
            "total_bytes": format_bytes(meminfo.swap_total_kb),
            "used_bytes": format_bytes(meminfo.swap_used_kb),
            "free_bytes": format_bytes(meminfo.swap_free_kb),
            "total_kib": meminfo.swap_total_kb,
            "used_kib": meminfo.swap_used_kb,
            "free_kib": meminfo.swap_free_kb,
        },
        "processes": [
            {
                "pid": proc.pid,
                "name": proc.name,
                "rss_bytes": format_bytes(proc.rss_kb),
                "rss_kib": proc.rss_kb,
                **({"swap_bytes": format_bytes(proc.swap_kb), "swap_kib": proc.swap_kb} if include_swap else {})
            }
            for proc in top_processes
        ],
        "summary": generate_summary(meminfo, top_n)
    }
    
    return json.dumps(data, indent=2)
