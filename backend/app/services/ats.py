from typing import List, Dict
import re
from collections import Counter

class AdvancedATSAnalyzer:
    def __init__(self):
        # ATS-friendly keywords and phrases
        self.ats_keywords = {
            "action_verbs": [
                "developed", "implemented", "designed", "created", "built", "managed",
                "led", "coordinated", "optimized", "improved", "increased", "reduced",
                "analyzed", "researched", "collaborated", "mentored", "trained"
            ],
            "quantifiers": [
                "increased", "decreased", "improved", "reduced", "achieved", "delivered",
                "managed", "led", "coordinated", "optimized", "streamlined"
            ],
            "technical_indicators": [
                "api", "database", "algorithm", "framework", "library", "tool",
                "platform", "system", "application", "software", "programming"
            ]
        }
        
        # Resume sections to look for
        self.expected_sections = [
            "experience", "education", "skills", "projects", "achievements",
            "certifications", "publications", "awards"
        ]
    
    def analyze_keyword_density(self, text: str) -> Dict:
        """Analyze keyword density and distribution"""
        text_lower = text.lower()
        words = text_lower.split()
        word_count = len(words)
        
        # Count action verbs
        action_verb_count = sum(1 for verb in self.ats_keywords["action_verbs"] 
                              if verb in text_lower)
        
        # Count quantifiers
        quantifier_count = sum(1 for quant in self.ats_keywords["quantifiers"] 
                             if quant in text_lower)
        
        # Count technical indicators
        tech_count = sum(1 for tech in self.ats_keywords["technical_indicators"] 
                        if tech in text_lower)
        
        # Calculate densities
        action_density = (action_verb_count / word_count * 100) if word_count > 0 else 0
        quantifier_density = (quantifier_count / word_count * 100) if word_count > 0 else 0
        tech_density = (tech_count / word_count * 100) if word_count > 0 else 0
        
        return {
            "action_verbs": action_verb_count,
            "quantifiers": quantifier_count,
            "technical_indicators": tech_count,
            "action_density": round(action_density, 2),
            "quantifier_density": round(quantifier_density, 2),
            "tech_density": round(tech_density, 2)
        }
    
    def analyze_sections(self, text: str) -> Dict:
        """Analyze resume sections and structure"""
        text_lower = text.lower()
        
        # Check for common section headers
        section_headers = [
            r"(?:work\s+)?experience", r"education", r"skills?", r"projects?",
            r"achievements?", r"certifications?", r"publications?", r"awards?",
            r"summary", r"objective", r"profile"
        ]
        
        found_sections = []
        for pattern in section_headers:
            if re.search(pattern, text_lower):
                found_sections.append(pattern.replace(r"(?:work\s+)?", "").replace(r"\s+", " "))
        
        # Check for contact information
        has_email = bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text))
        has_phone = bool(re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text))
        has_linkedin = "linkedin" in text_lower
        
        return {
            "sections_found": found_sections,
            "section_count": len(found_sections),
            "has_email": has_email,
            "has_phone": has_phone,
            "has_linkedin": has_linkedin
        }
    
    def analyze_metrics_and_achievements(self, text: str) -> Dict:
        """Analyze presence of quantifiable achievements"""
        # Look for numbers and percentages
        numbers = re.findall(r'\b\d+(?:\.\d+)?%?\b', text)
        percentages = re.findall(r'\b\d+(?:\.\d+)?%\b', text)
        
        # Look for achievement indicators
        achievement_indicators = [
            r"increased by \d+", r"decreased by \d+", r"improved by \d+",
            r"reduced by \d+", r"achieved \d+", r"delivered \d+",
            r"managed \d+", r"led \d+", r"coordinated \d+"
        ]
        
        achievement_count = 0
        for pattern in achievement_indicators:
            achievement_count += len(re.findall(pattern, text.lower()))
        
        return {
            "total_numbers": len(numbers),
            "percentages": len(percentages),
            "achievement_indicators": achievement_count,
            "has_metrics": len(numbers) > 0
        }
    
    def analyze_skills_presentation(self, canonical_mapped: List[dict]) -> Dict:
        """Analyze how skills are presented"""
        if not canonical_mapped:
            return {"skill_count": 0, "skill_diversity": 0, "confidence_avg": 0}
        
        skills = [item['skill'] for item in canonical_mapped]
        confidences = [item.get('score', 0.5) for item in canonical_mapped]
        
        # Categorize skills
        technical_skills = [s for s in skills if s in [
            "Python", "Java", "C++", "JavaScript", "React", "Node.js", "SQL", "AWS", "Docker"
        ]]
        
        return {
            "skill_count": len(skills),
            "unique_skills": len(set(skills)),
            "confidence_avg": round(sum(confidences) / len(confidences), 2),
            "technical_skills": len(technical_skills),
            "skill_diversity": len(set(skills)) / len(skills) if skills else 0
        }

