"""
Tests for formatting module.
"""

import json
import unittest

from memwhy.core import MemoryInfo, ProcessMemory
from memwhy.formatting import (
    format_human_readable,
    format_bytes,
    generate_summary,
    format_text_output,
    format_json_output,
)


class TestFormatHumanReadable(unittest.TestCase):
    """Tests for format_human_readable function."""
    
    def test_format_kib(self):
        """Test formatting values less than 1 MiB."""
        self.assertEqual(format_human_readable(512), "512 KiB")
        self.assertEqual(format_human_readable(1023), "1023 KiB")
    
    def test_format_mib(self):
        """Test formatting values in MiB range."""
        self.assertEqual(format_human_readable(1024), "1.00 MiB")
        self.assertEqual(format_human_readable(1536), "1.50 MiB")
        self.assertEqual(format_human_readable(2048), "2.00 MiB")
    
    def test_format_gib(self):
        """Test formatting values in GiB range."""
        self.assertEqual(format_human_readable(1024 * 1024), "1.00 GiB")
        self.assertEqual(format_human_readable(1536 * 1024), "1.50 GiB")


class TestFormatBytes(unittest.TestCase):
    """Tests for format_bytes function."""
    
    def test_format_bytes(self):
        """Test KiB to bytes conversion."""
        self.assertEqual(format_bytes(1), 1024)
        self.assertEqual(format_bytes(1024), 1024 * 1024)
        self.assertEqual(format_bytes(0), 0)


class TestGenerateSummary(unittest.TestCase):
    """Tests for generate_summary function."""
    
    def test_summary_high_usage(self):
        """Test summary for high memory usage."""
        meminfo = MemoryInfo(
            total_kb=16337948,  # ~16 GB
            used_kb=14704153,   # ~14 GB (90%)
            free_kb=1633795,
            available_kb=1633795,
            cached_kb=3456789,
            buffers_kb=123456,
            swap_total_kb=8388604,
            swap_used_kb=1042926,  # ~1 GB
            swap_free_kb=7345678,
            processes=[
                ProcessMemory(pid=1, name='process1', rss_kb=8 * 1024 * 1024, swap_kb=0),  # 8 GB
                ProcessMemory(pid=2, name='process2', rss_kb=4 * 1024 * 1024, swap_kb=0),  # 4 GB
                ProcessMemory(pid=3, name='process3', rss_kb=2 * 1024 * 1024, swap_kb=0),  # 2 GB
            ]
        )
        
        summary = generate_summary(meminfo, top_n=3)
        
        self.assertIn("high", summary.lower())
        self.assertIn("process", summary.lower())
        # Should mention top processes
        self.assertIn("process1", summary)
    
    def test_summary_low_usage(self):
        """Test summary for low memory usage."""
        meminfo = MemoryInfo(
            total_kb=16337948,
            used_kb=4895384,   # ~4.8 GB (30%)
            free_kb=11442563,
            available_kb=11442563,
            cached_kb=1000000,
            buffers_kb=100000,
            swap_total_kb=8388604,
            swap_used_kb=0,
            swap_free_kb=8388604,
            processes=[
                ProcessMemory(pid=1, name='process1', rss_kb=500 * 1024, swap_kb=0),
            ]
        )
        
        summary = generate_summary(meminfo, top_n=5)
        
        self.assertIn("low", summary.lower())


class TestFormatTextOutput(unittest.TestCase):
    """Tests for format_text_output function."""
    
    def test_format_text_output_basic(self):
        """Test basic text output formatting."""
        meminfo = MemoryInfo(
            total_kb=16337948,
            used_kb=4895384,
            free_kb=11442563,
            available_kb=11442563,
            cached_kb=3456789,
            buffers_kb=123456,
            swap_total_kb=8388604,
            swap_used_kb=0,
            swap_free_kb=8388604,
            processes=[
                ProcessMemory(pid=12345, name='python3', rss_kb=234567, swap_kb=0),
                ProcessMemory(pid=1, name='init', rss_kb=1000, swap_kb=0),
            ]
        )
        
        output = format_text_output(meminfo, top_n=2, include_swap=False, use_color=False)
        
        self.assertIn("Memory Summary", output)
        self.assertIn("Total", output)
        self.assertIn("Used", output)
        self.assertIn("Cached", output)
        self.assertIn("python3", output)
        self.assertIn("12345", output)
        self.assertIn("Summary", output)
    
    def test_format_text_output_with_swap(self):
        """Test text output with swap information."""
        meminfo = MemoryInfo(
            total_kb=16337948,
            used_kb=4895384,
            free_kb=11442563,
            available_kb=11442563,
            cached_kb=3456789,
            buffers_kb=123456,
            swap_total_kb=8388604,
            swap_used_kb=1042926,
            swap_free_kb=7345678,
            processes=[
                ProcessMemory(pid=12345, name='python3', rss_kb=234567, swap_kb=56789),
            ]
        )
        
        output = format_text_output(meminfo, top_n=1, include_swap=True, use_color=False)
        
        self.assertIn("Swap", output)
        self.assertIn("56789", output)  # Swap value from process


class TestFormatJsonOutput(unittest.TestCase):
    """Tests for format_json_output function."""
    
    def test_format_json_output_basic(self):
        """Test basic JSON output formatting."""
        meminfo = MemoryInfo(
            total_kb=16337948,
            used_kb=4895384,
            free_kb=11442563,
            available_kb=11442563,
            cached_kb=3456789,
            buffers_kb=123456,
            swap_total_kb=8388604,
            swap_used_kb=0,
            swap_free_kb=8388604,
            processes=[
                ProcessMemory(pid=12345, name='python3', rss_kb=234567, swap_kb=0),
            ]
        )
        
        output = format_json_output(meminfo, top_n=1, include_swap=False)
        data = json.loads(output)
        
        self.assertIn('memory', data)
        self.assertIn('swap', data)
        self.assertIn('processes', data)
        self.assertIn('summary', data)
        
        self.assertEqual(data['memory']['total_kib'], 16337948)
        self.assertEqual(data['memory']['total_bytes'], 16337948 * 1024)
        self.assertEqual(len(data['processes']), 1)
        self.assertEqual(data['processes'][0]['pid'], 12345)
        self.assertEqual(data['processes'][0]['name'], 'python3')
        self.assertIn('rss_kib', data['processes'][0])
        self.assertNotIn('swap_kib', data['processes'][0])  # include_swap=False
    
    def test_format_json_output_with_swap(self):
        """Test JSON output with swap information."""
        meminfo = MemoryInfo(
            total_kb=16337948,
            used_kb=4895384,
            free_kb=11442563,
            available_kb=11442563,
            cached_kb=3456789,
            buffers_kb=123456,
            swap_total_kb=8388604,
            swap_used_kb=1042926,
            swap_free_kb=7345678,
            processes=[
                ProcessMemory(pid=12345, name='python3', rss_kb=234567, swap_kb=56789),
            ]
        )
        
        output = format_json_output(meminfo, top_n=1, include_swap=True)
        data = json.loads(output)
        
        self.assertIn('swap_kib', data['processes'][0])
        self.assertEqual(data['processes'][0]['swap_kib'], 56789)


if __name__ == '__main__':
    unittest.main()
