# AI Resume Optimizer - Resume Parser

A simple yet powerful Python-based resume parser that extracts structured information from PDF resume files.

## Features

- 📄 **PDF Text Extraction**: Supports multiple extraction methods (pdfplumber + PyPDF2 fallback)
- 📧 **Contact Information Extraction**: Automatically detects email, phone, name, and LinkedIn
- 📑 **Section Detection**: Identifies and extracts major resume sections (Experience, Education, Skills, etc.)
- 🛠️ **Skills Identification**: Recognizes technical skills and programming languages
- 🎯 **Easy to Use**: Simple API with both class-based and functional interfaces

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd ai-resume-optimizer
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from src.services.resume_parser import ResumeParser

# Create parser instance
parser = ResumeParser('path/to/resume.pdf')

# Parse the resume
data = parser.parse()

# Print summary
print(parser.get_summary())
```

### Using the Convenience Function

```python
from src.services.resume_parser import parse_resume

# One-liner to parse a resume
data = parse_resume('path/to/resume.pdf')

print(f"Email: {data['contact_info']['email']}")
print(f"Skills: {', '.join(data['skills'])}")
```

### Running from Command Line

```bash
# Direct execution
python src/services/resume_parser.py path/to/resume.pdf

# Run examples
python example_usage.py path/to/resume.pdf
```

## API Reference

### ResumeParser Class

#### `__init__(file_path: str)`
Initialize the parser with a PDF file path.

#### `extract_text() -> str`
Extract raw text from the PDF file.

```python
parser = ResumeParser('resume.pdf')
text = parser.extract_text()
```

#### `extract_contact_info(text: Optional[str] = None) -> Dict`
Extract contact information including email, phone, name, and LinkedIn.

```python
contact = parser.extract_contact_info()
# Returns: {'email': '...', 'phone': '...', 'name': '...', 'linkedin': '...'}
```

#### `extract_sections(text: Optional[str] = None) -> Dict`
Extract major sections from the resume.

```python
sections = parser.extract_sections()
# Returns: {'experience': '...', 'education': '...', 'skills': '...', ...}
```

#### `extract_skills(text: Optional[str] = None) -> List[str]`
Identify technical skills and programming languages.

```python
skills = parser.extract_skills()
# Returns: ['Python', 'JavaScript', 'React', 'AWS', ...]
```

#### `parse() -> Dict`
Parse the entire resume and return all structured data.

```python
data = parser.parse()
# Returns dictionary with all extracted information
```

#### `get_summary() -> str`
Get a formatted summary of the parsed resume.

```python
summary = parser.get_summary()
print(summary)
```

## Output Structure

The `parse()` method returns a dictionary with the following structure:

```python
{
    'raw_text': str,              # Full extracted text
    'contact_info': {
        'email': str,             # Email address
        'phone': str,             # Phone number
        'name': str,              # Full name
        'linkedin': str           # LinkedIn profile URL
    },
    'sections': {
        'experience': str,        # Work experience section
        'education': str,         # Education section
        'skills': str,            # Skills section
        'summary': str,           # Professional summary
        'projects': str,          # Projects section
        'certifications': str     # Certifications section
    },
    'skills': List[str],          # List of identified skills
    'file_path': str,             # Original file path
    'file_name': str              # File name
}
```

## Examples

### Example 1: Extract Only Contact Information

```python
from src.services.resume_parser import ResumeParser

parser = ResumeParser('resume.pdf')
parser.extract_text()
contact = parser.extract_contact_info()

print(f"Name: {contact['name']}")
print(f"Email: {contact['email']}")
print(f"Phone: {contact['phone']}")
```

### Example 2: Get Specific Section

```python
parser = ResumeParser('resume.pdf')
sections = parser.extract_sections()

# Get only the experience section
experience = sections.get('experience', 'Not found')
print(experience)
```

### Example 3: Analyze Skills

```python
parser = ResumeParser('resume.pdf')
skills = parser.extract_skills()

print(f"Total skills found: {len(skills)}")
print(f"Skills: {', '.join(skills)}")
```

### Example 4: Full Analysis

```python
parser = ResumeParser('resume.pdf')
data = parser.parse()

# Analyze the resume
print(f"Candidate: {data['contact_info']['name']}")
print(f"Email: {data['contact_info']['email']}")
print(f"\nSections present:")
for section in data['sections'].keys():
    print(f"  - {section.capitalize()}")

print(f"\nKey skills:")
for skill in data['skills'][:10]:
    print(f"  - {skill}")
```

## Supported Resume Sections

The parser automatically detects the following sections:

- **Experience** / Work Experience / Employment History
- **Education** / Academic Background
- **Skills** / Technical Skills / Competencies
- **Summary** / Professional Summary / Profile / Objective
- **Projects** / Personal Projects / Portfolio
- **Certifications** / Licenses / Credentials

## Detected Skills

The parser can identify common technologies including:

- **Programming Languages**: Python, Java, JavaScript, TypeScript, C++, Go, etc.
- **Frameworks**: React, Angular, Vue, Django, Flask, FastAPI, Spring, etc.
- **Databases**: SQL, MySQL, PostgreSQL, MongoDB, Redis, Elasticsearch
- **Cloud & DevOps**: AWS, Azure, GCP, Docker, Kubernetes, Jenkins, Git
- **AI/ML**: Machine Learning, TensorFlow, PyTorch, scikit-learn, NLP
- **Web Technologies**: HTML, CSS, REST, GraphQL, Microservices

## Error Handling

The parser includes robust error handling:

```python
try:
    parser = ResumeParser('resume.pdf')
    data = parser.parse()
except FileNotFoundError:
    print("Resume file not found")
except ValueError:
    print("Invalid file format (only PDF supported)")
except Exception as e:
    print(f"Error parsing resume: {e}")
```

## Testing

Run the example script to test the parser:

```bash
python example_usage.py path/to/resume.pdf
```

This will run four different examples showing various uses of the parser.

## Limitations

- Currently only supports PDF files
- Text extraction quality depends on PDF structure
- Some complex PDF layouts may not parse perfectly
- Skills detection is based on predefined keywords

## Future Enhancements

- [ ] Support for DOCX files
- [ ] Machine learning-based section detection
- [ ] More advanced NLP for better information extraction
- [ ] Support for multiple languages
- [ ] Resume quality scoring
- [ ] ATS compatibility analysis

## Project Structure

```
ai-resume-optimizer/
├── src/
│   ├── services/
│   │   └── resume_parser.py    # Main parser module
│   ├── models/                  # (Future) Data models
│   ├── utils/                   # (Future) Helper functions
│   └── config/                  # (Future) Configuration
├── tests/                       # (Future) Test files
├── example_usage.py             # Example usage script
├── requirements.txt             # Python dependencies
├── README.md                    # This file
└── SETUP_GUIDE.md              # Complete setup guide
```

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

[Add your license here]

## Support

For questions or issues, please open an issue on GitHub.

---

**Happy Resume Parsing! 🚀**
