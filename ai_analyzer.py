import os
import json
from openai import OpenAI
from typing import Optional, Dict, Any

class AIAnalyzer:
    """AI-powered content analysis using OpenAI"""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Warning: OPENAI_API_KEY not found in environment variables")
            self.client = None
        else:
            self.client = OpenAI(api_key=api_key)
    
    def analyze_company_profile(self, content: str) -> Optional[Dict[str, Any]]:
        """
        Analyze company content to determine IT procurement relevance
        """
        if not self.client:
            return None
        
        try:
            prompt = f"""
            Analyze the following company content and determine:
            1. Is this company likely to buy IT hardware or cloud services?
            2. Is this company an IT service provider?
            3. Does this company have procurement roles/departments?
            4. What specific IT products or services are mentioned?
            5. Overall relevance score (0-1) for IT procurement opportunities

            Respond with JSON in this exact format:
            {{
                "buys_it_services": boolean,
                "sells_it_services": boolean,
                "has_procurement": boolean,
                "it_products_mentioned": [list of strings],
                "procurement_roles": [list of strings],
                "relevance_score": number between 0 and 1,
                "summary": "brief explanation"
            }}

            Content to analyze:
            {content[:4000]}  # Limit content to avoid token limits
            """
            
            # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
            # do not change this unless explicitly requested by the user
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert at analyzing business content for IT procurement opportunities. Respond only with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=1000,
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            if content:
                result = json.loads(content)
                return result
            return None
            
        except Exception as e:
            print(f"AI analysis error: {str(e)}")
            return None
    
    def classify_procurement_contact(self, contact_info: str) -> Optional[Dict[str, Any]]:
        """
        Classify if a contact is procurement-related
        """
        if not self.client:
            return None
        
        try:
            prompt = f"""
            Analyze this contact information and determine if this person is involved in IT procurement:

            Contact Info: {contact_info}

            Respond with JSON:
            {{
                "is_procurement_contact": boolean,
                "seniority_level": "entry/manager/director/vp/executive",
                "departments": [list of departments],
                "confidence": number between 0 and 1,
                "reasoning": "brief explanation"
            }}
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at identifying procurement professionals. Respond only with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=500,
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            if content:
                result = json.loads(content)
                return result
            return None
            
        except Exception as e:
            print(f"Contact classification error: {str(e)}")
            return None
    
    def extract_company_insights(self, content: str) -> Optional[str]:
        """
        Extract key insights about a company for procurement purposes
        """
        if not self.client:
            return None
        
        try:
            prompt = f"""
            Extract key insights about this company that would be relevant for IT procurement opportunities:
            - Company size and scale
            - IT infrastructure needs
            - Technology stack mentioned
            - Budget indicators
            - Decision makers
            - Pain points or challenges
            - Growth indicators

            Content: {content[:3000]}

            Provide a concise summary of procurement-relevant insights.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a business intelligence analyst focused on IT procurement opportunities."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Insights extraction error: {str(e)}")
            return None
