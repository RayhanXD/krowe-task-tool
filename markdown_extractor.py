#!/usr/bin/env python3
"""
Markdown Content Extractor

This script extracts text content from all markdown files in a directory
and exports them to either JSON or CSV format.

Usage:
    python markdown_extractor.py [options]
    
Options:
    -f, --format    Output format: 'json' or 'csv' (default: json)
    -o, --output    Output filename (optional)
    -d, --directory Directory containing markdown files (default: ./all_task_data)
    --both          Generate both JSON and CSV files
    -v, --verbose   Verbose output
"""

import os
import json
import csv
import glob
import argparse
from pathlib import Path
from datetime import datetime
import sys

def find_markdown_files(directory_path):
    """
    Find all markdown files in the specified directory and subdirectories.
    
    Args:
        directory_path (str): Path to directory containing markdown files
        
    Returns:
        list: List of markdown file paths
    """
    md_files = []
    
    # Search for .md files recursively
    pattern = os.path.join(directory_path, "**", "*.md")
    md_files.extend(glob.glob(pattern, recursive=True))
    
    # Also search in the root directory
    pattern = os.path.join(directory_path, "*.md")
    md_files.extend(glob.glob(pattern, recursive=True))
    
    # Remove duplicates and sort
    md_files = sorted(list(set(md_files)))
    
    return md_files

def extract_markdown_content(file_path, base_directory):
    """
    Extract content and metadata from a single markdown file.
    
    Args:
        file_path (str): Path to the markdown file
        base_directory (str): Base directory for relative path calculation
        
    Returns:
        dict: Dictionary containing file metadata and content
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            
        # Calculate file statistics
        char_count = len(content)
        line_count = len(content.splitlines())
        word_count = len(content.split())
        
        # Extract file information
        filename = Path(file_path).stem
        file_extension = Path(file_path).suffix
        relative_path = os.path.relpath(file_path, base_directory)
        file_size = os.path.getsize(file_path)
        
        # Get file modification time
        mod_time = os.path.getmtime(file_path)
        mod_datetime = datetime.fromtimestamp(mod_time).isoformat()
        
        return {
            "filename": filename,
            "file_extension": file_extension,
            "relative_path": relative_path,
            "full_path": file_path,
            "content": content,
            "character_count": char_count,
            "word_count": word_count,
            "line_count": line_count,
            "file_size_bytes": file_size,
            "last_modified": mod_datetime,
            "extraction_timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")
        return None

def save_to_json(data, output_file, verbose=False):
    """
    Save extracted data to JSON file.
    
    Args:
        data (list): List of dictionaries containing markdown data
        output_file (str): Output JSON filename
        verbose (bool): Whether to print verbose output
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as json_file:
            json.dump({
                "metadata": {
                    "total_files": len(data),
                    "extraction_date": datetime.now().isoformat(),
                    "total_characters": sum(item['character_count'] for item in data),
                    "total_words": sum(item['word_count'] for item in data),
                    "total_lines": sum(item['line_count'] for item in data)
                },
                "files": data
            }, json_file, indent=2, ensure_ascii=False)
        
        if verbose:
            print(f"✅ Successfully saved JSON data to: {output_file}")
            
    except Exception as e:
        print(f"❌ Error saving JSON file: {str(e)}")