def compute_ats_score(raw_text: str, canonical_mapped: List[dict]) -> dict:
    """Enhanced ATS scoring with comprehensive analysis"""
    analyzer = AdvancedATSAnalyzer()
    
    # Perform all analyses
    keyword_analysis = analyzer.analyze_keyword_density(raw_text)
    section_analysis = analyzer.analyze_sections(raw_text)
    metrics_analysis = analyzer.analyze_metrics_and_achievements(raw_text)
    skills_analysis = analyzer.analyze_skills_presentation(canonical_mapped)
    
    # Calculate scores for each component
    word_count = len(raw_text.split())
    
    # Keyword score (0-25 points)
    keyword_score = min(25, 
        keyword_analysis["action_verbs"] * 2 + 
        keyword_analysis["quantifiers"] * 3 + 
        keyword_analysis["technical_indicators"] * 1
    )
    
    # Section score (0-20 points)
    section_score = min(20, section_analysis["section_count"] * 3)
    if section_analysis["has_email"]:
        section_score += 2
    if section_analysis["has_phone"]:
        section_score += 2
    if section_analysis["has_linkedin"]:
        section_score += 1
    
    # Metrics score (0-20 points)
    metrics_score = min(20, 
        metrics_analysis["total_numbers"] * 2 + 
        metrics_analysis["achievement_indicators"] * 3
    )
    
    # Skills score (0-20 points)
    skills_score = min(20, 
        skills_analysis["skill_count"] * 2 + 
        skills_analysis["technical_skills"] * 3
    )
    
    # Length score (0-15 points)
    if 200 <= word_count <= 1200:
        length_score = 15
    elif word_count < 200:
        length_score = 10
    else:
        length_score = 8
    
    # Calculate total score
    total_score = int(keyword_score + section_score + metrics_score + skills_score + length_score)
    total_score = min(100, total_score)
    
    # Generate suggestions
    suggestions = []
    if keyword_analysis["action_verbs"] < 3:
        suggestions.append("Use more action verbs to describe your achievements (e.g., 'developed', 'implemented', 'led').")
    if section_analysis["section_count"] < 4:
        suggestions.append("Include more standard resume sections (Experience, Education, Skills, Projects).")
    if not metrics_analysis["has_metrics"]:
        suggestions.append("Add quantifiable achievements with specific numbers and percentages.")
    if skills_analysis["skill_count"] < 5:
        suggestions.append("List more technical skills in a dedicated Skills section.")
    if not section_analysis["has_email"]:
        suggestions.append("Include your email address in the contact information.")
    if word_count < 200:
        suggestions.append("Expand your resume with more detailed descriptions of your experience.")
    elif word_count > 1200:
        suggestions.append("Consider condensing your resume to focus on the most relevant information.")
    
    return {
        "score": total_score,
        "breakdown": {
            "keyword_score": round(keyword_score, 1),
            "section_score": round(section_score, 1),
            "metrics_score": round(metrics_score, 1),
            "skills_score": round(skills_score, 1),
            "length_score": round(length_score, 1),
            "word_count": word_count
        },
        "analysis": {
            "keyword_analysis": keyword_analysis,
            "section_analysis": section_analysis,
            "metrics_analysis": metrics_analysis,
            "skills_analysis": skills_analysis
        },
        "suggestions": suggestions
    }