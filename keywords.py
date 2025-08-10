import re
from typing import Dict, List, Set

class KeywordMatcher:
    """Comprehensive keyword matching for IT procurement analysis"""
    
    def __init__(self):
        self.hardware_keywords = {
            # Storage
            'storage': ['hdd', 'ssd', 'nvme', 'storage', 'disk', 'drive', 'wd elements', 'seagate', 
                       'western digital', 'samsung ssd', 'raid', 'nas', 'san', 'backup storage'],
            
            # Computing Hardware
            'computing': ['dell', 'hp', 'lenovo', 'intel', 'amd', 'cpu', 'processor', 'server', 
                         'workstation', 'desktop', 'laptop', 'pc', 'hardware', 'memory', 'ram', 'gpu'],
            
            # Networking
            'networking': ['cisco', 'juniper', 'switch', 'router', 'firewall', 'network', 'wifi', 
                          'ethernet', 'bandwidth', 'vpn', 'security appliance', 'load balancer'],
            
            # Data Center
            'datacenter': ['data center', 'colocation', 'rack', 'ups', 'power', 'cooling', 
                          'infrastructure', 'facility', 'hosting', 'colo']
        }
        
        self.cloud_keywords = {
            # Cloud Providers
            'providers': ['aws', 'amazon web services', 'microsoft azure', 'google cloud', 'gcp', 
                         'alibaba cloud', 'oracle cloud', 'ibm cloud', 'digital ocean'],
            
            # Cloud Services
            'services': ['cloud computing', 'saas', 'paas', 'iaas', 'cloud storage', 'cloud backup',
                        'cloud security', 'hybrid cloud', 'multi-cloud', 'serverless', 'containers',
                        'kubernetes', 'docker'],
            
            # Cloud Technologies
            'technologies': ['ec2', 's3', 'lambda', 'cloudformation', 'terraform', 'ansible',
                           'devops', 'ci/cd', 'microservices', 'api gateway', 'cdn']
        }
        
        self.procurement_keywords = {
            # Roles
            'roles': ['procurement', 'purchasing', 'sourcing', 'vendor management', 'supplier', 
                     'procurement manager', 'procurement analyst', 'procurement director', 
                     'procurement coordinator', 'procurement specialist', 'buyer', 'purchasing manager'],
            
            # Departments
            'departments': ['procurement', 'purchasing', 'sourcing', 'vendor management', 
                           'supply chain', 'finance', 'operations', 'it procurement'],
            
            # Activities
            'activities': ['rfp', 'rfq', 'tender', 'bid', 'contract', 'vendor selection', 
                          'supplier evaluation', 'cost savings', 'negotiations']
        }
        
        self.it_service_keywords = {
            # Service Types
            'services': ['it services', 'managed services', 'consulting', 'implementation', 
                        'support services', 'maintenance', 'system integration', 'cloud migration',
                        'digital transformation', 'cybersecurity services'],
            
            # Industries
            'industries': ['information technology', 'it services', 'technology consulting', 
                          'software development', 'system integration', 'managed service provider'],
            
            # Technologies
            'technologies': ['enterprise software', 'erp', 'crm', 'database', 'analytics', 
                           'business intelligence', 'data warehouse', 'machine learning', 'ai']
        }
        
        self.company_size_indicators = [
            '1000+ employees', '500-1000 employees', '100-500 employees', 
            'enterprise', 'fortune 500', 'mid-market', 'sme', 'startup'
        ]
        
        self.budget_indicators = [
            'budget', 'investment', 'capex', 'opex', 'cost', 'pricing', 'quote', 
            'million', 'thousand', '$', 'usd', 'funding', 'spend'
        ]
    
    def find_matches(self, content: str) -> Dict[str, List[str]]:
        """Find all keyword matches in content"""
        content_lower = content.lower()
        matches = {
            'hardware': [],
            'cloud': [],
            'procurement': [],
            'it_services': [],
            'size_indicators': [],
            'budget_indicators': [],
            'all': []
        }
        
        # Hardware keywords
        for category, keywords in self.hardware_keywords.items():
            for keyword in keywords:
                if keyword.lower() in content_lower:
                    matches['hardware'].append(keyword)
                    matches['all'].append(keyword)
        
        # Cloud keywords
        for category, keywords in self.cloud_keywords.items():
            for keyword in keywords:
                if keyword.lower() in content_lower:
                    matches['cloud'].append(keyword)
                    matches['all'].append(keyword)
        
        # Procurement keywords
        for category, keywords in self.procurement_keywords.items():
            for keyword in keywords:
                if keyword.lower() in content_lower:
                    matches['procurement'].append(keyword)
                    matches['all'].append(keyword)
        
        # IT service keywords
        for category, keywords in self.it_service_keywords.items():
            for keyword in keywords:
                if keyword.lower() in content_lower:
                    matches['it_services'].append(keyword)
                    matches['all'].append(keyword)
        
        # Size indicators
        for keyword in self.company_size_indicators:
            if keyword.lower() in content_lower:
                matches['size_indicators'].append(keyword)
                matches['all'].append(keyword)
        
        # Budget indicators
        for keyword in self.budget_indicators:
            if keyword.lower() in content_lower:
                matches['budget_indicators'].append(keyword)
                matches['all'].append(keyword)
        
        # Remove duplicates
        for key in matches:
            matches[key] = list(set(matches[key]))
        
        return matches
    
    def has_procurement_indicators(self, content: str) -> bool:
        """Check if content has procurement indicators"""
        content_lower = content.lower()
        
        procurement_terms = []
        for category, keywords in self.procurement_keywords.items():
            procurement_terms.extend(keywords)
        
        for term in procurement_terms:
            if term.lower() in content_lower:
                return True
        
        return False
    
    def is_it_service_provider(self, content: str) -> bool:
        """Check if content indicates IT service provider"""
        content_lower = content.lower()
        
        # Strong indicators
        strong_indicators = [
            'it services', 'managed services', 'technology consulting', 
            'system integration', 'software development', 'cybersecurity services'
        ]
        
        for indicator in strong_indicators:
            if indicator.lower() in content_lower:
                return True
        
        # Industry indicators
        industry_terms = ['information technology & services', 'technology', 'software', 'consulting']
        industry_matches = sum(1 for term in industry_terms if term.lower() in content_lower)
        
        # Service indicators
        service_terms = ['services', 'solutions', 'consulting', 'support']
        service_matches = sum(1 for term in service_terms if term.lower() in content_lower)
        
        # If multiple indicators present, likely a service provider
        return (industry_matches >= 2 and service_matches >= 1) or industry_matches >= 3
    
    def calculate_relevance_score(self, content: str) -> float:
        """Calculate overall relevance score for IT procurement"""
        matches = self.find_matches(content)
        
        weights = {
            'procurement': 0.4,
            'hardware': 0.2,
            'cloud': 0.2,
            'it_services': 0.1,
            'budget_indicators': 0.05,
            'size_indicators': 0.05
        }
        
        score = 0.0
        for category, weight in weights.items():
            if matches.get(category):
                # Score based on number of matches, capped at 1.0
                category_score = min(1.0, len(matches[category]) / 5.0)
                score += weight * category_score
        
        return min(1.0, score)
    
    def get_keyword_context(self, content: str, keyword: str, context_length: int = 100) -> List[str]:
        """Get context around matched keywords"""
        contexts = []
        content_lower = content.lower()
        keyword_lower = keyword.lower()
        
        start = 0
        while True:
            pos = content_lower.find(keyword_lower, start)
            if pos == -1:
                break
            
            # Extract context
            context_start = max(0, pos - context_length // 2)
            context_end = min(len(content), pos + len(keyword) + context_length // 2)
            context = content[context_start:context_end].strip()
            
            if context not in contexts:
                contexts.append(context)
            
            start = pos + len(keyword)
        
        return contexts
