"""NIST Cybersecurity Framework integration (clean single-file implementation).

This module provides a simple in-memory NIST CSF mapping and event recorder.
It maps events to NIST functions (Identify, Detect, Respond, Recover, etc.),
keeps a rolling in-memory buffer of recent events, and can generate a
compliance summary/report.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json


@dataclass
class NISTMapping:
    function: str
    category: str
    subcategory: str
    description: str
    priority: str


class NISTFramework:
    def __init__(self):
        self.mappings = self._initialize_mappings()
        self.events: List[Dict[str, Any]] = []

    def _initialize_mappings(self) -> Dict[str, NISTMapping]:
        return {
            # Detect
            'behavioral_anomaly': NISTMapping(
                function='Detect', category='DE.AE', subcategory='DE.AE-2',
                description='Detected events are analyzed to understand attack targets and methods', priority='High'
            ),
            'anomaly_high_score': NISTMapping(
                function='Detect', category='DE.AE', subcategory='DE.AE-3',
                description='Event data are collected and correlated from multiple sources', priority='Critical'
            ),

            # Identify
            'vulnerability_critical': NISTMapping(
                function='Identify', category='ID.RA', subcategory='ID.RA-1',
                description='Asset vulnerabilities are identified and documented', priority='Critical'
            ),
            'vulnerability_high': NISTMapping(
                function='Identify', category='ID.RA', subcategory='ID.RA-1',
                description='Asset vulnerabilities are identified and documented', priority='High'
            ),
            'outdated_package': NISTMapping(
                function='Identify', category='ID.AM', subcategory='ID.AM-2',
                description='Software platforms and applications are inventoried', priority='Medium'
            ),

            # Detect / Continuous monitoring
            'continuous_monitoring': NISTMapping(
                function='Detect', category='DE.CM', subcategory='DE.CM-1',
                description='Network is monitored to detect potential cybersecurity events', priority='High'
            ),

            # Respond
            'incident_detected': NISTMapping(
                function='Respond', category='RS.AN', subcategory='RS.AN-1',
                description='Notifications from detection systems are investigated', priority='High'
            ),
            'threat_mitigated': NISTMapping(
                function='Respond', category='RS.MI', subcategory='RS.MI-2',
                description='Incidents are mitigated', priority='High'
            ),

            # Recover
            'recovery_executed': NISTMapping(
                function='Recover', category='RC.RP', subcategory='RC.RP-1',
                description='Recovery activities are executed to restore capabilities', priority='Medium'
            ),

            # Asset / Risk
            'asset_inventory': NISTMapping(
                function='Identify', category='ID.AM', subcategory='ID.AM-1',
                description='Physical devices and systems are inventoried', priority='Medium'
            ),
            'risk_assessment': NISTMapping(
                function='Identify', category='ID.RA', subcategory='ID.RA-3',
                description='Threats are identified and documented', priority='High'
            ),
        }

    def map_event_to_nist(self, event_type: str, event_data: Dict[str, Any]) -> Optional[NISTMapping]:
        # Behavioral anomaly
        if event_type == 'behavioral_anomaly':
            score = event_data.get('score', 0)
            if score > 2.0:
                return self.mappings.get('anomaly_high_score')
            return self.mappings.get('behavioral_anomaly')

        # Vulnerability
        if event_type == 'vulnerability':
            severity = str(event_data.get('severity', 'medium')).lower()
            if severity == 'critical':
                return self.mappings.get('vulnerability_critical')
            if severity == 'high':
                return self.mappings.get('vulnerability_high')

        if event_type == 'outdated_package':
            return self.mappings.get('outdated_package')

        return self.mappings.get(event_type)

    def record_event(self, event_type: str, event_data: Dict[str, Any]) -> Dict[str, Any]:
        mapping = self.map_event_to_nist(event_type, event_data)
        record = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'event_data': event_data,
            'nist_mapping': asdict(mapping) if mapping else None
        }
        self.events.append(record)
        if len(self.events) > 1000:
            self.events = self.events[-1000:]
        return record

    def get_compliance_summary(self) -> Dict[str, Any]:
        if not self.events:
            return {
                'total_events': 0,
                'by_function': {},
                'by_priority': {},
                'categories_covered': [],
                'coverage_count': 0,
                'timestamp': datetime.now().isoformat()
            }

        by_function: Dict[str, int] = {}
        by_priority: Dict[str, int] = {}
        categories: set = set()

        for ev in self.events:
            mapping = ev.get('nist_mapping')
            if not mapping:
                continue
            by_function[mapping['function']] = by_function.get(mapping['function'], 0) + 1
            by_priority[mapping['priority']] = by_priority.get(mapping['priority'], 0) + 1
            categories.add(mapping['category'])

        return {
            'total_events': len(self.events),
            'by_function': by_function,
            'by_priority': by_priority,
            'categories_covered': sorted(list(categories)),
            'coverage_count': len(categories),
            'timestamp': datetime.now().isoformat()
        }

    def get_recent_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.events[-limit:] if self.events else []

    def generate_compliance_report(self) -> Dict[str, Any]:
        summary = self.get_compliance_summary()
        total = summary['total_events']
        priority_percentages: Dict[str, float] = {}
        if total > 0:
            for p, c in summary['by_priority'].items():
                priority_percentages[p] = round((c / total) * 100, 2)

        all_functions = ['Identify', 'Protect', 'Detect', 'Respond', 'Recover']
        function_distribution = {f: summary['by_function'].get(f, 0) for f in all_functions}

        return {
            'report_generated': datetime.now().isoformat(),
            'summary': {
                'total_events': total,
                'categories_covered': summary['coverage_count'],
                'covered_categories': summary['categories_covered']
            },
            'function_distribution': function_distribution,
            'priority_distribution': summary['by_priority'],
            'priority_percentages': priority_percentages,
            'recommendations': self._generate_recommendations(summary),
            'recent_events': self.get_recent_events(10)
        }

    def _generate_recommendations(self, summary: Dict[str, Any]) -> List[str]:
        recs: List[str] = []
        by_func = summary.get('by_function', {})
        by_prio = summary.get('by_priority', {})

        if by_func.get('Protect', 0) == 0:
            recs.append("Implement protective measures (NIST PR): access controls, data security, maintenance.")
        if by_func.get('Respond', 0) == 0:
            recs.append("Establish incident response procedures (NIST RS): analysis, mitigation, communication.")
        if by_func.get('Recover', 0) == 0:
            recs.append("Plan recovery capabilities (NIST RC): backups, continuity, improvements.")

        critical = by_prio.get('Critical', 0)
        high = by_prio.get('High', 0)
        if critical > 0:
            recs.append(f"Address {critical} critical priority items immediately.")
        if high > 5:
            recs.append(f"Prioritize remediation for {high} high priority items.")

        if not recs:
            recs.append("Good coverage observed; continue monitoring and improvements.")
        return recs

    def export_report(self, filepath: str = 'nist_compliance_report.json') -> str:
        report = self.generate_compliance_report()
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)
        return filepath


# Singleton accessor
_nist_framework: Optional[NISTFramework] = None


def get_nist_framework() -> NISTFramework:
    global _nist_framework
    if _nist_framework is None:
        _nist_framework = NISTFramework()
    return _nist_framework
"""
NIST Cybersecurity Framework Integration

