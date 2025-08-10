import time
import requests
from typing import List, Dict, Optional
from urllib.parse import quote_plus

class GoogleDorksSearcher:
    """Handle Google dorks searches for IT procurement intelligence"""
    
    def __init__(self):
        self.delay = 2  # Delay between searches to be respectful
        self.max_results = 10
        
        self.predefined_queries = {
            "IT Procurement Managers": 'site:linkedin.com "procurement manager" "information technology"',
            "Cloud Service Buyers": 'site:linkedin.com "procurement" ("aws" OR "azure" OR "cloud computing")',
            "Hardware Procurement": '"procurement analyst" ("dell" OR "hp" OR "server" OR "storage")',
            "IT Service Providers": '"managed services" ("it services" OR "technology consulting")',
            "Data Center Companies": '"data center" ("colocation" OR "hosting" OR "infrastructure")',
            "Cybersecurity Vendors": '"cybersecurity" ("solutions" OR "services" OR "vendor")',
            "Enterprise Software": '"enterprise software" ("procurement" OR "purchasing")',
            "Technology Vendors": 'site:company.com "vendor" "technology" "procurement"',
            "IT Departments": '"it department" "procurement" "purchasing"',
            "MSP Providers": '"managed service provider" "IT" ("small business" OR "enterprise")',
            "Cloud Migration": '"cloud migration" "services" ("aws" OR "azure" OR "google cloud")',
            "IT Consultants": '"it consulting" "technology consulting" "digital transformation"'
        }
    
    def get_predefined_queries(self) -> Dict[str, str]:
        """Get predefined Google dorks queries"""
        return self.predefined_queries
    
    def search(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Perform Google search with dorks
        Note: This is a simplified implementation. In production, you'd want to use
        Google's Custom Search API or similar service.
        """
        if num_results is None:
            num_results = self.max_results
        
        # This is a placeholder implementation
        # In a real application, you would use Google's Custom Search API
        # or a service like SerpApi
        
        try:
            # Simulate search results for demo purposes
            # In production, replace this with actual Google API calls
            results = self._simulate_search_results(query, num_results)
            return results
            
        except Exception as e:
            print(f"Search error: {str(e)}")
            return []
    
    def _simulate_search_results(self, query: str, num_results: int) -> List[Dict[str, str]]:
        """
        Simulate search results for demo purposes
        In production, this should be replaced with actual Google API calls
        """
        # Sample results based on query type
        base_results = [
            {
                "title": "Procurement Manager - Technology Services",
                "url": "https://example-company1.com/careers/procurement-manager",
                "snippet": "We are seeking a Procurement Manager to handle IT services and cloud computing purchases..."
            },
            {
                "title": "IT Service Provider - Managed Solutions",
                "url": "https://example-it-services.com/solutions",
                "snippet": "Leading IT service provider offering managed services, cloud migration, and infrastructure..."
            },
            {
                "title": "Enterprise Technology Solutions",
                "url": "https://example-tech.com/enterprise",
                "snippet": "Dell, HP, and enterprise hardware solutions for large organizations with dedicated procurement..."
            }
        ]
        
        # Filter and customize based on query
        filtered_results = []
        for i, result in enumerate(base_results[:num_results]):
            # Customize based on query content
            if "linkedin" in query.lower():
                result["url"] = f"https://linkedin.com/in/example-profile-{i+1}"
                result["title"] = f"LinkedIn Profile - {result['title']}"
            elif "procurement" in query.lower():
                result["snippet"] += " Procurement department handles vendor management and IT purchasing decisions."
            
            filtered_results.append(result)
        
        return filtered_results
    
    def search_multiple_queries(self, queries: List[str]) -> Dict[str, List[Dict[str, str]]]:
        """Search multiple queries and return organized results"""
        all_results = {}
        
        for query in queries:
            print(f"Searching: {query}")
            results = self.search(query)
            all_results[query] = results
            
            # Add delay between searches
            time.sleep(self.delay)
        
        return all_results
    
    def get_procurement_specific_queries(self) -> List[str]:
        """Get queries specifically for procurement contacts"""
        return [
            'site:linkedin.com "procurement manager" "IT"',
            'site:linkedin.com "purchasing manager" "technology"',
            'site:linkedin.com "vendor management" "information technology"',
            'site:linkedin.com "sourcing manager" "cloud services"',
            '"procurement analyst" "hardware" "software"',
            '"IT procurement" "purchasing" "vendor"'
        ]
    
    def get_it_provider_queries(self) -> List[str]:
        """Get queries specifically for IT service providers"""
        return [
            '"managed service provider" "IT services"',
            '"technology consulting" "digital transformation"',
            '"cloud services" "migration" "consulting"',
            '"cybersecurity services" "vendor" "provider"',
            '"data center" "colocation" "hosting services"',
            '"enterprise software" "implementation" "consulting"'
        ]
    
    def build_custom_query(self, 
                          site: Optional[str] = None, 
                          title_keywords: Optional[List[str]] = None,
                          content_keywords: Optional[List[str]] = None,
                          file_type: Optional[str] = None) -> str:
        """Build custom Google dorks query"""
        query_parts = []
        
        if site:
            query_parts.append(f'site:{site}')
        
        if title_keywords:
            title_part = ' OR '.join(f'intitle:"{keyword}"' for keyword in title_keywords)
            query_parts.append(f'({title_part})')
        
        if content_keywords:
            content_part = ' AND '.join(f'"{keyword}"' for keyword in content_keywords)
            query_parts.append(f'({content_part})')
        
        if file_type:
            query_parts.append(f'filetype:{file_type}')
        
        return ' '.join(query_parts)
    
    def validate_query(self, query: str) -> bool:
        """Validate Google dorks query syntax"""
        # Basic validation
        if not query or len(query.strip()) == 0:
            return False
        
        # Check for basic dorks syntax
        valid_operators = ['site:', 'intitle:', 'inurl:', 'filetype:', 'intext:', 'OR', 'AND']
        has_valid_operator = any(op in query for op in valid_operators) or '"' in query
        
        return has_valid_operator
