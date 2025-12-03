"""
Example usage of the Resume Parser

This script demonstrates how to use the ResumeParser class to extract
information from PDF resume files.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from services.resume_parser import ResumeParser, parse_resume


def example_basic_usage(resume_path: str):
    """
    Example 1: Basic usage - parse and get summary
    """
    print("="*60)
    print("Example 1: Basic Usage")
    print("="*60)

    parser = ResumeParser(resume_path)
    parsed_data = parser.parse()

    print(parser.get_summary())


def example_detailed_extraction(resume_path: str):
    """
    Example 2: Detailed extraction of specific information
    """
    print("\n" + "="*60)
    print("Example 2: Detailed Information Extraction")
    print("="*60)

    parser = ResumeParser(resume_path)
    parsed_data = parser.parse()

    # Contact Information
    print("\n📧 Contact Information:")
    contact = parsed_data['contact_info']
    for key, value in contact.items():
        if value:
            print(f"  {key.capitalize()}: {value}")

    # Skills
    print("\n🛠️  Skills:")
    skills = parsed_data['skills']
    if skills:
        for i, skill in enumerate(skills, 1):
            print(f"  {i}. {skill}")
    else:
        print("  No skills detected")

    # Sections
    print("\n📄 Resume Sections:")
    sections = parsed_data['sections']
    for section_name, content in sections.items():
        print(f"\n  [{section_name.upper()}]")
        # Print first 200 characters of each section
        preview = content[:200] + "..." if len(content) > 200 else content
        print(f"  {preview}")


def example_convenience_function(resume_path: str):
    """
    Example 3: Using the convenience function
    """
    print("\n" + "="*60)
    print("Example 3: Using Convenience Function")
    print("="*60)

    # Quick one-liner to parse a resume
    data = parse_resume(resume_path)

    print(f"\n✅ Successfully parsed: {data['file_name']}")
    print(f"📊 Total characters extracted: {len(data['raw_text'])}")
    print(f"📧 Email found: {data['contact_info'].get('email', 'Not found')}")
    print(f"🛠️  Skills found: {len(data['skills'])}")
    print(f"📑 Sections found: {len(data['sections'])}")


def example_custom_text_analysis(resume_path: str):
    """
    Example 4: Custom analysis on extracted text
    """
    print("\n" + "="*60)
    print("Example 4: Custom Text Analysis")
    print("="*60)

    parser = ResumeParser(resume_path)
    text = parser.extract_text()

    # Word count
    word_count = len(text.split())

    # Line count
    line_count = len(text.split('\n'))

    # Average words per line
    avg_words_per_line = word_count / line_count if line_count > 0 else 0

    print(f"\n📝 Text Statistics:")
    print(f"  Total characters: {len(text)}")
    print(f"  Total words: {word_count}")
    print(f"  Total lines: {line_count}")
    print(f"  Average words per line: {avg_words_per_line:.2f}")

    # Check for common keywords
    keywords = ['experience', 'education', 'skills', 'project', 'team', 'lead', 'develop']
    print(f"\n🔍 Keyword Analysis:")
    for keyword in keywords:
        count = text.lower().count(keyword)
        if count > 0:
            print(f"  '{keyword}': {count} occurrences")


def main():
    """
    Main function to run all examples
    """
    if len(sys.argv) < 2:
        print("Resume Parser - Example Usage")
        print("="*60)
        print("\nUsage: python example_usage.py <path_to_resume.pdf>")
        print("\nThis script will demonstrate various ways to use the ResumeParser:")
        print("  1. Basic usage and summary")
        print("  2. Detailed information extraction")
        print("  3. Convenience function")
        print("  4. Custom text analysis")
        print("\nPlease provide a PDF resume file to analyze.")
        sys.exit(1)

    resume_path = sys.argv[1]

    # Check if file exists
    if not Path(resume_path).exists():
        print(f"❌ Error: File not found: {resume_path}")
        sys.exit(1)

    # Check if file is PDF
    if not resume_path.lower().endswith('.pdf'):
        print(f"❌ Error: Only PDF files are supported")
        sys.exit(1)

    print("\n🚀 Starting Resume Parser Examples")
    print(f"📄 Analyzing: {resume_path}\n")

    try:
        # Run all examples
        example_basic_usage(resume_path)
        example_detailed_extraction(resume_path)
        example_convenience_function(resume_path)
        example_custom_text_analysis(resume_path)

        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
