import re
import spacy
from typing import Dict, List, Optional, Any
from .extractors import ResumeExtractor

class ResumeParser:
    def __init__(self):
        try:
            # Load spaCy model
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        self.extractor = ResumeExtractor()
        
        # Common skills list (can be expanded)
        self.skill_keywords = {
            'Programming Languages': ['python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'php', 'typescript'],
            'Web Technologies': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'rest api', 'graphql', 'docker', 'kubernetes'],
            'Data Science': ['machine learning', 'deep learning', 'nlp', 'computer vision', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'r', 'sql', 'tableau'],
            'Cloud & DevOps': ['aws', 'azure', 'gcp', 'linux', 'jenkins', 'git', 'ci/cd', 'terraform', 'ansible', 'shell scripting'],
            'Soft Skills': ['leadership', 'communication', 'teamwork', 'problem solving', 'project management', 'agile', 'scrum']
        }
        
        # Common degree keywords
        self.degree_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'b.sc', 'm.sc', 'b.a', 'm.a', 
            'b.com', 'm.com', 'b.tech', 'm.tech', 'b.e', 'm.e', 'b.b.a', 'm.b.a',
            'associate', 'diploma', 'certification'
        ]
    
    def extract_skills(self, text: str) -> List[Dict[str, str]]:
        """Extract skills from text"""
        skills = []
        text_lower = text.lower()
        
        for category, skill_list in self.skill_keywords.items():
            for skill in skill_list:
                if skill.lower() in text_lower:
                    skills.append({
                        'skill_name': skill.title(),
                        'skill_level': 'Intermediate'  # Default, can be enhanced
                    })
        
        # Remove duplicates
        seen = set()
        unique_skills = []
        for skill in skills:
            if skill['skill_name'].lower() not in seen:
                seen.add(skill['skill_name'].lower())
                unique_skills.append(skill)
        
        return unique_skills
    
    def extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information"""
        education_entries = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in self.degree_keywords):
                # Try to extract institution, degree, and dates
                education = {
                    'institution': '',
                    'degree': '',
                    'field_of_study': '',
                    'start_date': '',
                    'end_date': '',
                    'gpa': ''
                }
                
                # Extract degree
                for keyword in self.degree_keywords:
                    if keyword in line_lower:
                        education['degree'] = line.strip()
                        break
                
                # Check next few lines for institution
                for j in range(i+1, min(i+5, len(lines))):
                    if lines[j].strip() and not any(keyword in lines[j].lower() for keyword in ['date', 'gpa']):
                        education['institution'] = lines[j].strip()
                        break
                
                # Extract dates
                date_pattern = r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b'
                dates = re.findall(date_pattern, text)
                if dates and len(dates) >= 2:
                    education['start_date'] = dates[0]
                    education['end_date'] = dates[1]
                
                education_entries.append(education)
        
        return education_entries[:3]  # Limit to 3 education entries
    
    def extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience"""
        experience_entries = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            # Look for job title indicators
            if any(keyword in line_lower for keyword in ['experience', 'work', 'employment']):
                # Look for company and title in following lines
                for j in range(i+1, min(i+10, len(lines))):
                    current_line = lines[j].strip()
                    if current_line and not any(keyword in current_line.lower() for keyword in ['skills', 'education', 'contact']):
                        # Try to extract company and title
                        parts = current_line.split('|')
                        if len(parts) >= 2:
                            experience = {
                                'company': parts[1].strip(),
                                'title': parts[0].strip(),
                                'start_date': '',
                                'end_date': '',
                                'description': '',
                                'location': ''
                            }
                        else:
                            experience = {
                                'company': current_line,
                                'title': '',
                                'start_date': '',
                                'end_date': '',
                                'description': '',
                                'location': ''
                            }
                        
                        # Extract dates from the text
                        date_pattern = r'\d{4}\s*[-–—]\s*\d{4}|\d{4}\s*[-–—]\s*Present|\d{4}'
                        dates = re.findall(date_pattern, text)
                        if dates:
                            experience['start_date'] = dates[0]
                            experience['end_date'] = dates[-1] if len(dates) > 1 else dates[0]
                        
                        experience_entries.append(experience)
                        break
        
        return experience_entries[:3]  # Limit to 3 experience entries
    
    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        """Parse a resume file and extract all information"""
        # Extract text from file
        text = self.extractor.extract_text(file_path)
        
        if not text:
            return {'error': 'Could not extract text from file'}
        
        # Extract basic information
        name = self.extractor.extract_name(text)
        email = self.extractor.extract_email(text)
        phone = self.extractor.extract_phone(text)
        
        # Extract detailed information
        skills = self.extract_skills(text)
        education = self.extract_education(text)
        experience = self.extract_experience(text)
        
        # Extract summary (first few sentences)
        sentences = text.split('.')
        summary = '. '.join(sentences[:3]) if sentences else ''
        
        return {
            'name': name or 'Unknown',
            'email': email or '',
            'phone': phone or '',
            'address': '',  # Could be enhanced to extract address
            'summary': summary,
            'skills': skills,
            'education': education,
            'experience': experience
        }