def save_to_csv(data, output_file, verbose=False):
    """
    Save extracted data to CSV file.
    
    Args:
        data (list): List of dictionaries containing markdown data
        output_file (str): Output CSV filename
        verbose (bool): Whether to print verbose output
    """
    try:
        if not data:
            print("No data to save to CSV")
            return
            
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            # Use the keys from the first item as fieldnames
            fieldnames = data[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write header
            writer.writeheader()
            
            # Write data rows
            writer.writerows(data)
        
        if verbose:
            print(f"✅ Successfully saved CSV data to: {output_file}")
            
    except Exception as e:
        print(f"❌ Error saving CSV file: {str(e)}")

def print_summary(data):
    """
    Print a summary of the extracted data.
    
    Args:
        data (list): List of dictionaries containing markdown data
    """
    if not data:
        print("No data to summarize")
        return
    
    total_files = len(data)
    total_chars = sum(item['character_count'] for item in data)
    total_words = sum(item['word_count'] for item in data)
    total_lines = sum(item['line_count'] for item in data)
    total_size = sum(item['file_size_bytes'] for item in data)
    
    print("\n" + "="*50)
    print("📊 EXTRACTION SUMMARY")
    print("="*50)
    print(f"📁 Total files processed: {total_files}")
    print(f"📝 Total characters: {total_chars:,}")
    print(f"🔤 Total words: {total_words:,}")
    print(f"📄 Total lines: {total_lines:,}")
    print(f"💾 Total file size: {total_size:,} bytes ({total_size/1024:.1f} KB)")
    print(f"📊 Average file size: {total_size/total_files:.1f} bytes")
    print(f"📊 Average words per file: {total_words/total_files:.1f}")
    print("="*50)

def main():
    parser = argparse.ArgumentParser(
        description="Extract markdown files to JSON or CSV",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python markdown_extractor.py                          # Extract to JSON
    python markdown_extractor.py -f csv                   # Extract to CSV
    python markdown_extractor.py --both                   # Generate both formats
    python markdown_extractor.py -o my_data.json -v       # Custom output with verbose
    python markdown_extractor.py -d /path/to/files        # Custom directory
        """
    )
    
    parser.add_argument(
        "-f", "--format", 
        choices=["json", "csv"], 
        default="json", 
        help="Output format (default: json)"
    )
    parser.add_argument(
        "-o", "--output", 
        help="Output filename (auto-generated if not specified)"
    )
    parser.add_argument(
        "-d", "--directory", 
        default="./all_task_data", 
        help="Directory containing markdown files (default: ./all_task_data)"
    )
    parser.add_argument(
        "--both", 
        action="store_true", 
        help="Generate both JSON and CSV files"
    )
    parser.add_argument(
        "-v", "--verbose", 
        action="store_true", 
        help="Verbose output"
    )
    
    args = parser.parse_args()
    
    # Check if directory exists
    if not os.path.exists(args.directory):
        print(f"❌ Error: Directory '{args.directory}' does not exist")
        sys.exit(1)
    
    print(f"🔍 Searching for markdown files in: {args.directory}")
    
    # Find all markdown files
    md_files = find_markdown_files(args.directory)
    
    if not md_files:
        print(f"❌ No markdown files found in {args.directory}")
        sys.exit(1)
    
    print(f"📁 Found {len(md_files)} markdown files")
    
    if args.verbose:
        print("\nFiles to process:")
        for i, file_path in enumerate(md_files, 1):
            rel_path = os.path.relpath(file_path, args.directory)
            print(f"  {i:3d}. {rel_path}")
    
    # Extract content from all files
    print("\n🔄 Processing files...")
    extracted_data = []
    
    for i, file_path in enumerate(md_files, 1):
        if args.verbose:
            rel_path = os.path.relpath(file_path, args.directory)
            print(f"  Processing ({i}/{len(md_files)}): {rel_path}")
        
        data = extract_markdown_content(file_path, args.directory)
        if data:
            extracted_data.append(data)
    
    if not extracted_data:
        print("❌ No files were successfully processed")
        sys.exit(1)
    
    # Generate output filenames if not specified
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if args.both:
        # Generate both formats
        json_output = args.output or f"markdown_content_{timestamp}.json"
        csv_output = json_output.replace('.json', '.csv') if json_output.endswith('.json') else f"markdown_content_{timestamp}.csv"
        
        save_to_json(extracted_data, json_output, args.verbose)
        save_to_csv(extracted_data, csv_output, args.verbose)
        
        print(f"\n✅ Generated files:")
        print(f"   📄 JSON: {json_output}")
        print(f"   📊 CSV:  {csv_output}")
        
    else:
        # Generate single format
        if args.format == "json":
            output_file = args.output or f"markdown_content_{timestamp}.json"
            save_to_json(extracted_data, output_file, args.verbose)
        else:
            output_file = args.output or f"markdown_content_{timestamp}.csv"
            save_to_csv(extracted_data, output_file, args.verbose)
        
        print(f"\n✅ Generated file: {output_file}")
    
    # Print summary
    print_summary(extracted_data)

if __name__ == "__main__":
    main()
