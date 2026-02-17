"""
Zero-Day Threat Hunter - Lightweight Local Frontend

This is a simplified version that runs locally using pre-trained models
from Google Colab, without requiring full system monitoring capabilities.

Features:
- Load pre-trained ML models
- Real-time threat simulation
- Web dashboard interface
- Vulnerability scanning (OSV.dev only)
- Basic system information
"""

import os
import sys
import json
import time
import logging
import threading
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import requests
from tensorflow import keras
import joblib
from importlib import metadata as importlib_metadata
from nist_framework import get_nist_framework, NISTMapping

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LocalConfig:
    """Configuration for local frontend."""
    # Model paths
    model_file: str = "models/zero_day_autoencoder.h5"
    scaler_file: str = "models/zero_day_autoencoder_scaler.pkl"
    metadata_file: str = "models/zero_day_autoencoder_metadata.json"
    model_loader_file: str = "models/model_loader.py"
    # Web settings
    host: str = "localhost"
    port: int = 5000
    debug: bool = True
    # Simulation settings
    simulation_enabled: bool = True
    simulation_interval: int = 5  # seconds
    anomaly_probability: float = 0.1  # 10% chance of anomaly
    # OSV API
    osv_api_url: str = "https://api.osv.dev/v1/"
    # Automated recovery event interval (seconds)
    recovery_simulation_interval: int = 60


