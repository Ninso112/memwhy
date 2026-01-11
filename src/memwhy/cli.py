"""
Command-line interface for memwhy.
"""

import argparse
import sys

from .core import collect_memory_data
from .formatting import format_text_output, format_json_output


def parse_args():
    """
    Parse command-line arguments.
    
    Returns:
        argparse.Namespace with parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='Explain why your memory is full. Display RAM and swap usage by process and cache.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  memwhy                    # Show default summary with top 5 processes
  memwhy --top 10           # Show top 10 processes
  memwhy --include-swap     # Highlight swap usage
  memwhy --json             # Output as JSON
  memwhy --json --top 10    # JSON output with top 10 processes
        """
    )
    
    parser.add_argument(
        '--top',
        type=int,
        default=5,
        metavar='N',
        help='Number of top processes to display (default: 5)'
    )
    
    parser.add_argument(
        '--include-swap',
        action='store_true',
        help='Highlight swap usage in output'
    )
    
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output data in JSON format'
    )
    
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )
    
    return parser.parse_args()


def main():
    """
    Main entry point for the CLI.
    """
    args = parse_args()
    
    # Validate --top argument
    if args.top < 1:
        print("Error: --top must be at least 1", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Collect memory data
        meminfo = collect_memory_data()
    except Exception as e:
        print(f"Error: Failed to collect memory data: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Check if we got any data
    if meminfo.total_kb == 0:
        print("Warning: Could not read memory information from /proc/meminfo", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Format and output
        if args.json:
            output = format_json_output(
                meminfo,
                top_n=args.top,
                include_swap=args.include_swap
            )
        else:
            output = format_text_output(
                meminfo,
                top_n=args.top,
                include_swap=args.include_swap,
                use_color=not args.no_color
            )
        
        print(output)
    except Exception as e:
        print(f"Error: Failed to format output: {e}", file=sys.stderr)
        sys.exit(1)
