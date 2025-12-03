#!/usr/bin/env python3
"""
AI Resume Optimizer

This script provides functionality to parse PDF resumes, analyze skills gaps
against job descriptions, and provide recommendations for improvement.
"""

import logging
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import Counter
import PyPDF2


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ResumeOptimizer:
    """Main class for resume optimization operations."""

    # Common technical skills keywords (expandable)
    TECHNICAL_SKILLS = {
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust',
        'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'express',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins',
        'sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
        'git', 'agile', 'scrum', 'ci/cd', 'rest', 'graphql', 'microservices',
        'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
        'data analysis', 'pandas', 'numpy', 'jupyter', 'tableau', 'power bi'
    }

    # Soft skills keywords
    SOFT_SKILLS = {
        'leadership', 'communication', 'teamwork', 'problem-solving', 'analytical',
        'critical thinking', 'creativity', 'adaptability', 'collaboration',
        'time management', 'project management', 'mentoring', 'presentation'
    }

    def __init__(self):
        """Initialize the ResumeOptimizer."""
        logger.info("Initializing ResumeOptimizer")

    def parse_pdf_resume(self, pdf_path: str) -> str:
        """
        Parse a PDF resume and extract text content.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            Extracted text from the PDF

        Raises:
            FileNotFoundError: If the PDF file doesn't exist
            ValueError: If the file is not a valid PDF
            Exception: For other PDF parsing errors
        """
        logger.info(f"Parsing PDF resume: {pdf_path}")

        pdf_file = Path(pdf_path)

        # Validate file exists
        if not pdf_file.exists():
            logger.error(f"File not found: {pdf_path}")
            raise FileNotFoundError(f"Resume file not found: {pdf_path}")

        # Validate file extension
        if pdf_file.suffix.lower() != '.pdf':
            logger.error(f"Invalid file type: {pdf_file.suffix}")
            raise ValueError(f"File must be a PDF. Got: {pdf_file.suffix}")

        try:
            text_content = []

            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                # Check if PDF is encrypted
                if pdf_reader.is_encrypted:
                    logger.warning("PDF is encrypted, attempting to decrypt")
                    try:
                        pdf_reader.decrypt('')
                    except Exception as e:
                        logger.error(f"Failed to decrypt PDF: {e}")
                        raise ValueError("Cannot process encrypted PDF")

                num_pages = len(pdf_reader.pages)
                logger.info(f"Processing {num_pages} pages")

                # Extract text from each page
                for page_num in range(num_pages):
                    try:
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num + 1}: {e}")
                        continue

                if not text_content:
                    logger.error("No text content extracted from PDF")
                    raise ValueError("Unable to extract text from PDF")

                full_text = '\n'.join(text_content)
                logger.info(f"Successfully extracted {len(full_text)} characters")
                return full_text

        except PyPDF2.errors.PdfReadError as e:
            logger.error(f"Invalid or corrupted PDF: {e}")
            raise ValueError(f"Invalid PDF file: {e}")
        except Exception as e:
            logger.error(f"Unexpected error parsing PDF: {e}")
            raise

    def extract_skills(self, text: str) -> Dict[str, Set[str]]:
        """
        Extract technical and soft skills from text.

        Args:
            text: Text content to analyze

        Returns:
            Dictionary with 'technical' and 'soft' skill sets
        """
        logger.info("Extracting skills from text")

        # Normalize text
        text_lower = text.lower()

        # Extract technical skills
        technical_found = set()
        for skill in self.TECHNICAL_SKILLS:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                technical_found.add(skill)

        # Extract soft skills
        soft_found = set()
        for skill in self.SOFT_SKILLS:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                soft_found.add(skill)

        logger.info(f"Found {len(technical_found)} technical skills and {len(soft_found)} soft skills")

        return {
            'technical': technical_found,
            'soft': soft_found
        }

    def analyze_skills_gap(
        self,
        resume_text: str,
        job_description: str
    ) -> Dict[str, any]:
        """
        Analyze skills gap between resume and job description.

        Args:
            resume_text: Text content from resume
            job_description: Job description text

        Returns:
            Dictionary containing analysis results with missing and matching skills
        """
        logger.info("Analyzing skills gap")

        try:
            # Extract skills from both texts
            resume_skills = self.extract_skills(resume_text)
            job_skills = self.extract_skills(job_description)

            # Calculate gaps
            technical_gap = job_skills['technical'] - resume_skills['technical']
            soft_gap = job_skills['soft'] - resume_skills['soft']

            # Calculate matches
            technical_match = resume_skills['technical'] & job_skills['technical']
            soft_match = resume_skills['soft'] & job_skills['soft']

            # Calculate match percentages
            total_job_skills = len(job_skills['technical']) + len(job_skills['soft'])
            total_matches = len(technical_match) + len(soft_match)

            match_percentage = (total_matches / total_job_skills * 100) if total_job_skills > 0 else 0

            analysis = {
                'resume_skills': resume_skills,
                'job_skills': job_skills,
                'missing_technical': technical_gap,
                'missing_soft': soft_gap,
                'matching_technical': technical_match,
                'matching_soft': soft_match,
                'match_percentage': round(match_percentage, 2),
                'total_job_requirements': total_job_skills,
                'total_matches': total_matches
            }

            logger.info(f"Skills match: {match_percentage:.2f}%")
            return analysis

        except Exception as e:
            logger.error(f"Error analyzing skills gap: {e}")
            raise

    def generate_recommendations(
        self,
        skills_analysis: Dict[str, any]
    ) -> List[str]:
        """
        Generate recommendations based on skills gap analysis.

        Args:
            skills_analysis: Results from analyze_skills_gap()

        Returns:
            List of recommendation strings
        """
        logger.info("Generating recommendations")

        recommendations = []

        try:
            match_percentage = skills_analysis['match_percentage']
            missing_technical = skills_analysis['missing_technical']
            missing_soft = skills_analysis['missing_soft']
            matching_technical = skills_analysis['matching_technical']
            matching_soft = skills_analysis['matching_soft']

            # Overall assessment
            if match_percentage >= 80:
                recommendations.append(
                    f"✓ Excellent match! Your resume aligns {match_percentage}% with the job requirements."
                )
            elif match_percentage >= 60:
                recommendations.append(
                    f"✓ Good match at {match_percentage}%. Consider adding missing skills to strengthen your application."
                )
            elif match_percentage >= 40:
                recommendations.append(
                    f"⚠ Moderate match at {match_percentage}%. You may need to upskill in several areas."
                )
            else:
                recommendations.append(
                    f"⚠ Low match at {match_percentage}%. This role may require significant additional skills."
                )

            # Technical skills recommendations
            if missing_technical:
                recommendations.append("\n📋 Missing Technical Skills:")
                for skill in sorted(missing_technical):
                    recommendations.append(f"  - Add '{skill}' to your resume if you have experience with it")
                    recommendations.append(f"  - Consider taking online courses or certifications in '{skill}'")

            # Soft skills recommendations
            if missing_soft:
                recommendations.append("\n💡 Missing Soft Skills:")
                for skill in sorted(missing_soft):
                    recommendations.append(f"  - Highlight examples of '{skill}' in your experience section")
                    recommendations.append(f"  - Use action verbs that demonstrate '{skill}'")

            # Strengths to emphasize
            if matching_technical or matching_soft:
                recommendations.append("\n✨ Strengths to Emphasize:")
                if matching_technical:
                    recommendations.append(f"  - Technical: {', '.join(sorted(list(matching_technical)[:5]))}")
                if matching_soft:
                    recommendations.append(f"  - Soft Skills: {', '.join(sorted(list(matching_soft)[:5]))}")

            # General recommendations
            recommendations.append("\n📝 General Resume Tips:")
            recommendations.append("  - Use keywords from the job description naturally throughout your resume")
            recommendations.append("  - Quantify achievements with metrics and numbers where possible")
            recommendations.append("  - Tailor your resume summary to highlight relevant skills for this role")
            recommendations.append("  - Include specific projects or accomplishments that demonstrate required skills")

            # Priority recommendations
            if missing_technical:
                top_missing = list(missing_technical)[:3]
                recommendations.append(f"\n🎯 Top Priority Skills to Develop: {', '.join(top_missing)}")

            logger.info(f"Generated {len(recommendations)} recommendations")
            return recommendations

        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            raise