Maps threat detections and vulnerabilities to NIST CSF categories:
- Identify (ID)
- Protect (PR)
- Detect (DE)
- Respond (RS)
- Recover (RC)
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json


@dataclass
class NISTMapping:
    """NIST CSF category mapping."""
    function: str  # Identify, Protect, Detect, Respond, Recover
    category: str  # e.g., ID.RA, DE.CM, RS.AN
    subcategory: str
    description: str
    priority: str  # Critical, High, Medium, Low


class NISTFramework:
    """NIST Cybersecurity Framework implementation."""
    
    def __init__(self):
        self.mappings = self._initialize_mappings()
        self.events = []
        
    def _initialize_mappings(self) -> Dict[str, NISTMapping]:
        """Initialize NIST CSF mappings for threat types."""
        
        return {
            # Anomaly Detection Mappings
            'behavioral_anomaly': NISTMapping(
                function='Detect',
                category='DE.AE',
                subcategory='DE.AE-2',
                description='Detected events are analyzed to understand attack targets and methods',
                priority='High'
            ),
            'anomaly_high_score': NISTMapping(
                function='Detect',
                category='DE.AE',
                subcategory='DE.AE-3',
                description='Event data are collected and correlated from multiple sources',
                priority='Critical'
            ),
            
            # Vulnerability Mappings
            'vulnerability_critical': NISTMapping(
                function='Identify',
                category='ID.RA',
                subcategory='ID.RA-1',
                description='Asset vulnerabilities are identified and documented',
                priority='Critical'
            ),
            'vulnerability_high': NISTMapping(
                function='Identify',
                category='ID.RA',
                subcategory='ID.RA-1',
                description='Asset vulnerabilities are identified and documented',
                priority='High'
            ),
            'outdated_package': NISTMapping(
                function='Identify',
                category='ID.AM',
                subcategory='ID.AM-2',
                description='Software platforms and applications are inventoried',
                priority='Medium'
            ),
            
            # System Monitoring
            'continuous_monitoring': NISTMapping(
                function='Detect',
                category='DE.CM',
                subcategory='DE.CM-1',
                description='Network is monitored to detect potential cybersecurity events',
                priority='High'
            ),
            
            # Incident Response
            'incident_detected': NISTMapping(
                function='Respond',
                category='RS.AN',
                subcategory='RS.AN-1',
                description='Notifications from detection systems are investigated',
                priority='High'
            ),
            'threat_mitigated': NISTMapping(
                function='Respond',
                category='RS.MI',
                subcategory='RS.MI-2',
                description='Incidents are mitigated',
                priority='High'
            ),
            
            # Asset Management
            'asset_inventory': NISTMapping(
                function='Identify',
                category='ID.AM',
                subcategory='ID.AM-1',
                description='Physical devices and systems are inventoried',
                priority='Medium'
            ),
            
            # Risk Assessment
            'risk_assessment': NISTMapping(
                function='Identify',
                category='ID.RA',
                subcategory='ID.RA-3',
                description='Threats are identified and documented',
                priority='High'
            ),
        }
    
    def map_event_to_nist(self, event_type: str, event_data: Dict[str, Any]) -> Optional[NISTMapping]:
        """Map a security event to NIST CSF category."""
        
        # Handle anomaly events
        if event_type == 'behavioral_anomaly':
            score = event_data.get('score', 0)
            if score > 2.0:
                return self.mappings.get('anomaly_high_score')
            return self.mappings.get('behavioral_anomaly')
        
        # Handle vulnerability events
        if event_type == 'vulnerability':
            severity = event_data.get('severity', 'medium').lower()
            if severity == 'critical':
                return self.mappings.get('vulnerability_critical')
            elif severity == 'high':
                return self.mappings.get('vulnerability_high')
        
        if event_type == 'outdated_package':
            return self.mappings.get('outdated_package')
        
        # Default mapping
        return self.mappings.get(event_type)
    
    def record_event(self, event_type: str, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Record a security event with NIST mapping."""
        
        mapping = self.map_event_to_nist(event_type, event_data)
        
        event_record = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'event_data': event_data,
            'nist_mapping': asdict(mapping) if mapping else None
        }
        
        self.events.append(event_record)
        
        # Keep only last 1000 events
        if len(self.events) > 1000:
            self.events = self.events[-1000:]
        
        return event_record
    
    def get_compliance_summary(self) -> Dict[str, Any]:
        """Generate NIST CSF compliance summary."""
        
        if not self.events:
            return {
                'total_events': 0,
                'by_function': {},
                'by_priority': {},
                'categories_covered': [],
                'coverage_count': 0
            }
        
        by_function = {}
        by_priority = {}
        categories_covered = set()
        
        for event in self.events:
            mapping = event.get('nist_mapping')
            if not mapping:
                continue
            
            function = mapping['function']
            priority = mapping['priority']
            category = mapping['category']
            
            by_function[function] = by_function.get(function, 0) + 1
            by_priority[priority] = by_priority.get(priority, 0) + 1
            categories_covered.add(category)
        
        return {
            'total_events': len(self.events),
            'by_function': by_function,
            'by_priority': by_priority,
            'categories_covered': list(categories_covered),
            'coverage_count': len(categories_covered),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_recent_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent NIST-mapped events."""
        return self.events[-limit:] if self.events else []
    
    def generate_compliance_report(self) -> Dict[str, Any]:
        """Generate detailed NIST compliance report."""
        
        summary = self.get_compliance_summary()
        
        # Calculate coverage percentages
        all_functions = ['Identify', 'Protect', 'Detect', 'Respond', 'Recover']
        function_coverage = {
            func: summary['by_function'].get(func, 0) 
            for func in all_functions
        }
        
        # Priority distribution
        priority_dist = summary['by_priority']
        total_events = summary['total_events']
        
        priority_percentages = {}
        if total_events > 0:
            for priority, count in priority_dist.items():
                priority_percentages[priority] = round((count / total_events) * 100, 2)
        
        report = {
            'report_generated': datetime.now().isoformat(),
            'summary': {
                'total_events': total_events,
                'categories_covered': summary['coverage_count'],
                'covered_categories': summary['categories_covered']
            },
            'function_distribution': function_coverage,
            'priority_distribution': priority_dist,
            'priority_percentages': priority_percentages,
            'recommendations': self._generate_recommendations(summary),
            'recent_events': self.get_recent_events(10)
        }
        
        return report
    
    def _generate_recommendations(self, summary: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on current state."""
        
        recommendations = []
        
        by_function = summary.get('by_function', {})
        by_priority = summary.get('by_priority', {})
        
        # Check if Protect function is lacking
        if by_function.get('Protect', 0) == 0:
            recommendations.append(
                "Consider implementing protective measures (NIST PR) such as "
                "access controls, data security, and maintenance procedures"
            )
        
        # Check for high priority issues
        critical = by_priority.get('Critical', 0)
        high = by_priority.get('High', 0)
        
        if critical > 0:
            recommendations.append(
                f"Address {critical} critical priority items immediately - "
                "these pose significant risk to the organization"
            )
        
        if high > 5:
            recommendations.append(
                f"{high} high priority items detected - prioritize remediation efforts"
            )
        
        # Check for Respond function
        if by_function.get('Respond', 0) == 0:
            recommendations.append(
                "No response activities detected - ensure incident response "
                "procedures are in place (NIST RS)"
            )
        
        # Check for Recover function
        if by_function.get('Recover', 0) == 0:
            recommendations.append(
                "No recovery activities detected - consider implementing "
                "resilience and recovery capabilities (NIST RC)"
            )
        
        if not recommendations:
            recommendations.append(
                "Good coverage across NIST CSF functions - continue monitoring "
                "and maintaining current security posture"
            )
        
        return recommendations
    
    def export_report(self, filepath: str = 'nist_compliance_report.json'):
        """Export compliance report to JSON file."""
        
        report = self.generate_compliance_report()
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)
        
        return filepath


# Singleton instance
_nist_framework = None

def get_nist_framework() -> NISTFramework:
    """Get singleton NIST framework instance."""
    global _nist_framework
    if _nist_framework is None:
        _nist_framework = NISTFramework()
    return _nist_framework
