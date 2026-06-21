#!/usr/bin/env python3
import sys
import subprocess
import shutil
import argparse
from pathlib import Path

# Common locations for markitdown
MARKITDOWN_PATHS = [
    Path.home() / ".local" / "bin" / "markitdown",
    Path("/usr/local/bin/markitdown"),
    Path("/usr/bin/markitdown"),
]

def find_markitdown():
    # 1. Check common absolute paths
    for path in MARKITDOWN_PATHS:
        if path.is_file() and shutil.which(str(path)):
            return str(path)
    
    # 2. Check general PATH environment variable
    path_in_env = shutil.which("markitdown")
    if path_in_env:
        return path_in_env
        
    return None

def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF, docx, xlsx, pptx, and other documents to Markdown using markitdown."
    )
    parser.add_argument("input_file", help="Path to the input document file.")
    parser.add_argument("-o", "--output", help="Path to save the output Markdown. If omitted, prints to stdout.")
    
    args = parser.parse_args()
    
    markitdown_bin = find_markitdown()
    if not markitdown_bin:
        print("Error: 'markitdown' executable could not be found.", file=sys.stderr)
        print("Please ensure markitdown is installed in your system or available in PATH.", file=sys.stderr)
        sys.exit(1)
        
    input_path = Path(args.input_file).resolve()
    if not input_path.exists():
        print(f"Error: Input file '{args.input_file}' does not exist.", file=sys.stderr)
        sys.exit(1)
        
    # Build execution command
    cmd = [markitdown_bin, str(input_path)]
    if args.output:
        cmd.extend(["-o", str(Path(args.output).resolve())])
        
    # Execute markitdown
    try:
        result = subprocess.run(cmd, check=True, capture_output=args.output is None, text=True)
        if args.output:
            print(f"Successfully converted '{args.input_file}' to '{args.output}'.")
        else:
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error during conversion: {e.stderr}", file=sys.stderr)
        sys.exit(e.returncode)

if __name__ == "__main__":
    main()
