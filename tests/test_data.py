"""
Test data for memwhy tests.
"""

# Sample /proc/meminfo content
SAMPLE_MEMINFO = """MemTotal:       16337948 kB
MemFree:         2345678 kB
MemAvailable:    5678901 kB
Buffers:          123456 kB
Cached:          3456789 kB
SwapCached:       123456 kB
Active:          4567890 kB
Inactive:        2345678 kB
Active(anon):    1234567 kB
Inactive(anon):   567890 kB
Active(file):    3333323 kB
Inactive(file):  1777788 kB
Unevictable:           0 kB
Mlocked:               0 kB
SwapTotal:       8388604 kB
SwapFree:        7345678 kB
Dirty:               123 kB
Writeback:             0 kB
AnonPages:       1802456 kB
Mapped:           234567 kB
Shmem:             12345 kB
KReclaimable:     234567 kB
Slab:             456789 kB
SReclaimable:     234567 kB
SUnreclaim:       222222 kB
KernelStack:       12345 kB
PageTables:        23456 kB
NFS_Unstable:          0 kB
Bounce:                0 kB
WritebackTmp:          0 kB
CommitLimit:    16552576 kB
Committed_AS:    2345678 kB
VmallocTotal:   34359738367 kB
VmallocUsed:       12345 kB
VmallocChunk:          0 kB
Percpu:            12345 kB
HardwareCorrupted:     0 kB
AnonHugePages:    123456 kB
ShmemHugePages:        0 kB
ShmemPmdMapped:        0 kB
FileHugePages:         0 kB
FilePmdMapped:         0 kB
HugePages_Total:       0
HugePages_Free:        0
HugePages_Rsvd:        0
HugePages_Surp:        0
Hugepagesize:       2048 kB
Hugetlb:               0 kB
DirectMap4k:      1234567 kB
DirectMap2M:     16777216 kB
DirectMap1G:           0 kB
"""

# Sample /proc/[pid]/status content
SAMPLE_PROC_STATUS = """Name:	python3
Umask:	0022
State:	S (sleeping)
Tgid:	12345
Ngid:	0
Pid:	12345
PPid:	5678
TracerPid:	0
Uid:	1000	1000	1000	1000
Gid:	1000	1000	1000	1000
FDSize:	64
Groups:	4 24 27 30 46 116 1000
NStgid:	12345
NSpid:	12345
NSpgid:	12345
NSsid:	12345
VmPeak:	  1234567 kB
VmSize:	  1234567 kB
VmLck:	       0 kB
VmPin:	       0 kB
VmHWM:	  234567 kB
VmRSS:	  234567 kB
RssAnon:	  123456 kB
RssFile:	  111111 kB
RssShmem:	     123 kB
VmData:	  567890 kB
VmStk:	     132 kB
VmExe:	      12 kB
VmLib:	   12345 kB
VmPTE:	    1234 kB
VmPMD:	      16 kB
VmSwap:	   56789 kB
HugetlbPages:	       0 kB
CoreDump:	0
THP_enabled:	1
Threads:	5
SigQ:	0/12345
SigPnd:	0000000000000000
ShdPnd:	0000000000000000
SigBlk:	0000000000000000
SigIgn:	0000000001001000
SigCgt:	0000000180000002
CapInh:	0000000000000000
CapPrm:	0000000000000000
CapEff:	0000000000000000
CapBnd:	0000003fffffffff
CapAmb:	0000000000000000
NoNewPrivs:	0
Seccomp:	0
Speculation_Store_Bypass:	thread vulnerable
Cpus_allowed:	ffffffff,ffffffff
Cpus_allowed_list:	0-63
Mems_allowed:	1
Mems_allowed_list:	0
voluntary_ctxt_switches:	12345
nonvoluntary_ctxt_switches:	678
"""

# Sample /proc/[pid]/comm content
SAMPLE_PROC_COMM = "python3\n"