def main():
    """
    Main function demonstrating the usage of ResumeOptimizer.
    """
    print("=" * 60)
    print("AI Resume Optimizer")
    print("=" * 60)

    try:
        # Initialize optimizer
        optimizer = ResumeOptimizer()

        # Example 1: Parse a PDF resume (demonstration with error handling)
        print("\n1. PDF Parsing Demo")
        print("-" * 60)

        # For demonstration, we'll use a sample path
        # In real usage, replace with actual PDF path
        sample_pdf_path = "sample_resume.pdf"

        try:
            resume_text = optimizer.parse_pdf_resume(sample_pdf_path)
            print(f"✓ Successfully parsed resume ({len(resume_text)} characters)")
            print(f"Preview: {resume_text[:200]}...")
        except FileNotFoundError:
            print(f"⚠ Sample file '{sample_pdf_path}' not found (expected for demo)")
            # Using sample text for demonstration
            resume_text = """
            John Doe
            Software Engineer

            Experience:
            Senior Software Engineer at TechCorp (2020-Present)
            - Developed microservices using Python and Django
            - Implemented CI/CD pipelines with Jenkins
            - Led team of 5 developers using Agile methodologies
            - Worked with AWS, Docker, and PostgreSQL

            Skills: Python, JavaScript, React, Django, AWS, Docker, PostgreSQL, Git,
            Agile, Leadership, Problem-solving, Communication
            """
            print("✓ Using sample resume text for demonstration")

        # Example 2: Sample job description
        print("\n2. Job Description")
        print("-" * 60)

        job_description = """
        We are seeking a Senior Full Stack Engineer with strong experience in:

        Required Skills:
        - Python, JavaScript, TypeScript
        - React, Node.js, Django
        - AWS, Docker, Kubernetes
        - PostgreSQL, MongoDB
        - CI/CD, Git, Agile

        Desired Skills:
        - Machine Learning, TensorFlow
        - GraphQL, REST APIs
        - Leadership, Mentoring
        - Problem-solving, Communication, Teamwork
        """
        print("✓ Job description loaded")

        # Example 3: Skills gap analysis
        print("\n3. Skills Gap Analysis")
        print("-" * 60)

        analysis = optimizer.analyze_skills_gap(resume_text, job_description)

        print(f"Match Percentage: {analysis['match_percentage']}%")
        print(f"Total Job Requirements: {analysis['total_job_requirements']}")
        print(f"Skills Matched: {analysis['total_matches']}")

        print(f"\nMatching Technical Skills ({len(analysis['matching_technical'])}):")
        for skill in sorted(analysis['matching_technical']):
            print(f"  ✓ {skill}")

        print(f"\nMissing Technical Skills ({len(analysis['missing_technical'])}):")
        for skill in sorted(analysis['missing_technical']):
            print(f"  ✗ {skill}")

        print(f"\nMatching Soft Skills ({len(analysis['matching_soft'])}):")
        for skill in sorted(analysis['matching_soft']):
            print(f"  ✓ {skill}")

        print(f"\nMissing Soft Skills ({len(analysis['missing_soft'])}):")
        for skill in sorted(analysis['missing_soft']):
            print(f"  ✗ {skill}")

        # Example 4: Generate recommendations
        print("\n4. Recommendations")
        print("-" * 60)

        recommendations = optimizer.generate_recommendations(analysis)

        for recommendation in recommendations:
            print(recommendation)

        print("\n" + "=" * 60)
        print("Analysis Complete!")
        print("=" * 60)

        return 0

    except Exception as e:
        logger.error(f"Error in main execution: {e}")
        print(f"\n❌ Error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