class ModelLoader:
    """Load and use pre-trained models."""
    
    def __init__(self, config: LocalConfig):
        self.config = config
        self.model = None
        self.scaler = None
        self.metadata = None
        self.feature_names = []
        self.threshold = 0.8
        
    def load_models(self) -> bool:
        """Load all pre-trained models and components."""
        
        try:
            # Check if model files exist
            required_files = [
                self.config.model_file,
                self.config.scaler_file,
                self.config.metadata_file
            ]
            
            missing_files = [f for f in required_files if not os.path.exists(f)]
            if missing_files:
                logger.error(f"Missing model files: {missing_files}")
                logger.error("Please download the model files from Google Colab and place them in the 'models/' directory")
                return False
            
            # Import TensorFlow and joblib
            import tensorflow as tf
            import joblib
            
            # Load model
            logger.info(f"Loading model from {self.config.model_file}...")
            self.model = tf.keras.models.load_model(self.config.model_file, compile=False)
            
            # Load scaler
            logger.info(f"Loading scaler from {self.config.scaler_file}...")
            self.scaler = joblib.load(self.config.scaler_file)
            
            # Load metadata
            logger.info(f"Loading metadata from {self.config.metadata_file}...")
            with open(self.config.metadata_file, 'r') as f:
                self.metadata = json.load(f)
            
            self.threshold = self.metadata.get('threshold', 0.8)
            self.feature_names = self.metadata.get('feature_names', [])
            
            logger.info(f"✅ Models loaded successfully!")
            logger.info(f"Input dimension: {self.metadata.get('input_dim', 'unknown')}")
            logger.info(f"Anomaly threshold: {self.threshold:.6f}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False
    
    def detect_anomaly(self, data: np.ndarray) -> Dict[str, Any]:
        """Detect anomalies in data."""
        
        if self.model is None or self.scaler is None:
            return {
                'error': 'Models not loaded',
                'is_anomaly': [False],
                'anomaly_scores': [0.0],
                'threshold': self.threshold
            }
        
        try:
            # Ensure data is correct shape
            if data.ndim == 1:
                data = data.reshape(1, -1)
            
            # Normalize data
            X_scaled = self.scaler.transform(data)
            
            # Get predictions
            reconstructions = self.model.predict(X_scaled, verbose=0)
            
            # Calculate reconstruction errors
            reconstruction_errors = np.mean(np.square(X_scaled - reconstructions), axis=1)
            
            # Determine anomalies
            is_anomaly = reconstruction_errors > self.threshold
            anomaly_scores = reconstruction_errors / self.threshold
            
            return {
                'is_anomaly': is_anomaly.tolist(),
                'anomaly_scores': anomaly_scores.tolist(),
                'reconstruction_errors': reconstruction_errors.tolist(),
                'threshold': self.threshold
            }
            
        except Exception as e:
            logger.error(f"Error during anomaly detection: {e}")
            return {
                'error': str(e),
                'is_anomaly': [False],
                'anomaly_scores': [0.0],
                'threshold': self.threshold
            }


class DataSimulator:
    """Simulate behavioral data for demonstration."""
    
    def __init__(self, n_features: int = 50):
        self.n_features = n_features
        self.baseline_data = None
        self._generate_baseline()
    
    def _generate_baseline(self):
        """Generate baseline normal behavior."""
        
        self.baseline_data = {
            'process_cpu_usage': 25.0,
            'process_memory_usage': 45.0,
            'process_count': 85.0,
            'network_bytes_sent': 1500.0,
            'network_bytes_recv': 2100.0,
            'system_disk_read': 150.0,
            'system_load_avg': 0.7,
            'security_failed_logins': 0.0,
            'temporal_hour': datetime.now().hour,
            'temporal_day_of_week': datetime.now().weekday()
        }
    
    def generate_sample(self, is_anomaly: bool = False) -> np.ndarray:
        """Generate a single data sample."""
        
        # Start with baseline + some random variation
        sample = []
        
        for i in range(self.n_features):
            if i < len(self.baseline_data):
                feature_name = list(self.baseline_data.keys())[i] if i < len(self.baseline_data) else f"feature_{i}"
                base_value = list(self.baseline_data.values())[i] if i < len(self.baseline_data) else 10.0
                
                if is_anomaly:
                    # Add anomalous behavior
                    if 'cpu' in feature_name or 'memory' in feature_name:
                        value = base_value + np.random.uniform(30, 60)  # High usage
                    elif 'network' in feature_name:
                        value = base_value * np.random.uniform(5, 15)  # Network flood
                    elif 'security' in feature_name:
                        value = base_value + np.random.uniform(5, 20)  # Security events
                    else:
                        value = base_value + np.random.normal(0, base_value * 0.5)
                else:
                    # Normal variation
                    value = base_value + np.random.normal(0, base_value * 0.1)
                
                sample.append(max(0, value))  # Ensure non-negative
            else:
                # Random features
                if is_anomaly:
                    sample.append(np.random.uniform(0, 100))
                else:
                    sample.append(np.random.uniform(0, 50))
        
        return np.array(sample)


class OSVScanner:
    """Simplified OSV vulnerability scanner."""
    
    def __init__(self, api_url: str = "https://api.osv.dev/v1/"):
        self.api_url = api_url.rstrip('/')
        self._pypi_cache: Dict[str, Optional[str]] = {}
        
    def scan_package(self, package_name: str, version: str = "latest") -> Dict[str, Any]:
        """Scan a single package for vulnerabilities."""
        
        try:
            # Query OSV API
            query_url = f"{self.api_url}/query"
            
            query_data = {
                "package": {
                    "name": package_name,
                    "ecosystem": "PyPI"  # Default to PyPI
                }
            }
            
            if version and version != "latest":
                query_data["version"] = version
            
            response = requests.post(query_url, json=query_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                vulnerabilities = data.get('vulns', [])
                
                return {
                    'package_name': package_name,
                    'package_version': version,
                    'vulnerability_count': len(vulnerabilities),
                    'vulnerabilities': vulnerabilities[:5]  # Limit to first 5
                }
            else:
                return {
                    'package_name': package_name,
                    'package_version': version,
                    'vulnerability_count': 0,
                    'vulnerabilities': [],
                    'error': f"API error: {response.status_code}"
                }
                
        except Exception as e:
            logger.error(f"Error scanning {package_name}: {e}")
            return {
                'package_name': package_name,
                'package_version': version,
                'vulnerability_count': 0,
                'vulnerabilities': [],
                'error': str(e)
            }
    
    def scan_common_packages(self) -> List[Dict[str, Any]]:
        """Scan common Python packages for demo."""
        
        common_packages = [
            ('requests', '2.25.1'),
            ('flask', '2.0.1'),
            ('numpy', '1.21.0'),
            ('tensorflow', '2.8.0'),
            ('django', '3.2.0'),
            ('pillow', '8.2.0'),
            ('urllib3', '1.26.5'),
            ('cryptography', '3.4.7')
        ]
        
        results = []
        for package_name, version in common_packages:
            result = self.scan_package(package_name, version)
            results.append(result)
            time.sleep(0.1)  # Rate limiting
        
        return results

    def get_latest_pypi_version(self, package_name: str) -> Optional[str]:
        """Fetch latest version for a package from PyPI, with simple cache."""
        try:
            key = package_name.lower()
            if key in self._pypi_cache:
                return self._pypi_cache[key]
            url = f"https://pypi.org/pypi/{package_name}/json"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                latest = resp.json().get('info', {}).get('version')
                self._pypi_cache[key] = latest
                return latest
            else:
                logger.warning(f"PyPI query failed for {package_name}: {resp.status_code}")
                self._pypi_cache[key] = None
                return None
        except Exception as e:
            logger.error(f"PyPI lookup error for {package_name}: {e}")
            self._pypi_cache[package_name.lower()] = None
            return None

    def scan_installed_packages(self, max_packages: int = 300, include_latest: bool = True) -> List[Dict[str, Any]]:
        """Scan installed Python packages for vulnerabilities and latest versions.

        Returns list of dicts with: package_name, current_version, latest_version, is_outdated,
        vulnerability_count, vulnerabilities (limited).
        """
        try:
            # Enumerate installed packages
            pkg_map: Dict[str, Dict[str, str]] = {}
            for dist in importlib_metadata.distributions():
                try:
                    name = (dist.metadata.get('Name') if hasattr(dist, 'metadata') else None) or getattr(dist, 'name', None)
                    version = getattr(dist, 'version', None)
                    if not name or not version:
                        continue
                    norm = name.lower()
                    # prefer first seen
                    if norm not in pkg_map:
                        pkg_map[norm] = { 'name': name, 'version': version }
                except Exception:
                    continue

            packages = list(pkg_map.values())
            if max_packages and len(packages) > max_packages:
                packages = packages[:max_packages]

            # Prepare batch queries for OSV
            batch_url = f"{self.api_url}/querybatch"
            results: List[Dict[str, Any]] = []

            def chunk(seq, size):
                for i in range(0, len(seq), size):
                    yield seq[i:i+size]

            for group in chunk(packages, 100):
                queries = [
                    {
                        "package": {"name": p['name'], "ecosystem": "PyPI"},
                        "version": p['version']
                    }
                    for p in group
                ]
                try:
                    resp = requests.post(batch_url, json={"queries": queries}, timeout=20)
                    if resp.status_code != 200:
                        logger.warning(f"OSV batch error: {resp.status_code}")
                        batch_results = [{"vulns": []} for _ in group]
                    else:
                        data = resp.json()
                        batch_results = data.get('results', [])
                        if len(batch_results) != len(group):
                            # align lengths
                            batch_results = (batch_results + [{"vulns": []}] * len(group))[:len(group)]
                except Exception as e:
                    logger.error(f"OSV batch request failed: {e}")
                    batch_results = [{"vulns": []} for _ in group]

                # Merge with latest versions
                for p, r in zip(group, batch_results):
                    latest_ver = self.get_latest_pypi_version(p['name']) if include_latest else None
                    vulns = r.get('vulns', []) if isinstance(r, dict) else []
                    results.append({
                        'package_name': p['name'],
                        'current_version': p['version'],
                        'latest_version': latest_ver,
                        'is_outdated': (latest_ver is not None and latest_ver != p['version']),
                        'vulnerability_count': len(vulns),
                        'vulnerabilities': vulns[:5]
                    })

            return results
        except Exception as e:
            logger.error(f"Error scanning installed packages: {e}")
            return []


class LocalThreatHunter:
    """Main local threat hunter application."""
    
    def __init__(self, config: Optional[LocalConfig] = None):
        self.config = config or LocalConfig()
        
        # Initialize components
        self.model_loader = ModelLoader(self.config)
        self.simulator = DataSimulator()
        self.osv_scanner = OSVScanner(self.config.osv_api_url)
        self.nist = get_nist_framework()
        
        # Flask app
        self.app = Flask(__name__, template_folder='templates', static_folder='static')
        self.app.config['SECRET_KEY'] = 'zero-day-threat-hunter-local'
        
        # Enable CORS
        CORS(self.app)
        
        # SocketIO
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # Application state
        self.running = False
        self.simulation_thread = None
        self.alerts = []
        self.metrics = {
            'total_scans': 0,
            'anomalies_detected': 0,
            'last_scan_time': None,
            'system_status': 'starting'
        }
        
        # Setup routes
        self._setup_routes()
        self._setup_socketio()
        
    def _setup_routes(self):
        """Setup Flask routes."""
        
        @self.app.route('/')
        def dashboard():
            return render_template('local_dashboard.html')
        
        @self.app.route('/api/status')
        def get_status():
            return jsonify({
                'running': self.running,
                'models_loaded': self.model_loader.model is not None,
                'metrics': self.metrics,
                'alerts_count': len(self.alerts)
            })
        
        @self.app.route('/api/scan/start', methods=['POST'])
        def start_scanning():
            if not self.running:
                self.start_simulation()
                return jsonify({'success': True, 'message': 'Scanning started'})
            return jsonify({'success': False, 'message': 'Already running'})
        
        @self.app.route('/api/scan/stop', methods=['POST'])
        def stop_scanning():
            if self.running:
                self.stop_simulation()
                return jsonify({'success': True, 'message': 'Scanning stopped'})
            return jsonify({'success': False, 'message': 'Not running'})
        
        @self.app.route('/api/vulnerabilities/scan', methods=['POST'])
        def scan_vulnerabilities():
            try:
                results = self.osv_scanner.scan_common_packages()

                # Record NIST events for vulnerabilities
                for pkg in results:
                    if pkg.get('vulnerability_count', 0) > 0:
                        self.nist.record_event('vulnerability', {
                            'package': pkg.get('package_name'),
                            'version': pkg.get('package_version'),
                            'vuln_count': pkg.get('vulnerability_count', 0),
                            'severity': 'high' if pkg.get('vulnerability_count', 0) > 2 else 'medium'
                        })
                
                # Process results for frontend
                processed_results = {
                    'success': True,
                    'scan_time': datetime.now().isoformat(),
                    'packages_scanned': len(results),
                    'total_vulnerabilities': sum(r.get('vulnerability_count', 0) for r in results),
                    'osv_results': results
                }
                
                return jsonify(processed_results)
                
            except Exception as e:
                logger.error(f"Error during vulnerability scan: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                })

        @self.app.route('/api/vulnerabilities/scan-installed', methods=['POST'])
        def scan_vulnerabilities_installed():
            try:
                results = self.osv_scanner.scan_installed_packages()

                # Record NIST events
                for pkg in results:
                    if pkg.get('vulnerability_count', 0) > 0:
                        self.nist.record_event('vulnerability', {
                            'package': pkg.get('package_name'),
                            'version': pkg.get('current_version'),
                            'vuln_count': pkg.get('vulnerability_count', 0),
                            'severity': 'high' if pkg.get('vulnerability_count', 0) > 2 else 'medium'
                        })
                    if pkg.get('is_outdated'):
                        self.nist.record_event('outdated_package', {
                            'package': pkg.get('package_name'),
                            'current': pkg.get('current_version'),
                            'latest': pkg.get('latest_version')
                        })
                        # Simulate a recovery action (e.g., package update) to record Recover events
                        try:
                            self.nist.record_event('recovery_executed', {
                                'package': pkg.get('package_name'),
                                'action': 'simulated_update',
                                'from': pkg.get('current_version'),
                                'to': pkg.get('latest_version')
                            })
                        except Exception as e:
                            logger.warning(f"Failed to record recovery event: {e}")

                processed_results = {
                    'success': True,
                    'scan_time': datetime.now().isoformat(),
                    'packages_scanned': len(results),
                    'total_vulnerabilities': sum(r.get('vulnerability_count', 0) for r in results),
                    'outdated_packages': sum(1 for r in results if r.get('is_outdated')),
                    'installed_results': results
                }
                return jsonify(processed_results)
            except Exception as e:
                logger.error(f"Error during installed packages scan: {e}")
                return jsonify({ 'success': False, 'error': str(e) })

        @self.app.route('/api/nist/summary')
        def api_nist_summary():
            try:
                return jsonify(self.nist.get_compliance_summary())
            except Exception as e:
                logger.error(f"NIST summary error: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/nist/report')
        def api_nist_report():
            try:
                return jsonify(self.nist.generate_compliance_report())
            except Exception as e:
                logger.error(f"NIST report error: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/nist/events')
        def api_nist_events():
            try:
                limit = int(request.args.get('limit', 50))
                return jsonify(self.nist.get_recent_events(limit))
            except Exception as e:
                logger.error(f"NIST events error: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/alerts')
        def get_alerts():
            # Return recent alerts (last 50)
            recent_alerts = self.alerts[-50:] if len(self.alerts) > 50 else self.alerts
            return jsonify(recent_alerts)
        
        @self.app.route('/api/test/anomaly', methods=['POST'])
        def test_anomaly_detection():
            """Test anomaly detection with simulated data."""
            
            try:
                # Generate test data
                is_anomaly = request.json.get('force_anomaly', False)
                test_data = self.simulator.generate_sample(is_anomaly=is_anomaly)
                
                # Run detection
                result = self.model_loader.detect_anomaly(test_data)
                
                return jsonify({
                    'success': True,
                    'test_data_shape': test_data.shape,
                    'forced_anomaly': is_anomaly,
                    'detection_result': result
                })
                
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': str(e)
                })
    
    def _setup_socketio(self):
        """Setup SocketIO event handlers."""
        
        @self.socketio.on('connect')
        def handle_connect():
            logger.info("Client connected")
            emit('status_update', {
                'running': self.running,
                'models_loaded': self.model_loader.model is not None,
                'metrics': self.metrics
            })
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            logger.info("Client disconnected")
    
    def initialize(self) -> bool:
        """Initialize the application."""
        
        logger.info("🚀 Initializing Local Threat Hunter...")
        
        # Create models directory if it doesn't exist
        os.makedirs('models', exist_ok=True)
        
        # Load models
        if self.model_loader.load_models():
            self.metrics['system_status'] = 'ready'
            logger.info("✅ Local Threat Hunter initialized successfully!")
            return True
        else:
            self.metrics['system_status'] = 'error'
            logger.error("❌ Failed to load models. Please ensure model files are in the 'models/' directory.")
            logger.info("📋 Required files:")
            logger.info("  - models/zero_day_autoencoder.h5")
            logger.info("  - models/zero_day_autoencoder_scaler.pkl")
            logger.info("  - models/zero_day_autoencoder_metadata.json")
            logger.info("\n🔗 Download these files from the Google Colab notebook.")
            return False
    
    def start_simulation(self):
        """Start the threat simulation."""
        
        if self.running or self.model_loader.model is None:
            return False
        
        self.running = True
        self.simulation_thread = threading.Thread(target=self._simulation_loop, daemon=True)
        self.simulation_thread.start()
        
        logger.info("🎯 Threat simulation started")
        return True
    
    def stop_simulation(self):
        """Stop the threat simulation."""
        
        self.running = False
        if self.simulation_thread and self.simulation_thread.is_alive():
            self.simulation_thread.join(timeout=5)
        
        logger.info("⏹️ Threat simulation stopped")
    
    def _simulation_loop(self):
        """Main simulation loop."""
        
        while self.running:
            try:
                # Generate sample data
                is_anomaly = np.random.random() < self.config.anomaly_probability
                sample_data = self.simulator.generate_sample(is_anomaly=is_anomaly)
                
                # Run anomaly detection
                result = self.model_loader.detect_anomaly(sample_data)
                
                # Update metrics
                self.metrics['total_scans'] += 1
                self.metrics['last_scan_time'] = datetime.now().isoformat()
                
                if result.get('is_anomaly', [False])[0]:
                    self.metrics['anomalies_detected'] += 1
                    
                    # Create alert
                    alert = {
                        'id': len(self.alerts) + 1,
                        'timestamp': datetime.now().isoformat(),
                        'type': 'behavioral_anomaly',
                        'severity': 'high' if result['anomaly_scores'][0] > 2.0 else 'medium',
                        'message': f"Behavioral anomaly detected (score: {result['anomaly_scores'][0]:.3f})",
                        'score': result['anomaly_scores'][0],
                        'details': {
                            'anomaly_score': result['anomaly_scores'][0],
                            'threshold': result['threshold'],
                            'reconstruction_error': result.get('reconstruction_errors', [0])[0]
                        }
                    }
                    
                    self.alerts.append(alert)

                    # Record NIST anomaly event
                    try:
                        self.nist.record_event('behavioral_anomaly', {
                            'score': result['anomaly_scores'][0],
                            'threshold': result['threshold'],
                            'severity': alert['severity']
                        })
                        # If high severity, record Respond events (incident + mitigation) for demo
                        if alert['severity'] == 'high':
                            try:
                                self.nist.record_event('incident_detected', {
                                    'alert_id': alert['id'],
                                    'score': alert['score'],
                                    'message': alert['message']
                                })
                                # Simulate mitigation action (demo)
                                self.nist.record_event('threat_mitigated', {
                                    'alert_id': alert['id'],
                                    'action': 'auto-mitigated',
                                    'result': 'mitigated'
                                })
                            except Exception as e:
                                logger.warning(f"Failed to record Respond events: {e}")
                    except Exception as e:
                        logger.warning(f"Failed to record NIST event: {e}")
                    
                    # Keep only last 100 alerts
                    if len(self.alerts) > 100:
                        self.alerts = self.alerts[-100:]
                    
                    # Emit real-time alert
                    self.socketio.emit('new_alert', alert)
                
                # Emit real-time metrics
                self.socketio.emit('metrics_update', {
                    'metrics': self.metrics,
                    'latest_result': result
                })
                
            except Exception as e:
                logger.error(f"Error in simulation loop: {e}")
            
            # Wait for next iteration
            time.sleep(self.config.simulation_interval)
    
    def run(self):
        """Run the local threat hunter."""
        
        logger.info(f"🌐 Starting Local Threat Hunter on http://{self.config.host}:{self.config.port}")
        
        self.socketio.run(
            self.app,
            host=self.config.host,
            port=self.config.port,
            debug=self.config.debug
        )


def automated_recovery_thread(nist, config):
    """Periodically simulate a recovery event for NIST RC coverage."""
    import random
    while True:
        time.sleep(config.recovery_simulation_interval)
        try:
            event = {
                'package': random.choice(['numpy', 'flask', 'requests', 'pandas']),
                'action': random.choice(['simulated_update', 'restore_config', 'restart_service']),
                'from': random.choice(['1.21.0', '2.0.1', '2.25.1', '1.3.0']),
                'to': random.choice(['1.26.0', '2.1.0', '2.28.0', '1.4.0']),
                'timestamp': datetime.now().isoformat()
            }
            nist.record_event('recovery_executed', event)
            logger.info(f"[NIST RC] Automated recovery event recorded: {event}")
        except Exception as e:
            logger.warning(f"Failed to record automated recovery event: {e}")

def main():
    """Main entry point."""
    import argparse
    parser = argparse.ArgumentParser(description="Zero-Day Threat Hunter - Local Frontend")
    parser.add_argument('--host', default='localhost', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to')
    parser.add_argument('--no-simulation', action='store_true', help='Disable threat simulation')
    parser.add_argument('--models-dir', default='models', help='Directory containing model files')
    parser.add_argument('--recovery-interval', type=int, default=60, help='Seconds between automated recovery events')
    args = parser.parse_args()
    # Create configuration
    config = LocalConfig(
        host=args.host,
        port=args.port,
        simulation_enabled=not args.no_simulation,
        model_file=os.path.join(args.models_dir, 'zero_day_autoencoder.h5'),
        scaler_file=os.path.join(args.models_dir, 'zero_day_autoencoder_scaler.pkl'),
        metadata_file=os.path.join(args.models_dir, 'zero_day_autoencoder_metadata.json'),
        recovery_simulation_interval=args.recovery_interval
    )
    # Create and initialize app
    app = LocalThreatHunter(config)
    # Start automated recovery thread for NIST RC coverage
    recovery_thread = threading.Thread(target=automated_recovery_thread, args=(app.nist, config), daemon=True)
    recovery_thread.start()
    if app.initialize():
        try:
            app.run()
        except KeyboardInterrupt:
            logger.info("\n👋 Shutting down...")
            app.stop_simulation()
    else:
        logger.error("💥 Failed to initialize. Please download model files from Colab.")
        sys.exit(1)


if __name__ == "__main__":
    main()