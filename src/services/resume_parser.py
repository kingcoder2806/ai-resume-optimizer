"""
Resume Parser - Extract and parse resume content from PDF files
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Any
import pdfplumber
import PyPDF2


class ResumeParser:
    """
    A simple resume parser that extracts text and structured data from PDF files.

    Features:
    - Extract text from PDF files
    - Parse contact information (email, phone, name)
    - Extract resume sections (experience, education, skills)
    - Handle various resume formats
    """

    def __init__(self, file_path: str):
        """
        Initialize the resume parser with a file path.

        Args:
            file_path: Path to the PDF resume file
        """
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"Resume file not found: {file_path}")
        if self.file_path.suffix.lower() != '.pdf':
            raise ValueError(f"Only PDF files are supported. Got: {self.file_path.suffix}")

        self.raw_text = ""
        self.parsed_data = {}

    def extract_text(self) -> str:
        """
        Extract raw text from the PDF file.
        Uses pdfplumber as primary method, falls back to PyPDF2 if needed.

        Returns:
            Extracted text from the PDF
        """
        try:
            # Primary method: pdfplumber (better text extraction)
            with pdfplumber.open(self.file_path) as pdf:
                text_parts = []
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                self.raw_text = "\n".join(text_parts)
        except Exception as e:
            print(f"pdfplumber failed: {e}. Trying PyPDF2...")
            # Fallback method: PyPDF2
            try:
                with open(self.file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text_parts = []
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_parts.append(page_text)
                    self.raw_text = "\n".join(text_parts)
            except Exception as e2:
                raise Exception(f"Failed to extract text from PDF: {e2}")

        return self.raw_text

    def extract_contact_info(self, text: Optional[str] = None) -> Dict[str, Optional[str]]:
        """
        Extract contact information from resume text.

        Args:
            text: Resume text (uses self.raw_text if not provided)

        Returns:
            Dictionary containing email, phone, and name
        """
        if text is None:
            text = self.raw_text if self.raw_text else self.extract_text()

        contact_info = {
            'email': None,
            'phone': None,
            'name': None,
            'linkedin': None
        }

        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact_info['email'] = email_match.group()

        # Extract phone number (various formats)
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # +1-234-567-8900
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # (234) 567-8900
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'  # 234-567-8900
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                contact_info['phone'] = phone_match.group()
                break

        # Extract name (usually first line or before contact info)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            # Name is typically 2-4 words, capitalized, no special chars
            if line and len(line.split()) <= 4 and re.match(r'^[A-Z][a-z]+(\s[A-Z][a-z]+)*$', line):
                contact_info['name'] = line
                break

        # Extract LinkedIn
        linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+'
        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            contact_info['linkedin'] = linkedin_match.group()

        return contact_info

    def extract_sections(self, text: Optional[str] = None) -> Dict[str, str]:
        """
        Extract major sections from the resume.

        Args:
            text: Resume text (uses self.raw_text if not provided)

        Returns:
            Dictionary with section names as keys and content as values
        """
        if text is None:
            text = self.raw_text if self.raw_text else self.extract_text()

        sections = {}

        # Common section headers
        section_headers = {
            'experience': r'(?:work\s+)?experience|employment\s+history|professional\s+experience',
            'education': r'education|academic\s+background|qualifications',
            'skills': r'skills|technical\s+skills|competencies|expertise',
            'summary': r'summary|professional\s+summary|profile|objective|about\s+me',
            'projects': r'projects|personal\s+projects|portfolio',
            'certifications': r'certifications?|licenses?|credentials',
        }

        # Find section positions
        section_positions = []
        for section_name, pattern in section_headers.items():
            matches = list(re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE))
            for match in matches:
                section_positions.append({
                    'name': section_name,
                    'start': match.start(),
                    'header_text': match.group()
                })

        # Sort by position in document
        section_positions.sort(key=lambda x: x['start'])

        # Extract content between sections
        for i, section in enumerate(section_positions):
            start = section['start']
            end = section_positions[i + 1]['start'] if i + 1 < len(section_positions) else len(text)

            # Get content (skip the header line itself)
            content = text[start:end]
            # Remove the header from content
            content_lines = content.split('\n')[1:]  # Skip first line (header)
            sections[section['name']] = '\n'.join(content_lines).strip()

        return sections

    def extract_skills(self, text: Optional[str] = None) -> List[str]:
        """
        Extract skills from the resume.

        Args:
            text: Resume text (uses self.raw_text if not provided)

        Returns:
            List of identified skills
        """
        if text is None:
            text = self.raw_text if self.raw_text else self.extract_text()

        sections = self.extract_sections(text)
        skills_text = sections.get('skills', '')

        if not skills_text:
            # Try to find skills elsewhere in the document
            skills_text = text

        skills = []

        # Common programming languages and technologies
        tech_keywords = [
            'python', 'java', 'javascript', 'typescript', 'c\\+\\+', 'c#', 'ruby', 'php',
            'go', 'rust', 'swift', 'kotlin', 'scala', 'r\\b',
            'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'fastapi',
            'spring', 'rails', '.net',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'machine learning', 'deep learning', 'nlp', 'computer vision',
            'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
            'html', 'css', 'sass', 'tailwind',
            'rest', 'graphql', 'api', 'microservices',
            'agile', 'scrum', 'ci/cd', 'devops'
        ]

        for keyword in tech_keywords:
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, skills_text, re.IGNORECASE):
                # Add the keyword as it appears in the text (preserve case)
                match = re.search(pattern, skills_text, re.IGNORECASE)
                if match:
                    skills.append(match.group())

        return list(set(skills))  # Remove duplicates

    def parse(self) -> Dict[str, Any]:
        """
        Parse the entire resume and return structured data.

        Returns:
            Dictionary containing all parsed resume information
        """
        # Extract text first
        self.extract_text()

        # Parse all components
        self.parsed_data = {
            'raw_text': self.raw_text,
            'contact_info': self.extract_contact_info(),
            'sections': self.extract_sections(),
            'skills': self.extract_skills(),
            'file_path': str(self.file_path),
            'file_name': self.file_path.name
        }

        return self.parsed_data

    def get_summary(self) -> str:
        """
        Get a summary of the parsed resume.

        Returns:
            Formatted summary string
        """
        if not self.parsed_data:
            self.parse()

        summary_parts = [
            f"Resume: {self.parsed_data['file_name']}",
            f"\nContact Information:",
            f"  Name: {self.parsed_data['contact_info'].get('name', 'Not found')}",
            f"  Email: {self.parsed_data['contact_info'].get('email', 'Not found')}",
            f"  Phone: {self.parsed_data['contact_info'].get('phone', 'Not found')}",
            f"\nSections Found: {', '.join(self.parsed_data['sections'].keys())}",
            f"\nSkills Identified ({len(self.parsed_data['skills'])}): {', '.join(self.parsed_data['skills'][:10])}",
        ]

        if len(self.parsed_data['skills']) > 10:
            summary_parts.append(f"  ... and {len(self.parsed_data['skills']) - 10} more")

        return '\n'.join(summary_parts)


def parse_resume(file_path: str) -> Dict[str, Any]:
    """
    Convenience function to parse a resume file.

    Args:
        file_path: Path to the PDF resume file

    Returns:
        Dictionary containing parsed resume data
    """
    parser = ResumeParser(file_path)
    return parser.parse()


if __name__ == "__main__":
    # Example usage
    import sys

    if len(sys.argv) < 2:
        print("Usage: python resume_parser.py <path_to_resume.pdf>")
        sys.exit(1)

    resume_path = sys.argv[1]

    try:
        parser = ResumeParser(resume_path)
        data = parser.parse()
        print(parser.get_summary())
        print("\n" + "="*50)
        print("Full parsed data available in 'data' variable")

    except Exception as e:
        print(f"Error parsing resume: {e}")
        sys.exit(1)
