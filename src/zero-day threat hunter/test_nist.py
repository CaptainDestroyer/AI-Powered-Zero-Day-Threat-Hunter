"""Simple test harness for NIST Framework integration.

Run this script to exercise mappings for Identify, Detect, Respond, and Recover.
"""

from nist_framework import get_nist_framework
import json

def test_nist_framework():
    print("\n🧪 Testing NIST Cybersecurity Framework Integration\n")

    nist = get_nist_framework()
    print("✅ NIST Framework initialized")

    # Record a few events across functions
    nist.record_event('behavioral_anomaly', {'score': 1.2, 'threshold': 1.0, 'severity': 'medium'})
    nist.record_event('behavioral_anomaly', {'score': 3.2, 'threshold': 1.0, 'severity': 'high'})

    nist.record_event('vulnerability', {'package': 'requests', 'version': '2.25.1', 'vuln_count': 3, 'severity': 'high'})
    nist.record_event('vulnerability', {'package': 'flask', 'version': '2.0.1', 'vuln_count': 1, 'severity': 'critical'})

    nist.record_event('outdated_package', {'package': 'numpy', 'current': '1.21.0', 'latest': '1.26.0'})

    # Manually add Respond/Recover sample events
    nist.record_event('incident_detected', {'alert_id': 101, 'score': 3.2, 'message': 'Simulated incident'})
    nist.record_event('threat_mitigated', {'alert_id': 101, 'action': 'simulated_mitigation', 'result': 'mitigated'})
    nist.record_event('recovery_executed', {'package': 'numpy', 'action': 'simulated_update', 'from': '1.21.0', 'to': '1.26.0'})

    summary = nist.get_compliance_summary()
    print("\n📋 Compliance summary:")
    print(json.dumps(summary, indent=2))

    report = nist.generate_compliance_report()
    print("\n📑 Generated report summary:", report['summary'])

    path = nist.export_report('test_nist_report.json')
    print("\n💾 Exported report to:", path)

    # Basic sanity checks
    assert summary['total_events'] >= 7
    print("\n✅ Basic assertions passed")

    return True

if __name__ == '__main__':
    ok = test_nist_framework()
    print("\n✅ Test completed successfully" if ok else "❌ Test failed")

    print(f"   Categories Covered: {summary['coverage_count']}")
"""Simple test harness for NIST Framework integration.

Run this script to exercise mappings for Identify, Detect, Respond, and Recover.
"""

from nist_framework import get_nist_framework
import json


def test_nist_framework():
    print("\n🧪 Testing NIST Cybersecurity Framework Integration\n")

    nist = get_nist_framework()
    print("✅ NIST Framework initialized")

    # Record a few events across functions
    nist.record_event('behavioral_anomaly', {'score': 1.2, 'threshold': 1.0, 'severity': 'medium'})
    nist.record_event('behavioral_anomaly', {'score': 3.2, 'threshold': 1.0, 'severity': 'high'})

    nist.record_event('vulnerability', {'package': 'requests', 'version': '2.25.1', 'vuln_count': 3, 'severity': 'high'})
    nist.record_event('vulnerability', {'package': 'flask', 'version': '2.0.1', 'vuln_count': 1, 'severity': 'critical'})

    nist.record_event('outdated_package', {'package': 'numpy', 'current': '1.21.0', 'latest': '1.26.0'})

    # Manually add Respond/Recover sample events
    nist.record_event('incident_detected', {'alert_id': 101, 'score': 3.2, 'message': 'Simulated incident'})
    nist.record_event('threat_mitigated', {'alert_id': 101, 'action': 'simulated_mitigation', 'result': 'mitigated'})
    nist.record_event('recovery_executed', {'package': 'numpy', 'action': 'simulated_update', 'from': '1.21.0', 'to': '1.26.0'})

    summary = nist.get_compliance_summary()
    print("\n📋 Compliance summary:")
    print(json.dumps(summary, indent=2))

    report = nist.generate_compliance_report()
    print("\n📑 Generated report summary:", report['summary'])

    path = nist.export_report('test_nist_report.json')
    print("\n� Exported report to:", path)

    # Basic sanity checks
    assert summary['total_events'] >= 7
    print("\n✅ Basic assertions passed")

    return True


if __name__ == '__main__':
    ok = test_nist_framework()
    print("\n✅ Test completed successfully" if ok else "❌ Test failed")
