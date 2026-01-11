"""
Tests for core module.
"""

import unittest
from unittest.mock import mock_open, patch

from memwhy.core import (
    read_meminfo,
    get_process_name,
    get_process_memory,
    scan_processes,
    collect_memory_data,
    ProcessMemory,
    MemoryInfo
)
from tests.test_data import SAMPLE_MEMINFO, SAMPLE_PROC_STATUS, SAMPLE_PROC_COMM


class TestReadMeminfo(unittest.TestCase):
    """Tests for read_meminfo function."""
    
    def test_read_meminfo_success(self):
        """Test successful parsing of /proc/meminfo."""
        with patch('builtins.open', mock_open(read_data=SAMPLE_MEMINFO)):
            result = read_meminfo()
        
        self.assertIsInstance(result, dict)
        self.assertEqual(result['MemTotal'], 16337948)
        self.assertEqual(result['MemFree'], 2345678)
        self.assertEqual(result['MemAvailable'], 5678901)
        self.assertEqual(result['Cached'], 3456789)
        self.assertEqual(result['Buffers'], 123456)
        self.assertEqual(result['SwapTotal'], 8388604)
        self.assertEqual(result['SwapFree'], 7345678)
    
    def test_read_meminfo_file_not_found(self):
        """Test handling of missing /proc/meminfo."""
        with patch('builtins.open', side_effect=IOError("No such file")):
            result = read_meminfo()
        
        self.assertIsInstance(result, dict)
        self.assertEqual(len(result), 0)
    
    def test_read_meminfo_malformed_line(self):
        """Test handling of malformed lines."""
        malformed = "MemTotal:       16337948 kB\nInvalid line\nMemFree:         2345678 kB\n"
        with patch('builtins.open', mock_open(read_data=malformed)):
            result = read_meminfo()
        
        self.assertEqual(result['MemTotal'], 16337948)
        self.assertEqual(result['MemFree'], 2345678)


class TestGetProcessName(unittest.TestCase):
    """Tests for get_process_name function."""
    
    def test_get_process_name_from_comm(self):
        """Test reading process name from /proc/[pid]/comm."""
        with patch('builtins.open', mock_open(read_data=SAMPLE_PROC_COMM)):
            result = get_process_name(12345)
        
        self.assertEqual(result, "python3")
    
    def test_get_process_name_from_status(self):
        """Test reading process name from /proc/[pid]/status."""
        # Mock comm to fail, status to succeed
        def mock_open_side_effect(path, *args, **kwargs):
            if 'comm' in path:
                raise IOError("Permission denied")
            elif 'status' in path:
                return mock_open(read_data=SAMPLE_PROC_STATUS)(path, *args, **kwargs)
        
        with patch('builtins.open', side_effect=mock_open_side_effect):
            result = get_process_name(12345)
        
        self.assertEqual(result, "python3")
    
    def test_get_process_name_not_accessible(self):
        """Test handling of inaccessible process."""
        with patch('builtins.open', side_effect=IOError("Permission denied")):
            result = get_process_name(12345)
        
        self.assertIsNone(result)


class TestGetProcessMemory(unittest.TestCase):
    """Tests for get_process_memory function."""
    
    def test_get_process_memory_success(self):
        """Test successful reading of process memory."""
        with patch('memwhy.core.get_process_name', return_value='python3'):
            with patch('builtins.open', mock_open(read_data=SAMPLE_PROC_STATUS)):
                result = get_process_memory(12345)
        
        self.assertIsInstance(result, ProcessMemory)
        self.assertEqual(result.pid, 12345)
        self.assertEqual(result.name, 'python3')
        self.assertEqual(result.rss_kb, 234567)
        self.assertEqual(result.swap_kb, 56789)
    
    def test_get_process_memory_no_name(self):
        """Test handling when process name cannot be read."""
        with patch('memwhy.core.get_process_name', return_value=None):
            result = get_process_memory(12345)
        
        self.assertIsNone(result)
    
    def test_get_process_memory_file_not_found(self):
        """Test handling of missing status file."""
        with patch('builtins.open', side_effect=IOError("No such file")):
            result = get_process_memory(12345)
        
        self.assertIsNone(result)


class TestScanProcesses(unittest.TestCase):
    """Tests for scan_processes function."""
    
    @patch('os.listdir')
    @patch('memwhy.core.get_process_memory')
    def test_scan_processes_success(self, mock_get_mem, mock_listdir):
        """Test successful process scanning."""
        # Mock /proc directory listing
        mock_listdir.return_value = ['1', '2', '12345', 'self', 'thread-self']
        
        # Mock process memory data
        mock_get_mem.side_effect = [
            ProcessMemory(pid=1, name='init', rss_kb=1000, swap_kb=0),
            ProcessMemory(pid=2, name='kthreadd', rss_kb=500, swap_kb=0),
            ProcessMemory(pid=12345, name='python3', rss_kb=234567, swap_kb=56789),
        ]
        
        result = scan_processes()
        
        self.assertEqual(len(result), 3)
        # Should be sorted by RSS descending
        self.assertEqual(result[0].pid, 12345)
        self.assertEqual(result[0].rss_kb, 234567)
        self.assertEqual(result[1].pid, 1)
        self.assertEqual(result[2].pid, 2)
    
    @patch('os.listdir')
    def test_scan_processes_empty(self, mock_listdir):
        """Test handling of empty /proc directory."""
        mock_listdir.side_effect = OSError("Permission denied")
        result = scan_processes()
        
        self.assertEqual(len(result), 0)


class TestCollectMemoryData(unittest.TestCase):
    """Tests for collect_memory_data function."""
    
    @patch('memwhy.core.scan_processes')
    @patch('memwhy.core.read_meminfo')
    def test_collect_memory_data_success(self, mock_read_meminfo, mock_scan_processes):
        """Test successful memory data collection."""
        # Mock meminfo
        mock_read_meminfo.return_value = {
            'MemTotal': 16337948,
            'MemFree': 2345678,
            'MemAvailable': 5678901,
            'Cached': 3456789,
            'Buffers': 123456,
            'SwapTotal': 8388604,
            'SwapFree': 7345678,
        }
        
        # Mock processes
        mock_scan_processes.return_value = [
            ProcessMemory(pid=12345, name='python3', rss_kb=234567, swap_kb=56789),
            ProcessMemory(pid=1, name='init', rss_kb=1000, swap_kb=0),
        ]
        
        result = collect_memory_data()
        
        self.assertIsInstance(result, MemoryInfo)
        self.assertEqual(result.total_kb, 16337948)
        self.assertEqual(result.free_kb, 2345678)
        self.assertEqual(result.available_kb, 5678901)
        self.assertEqual(result.cached_kb, 3456789)
        self.assertEqual(result.buffers_kb, 123456)
        self.assertEqual(result.swap_total_kb, 8388604)
        self.assertEqual(result.swap_free_kb, 7345678)
        self.assertEqual(result.swap_used_kb, 8388604 - 7345678)
        self.assertEqual(len(result.processes), 2)
        # Used should be calculated correctly
        self.assertEqual(result.used_kb, 16337948 - 5678901)  # total - available


if __name__ == '__main__':
    unittest.main()
