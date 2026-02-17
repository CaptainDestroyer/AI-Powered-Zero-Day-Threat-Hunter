# 🛡️ Zero-Day Threat Hunter - Local Demo Setup

## Overview
This guide shows you how to:
1. **Train AI models in Google Colab** (free GPU access)
2. **Run a lightweight local frontend** that uses the pre-trained models
3. **Experience real-time threat detection** without complex system monitoring

---

## 🚀 Quick Start Guide

### Step 1: Train Models in Google Colab

1. **Open the Colab notebook:**
   - Upload `Zero_Day_Threat_Hunter_Colab.ipynb` to Google Colab
   - Or create a new notebook and copy the content

2. **Run all cells in order:**
   ```python
   # The notebook will:
   # - Install dependencies
   # - Generate synthetic behavioral data
   # - Train an autoencoder neural network
   # - Export trained models for download
   ```

3. **Download model files:**
   - `zero_day_autoencoder.h5` (trained model)
   - `zero_day_autoencoder_scaler.pkl` (data normalizer)
   - `zero_day_autoencoder_metadata.json` (model config)
   - `model_loader.py` (helper class)

### Step 2: Setup Local Environment

1. **Create project directory:**
   ```bash
   mkdir zero-day-hunter-local
   cd zero-day-hunter-local
   ```

2. **Copy local files:**
   ```bash
   # Copy these files to your project directory:
   # - local_frontend.py
   # - requirements_local.txt
   # - templates/local_dashboard.html
   ```

3. **Create models directory:**
   ```bash
   mkdir models
   # Place the downloaded model files here:
   # models/zero_day_autoencoder.h5
   # models/zero_day_autoencoder_scaler.pkl
   # models/zero_day_autoencoder_metadata.json
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements_local.txt
   ```

### Step 3: Run Local Frontend

1. **Start the application:**
   ```bash
   python local_frontend.py
   ```

2. **Access the dashboard:**
   ```
   http://localhost:5000
   ```

3. **Features available:**
   - ✅ Real-time anomaly detection simulation
   - ✅ Interactive threat testing
   - ✅ Vulnerability scanning (OSV.dev)
   - ✅ Live charts and alerts
   - ✅ No complex system monitoring required

---

## 📁 Project Structure

```
zero-day-hunter-local/
├── local_frontend.py           # Main application
├── requirements_local.txt      # Dependencies
├── models/                     # Downloaded from Colab
│   ├── zero_day_autoencoder.h5
│   ├── zero_day_autoencoder_scaler.pkl
│   └── zero_day_autoencoder_metadata.json
└── templates/
    └── local_dashboard.html    # Web interface
```

---

## 🎯 Features Explained

### 🤖 AI-Powered Anomaly Detection
- **Pre-trained autoencoder** detects behavioral anomalies
- **Real-time simulation** generates test data
- **Interactive testing** - force anomalies or normal behavior
- **Visual charts** show anomaly scores vs. thresholds

### 🔍 Vulnerability Scanning
- **OSV.dev integration** checks common Python packages
- **Real vulnerability data** from open-source databases
- **No API keys required** - uses public OSV API

### 📊 Live Dashboard
- **Real-time updates** via WebSocket connections
- **Bootstrap 5 UI** with dark theme
- **Responsive design** works on desktop and mobile
- **Toast notifications** for important events

---

## ⚙️ Configuration Options

### Command Line Arguments
```bash
# Custom host and port
python local_frontend.py --host 0.0.0.0 --port 8080

# Disable threat simulation
python local_frontend.py --no-simulation

# Custom models directory
python local_frontend.py --models-dir /path/to/models
```

### Environment Variables
```bash
# Optional: Set custom API endpoints
export OSV_API_URL="https://api.osv.dev/v1/"
```

---

## 🧪 Testing the System

### 1. Start Monitoring
- Click "Start Monitoring" to begin threat simulation
- Watch real-time anomaly scores in the chart
- Alerts appear when anomalies are detected

### 2. Manual Testing
- **Test Normal**: Generates normal behavioral data
- **Test Anomaly**: Forces anomalous behavior detection
- Results appear instantly in charts and alerts

### 3. Vulnerability Scanning
- Click "Scan Common Packages" 
- Scans popular Python packages for known vulnerabilities
- Results show package security status

---

## 🔧 Troubleshooting

### Model Files Not Found
```
Error: Missing model files: ['models/zero_day_autoencoder.h5', ...]
```
**Solution:** Download model files from Colab and place in `models/` directory

### TensorFlow Issues
```
Error: Could not load dynamic library 'libcudart.so.11.0'
```
**Solution:** This is normal - TensorFlow will use CPU instead of GPU

### Port Already in Use
```
Error: [Errno 48] Address already in use
```
**Solution:** Use different port: `python local_frontend.py --port 8080`

### Connection Issues
- Check firewall settings
- Try `localhost` instead of `0.0.0.0`
- Ensure no other applications use the same port

---

## 📈 Performance Notes

### System Requirements
- **RAM**: 4GB minimum (8GB recommended)
- **CPU**: Any modern processor
- **GPU**: Not required (models run on CPU)
- **Network**: Internet connection for vulnerability scanning

### Model Size
- **Autoencoder**: ~2MB compressed
- **Scaler**: ~10KB
- **Metadata**: ~1KB
- **Total**: Under 3MB for all model files

---

## 🎨 Customization

### Modify Simulation Parameters
Edit `local_frontend.py`:
```python
config = LocalConfig(
    simulation_interval=5,      # Seconds between scans
    anomaly_probability=0.1,    # 10% chance of anomaly
    # ... other settings
)
```

### Add New Vulnerability Sources
Extend the `OSVScanner` class to include additional APIs:
```python
def scan_with_nvd(self, cve_id):
    # Add NVD integration
    pass
```

### Custom UI Themes
Modify CSS variables in `local_dashboard.html`:
```css
:root {
    --primary-bg: #your-color;
    --accent-color: #your-accent;
}
```

---

## 🚀 What's Next?

### Production Deployment
For real-world use, consider:
- **Full system monitoring** (use `main.py`)
- **Database integration** for alert storage
- **User authentication** and access controls
- **Container deployment** with Docker

### Advanced Features
- **Custom model training** with your own data
- **Multi-source vulnerability scanning**
- **SOAR integration** for automated response
- **Advanced behavioral analytics**

---

## 💡 Tips for Best Results

1. **Train with real data**: Replace synthetic data with actual system logs
2. **Tune thresholds**: Adjust anomaly detection sensitivity
3. **Regular retraining**: Update models with new behavioral patterns
4. **Monitor performance**: Track false positives/negatives
5. **Combine approaches**: Use multiple detection methods

---

## 🛡️ NIST Cybersecurity Framework Integration

This app includes a demo implementation of the NIST CSF functions:
- **Identify**: Asset and risk mapping
- **Detect**: Behavioral anomaly and vulnerability detection
- **Respond**: Incident detection and mitigation (simulated)
- **Recover**: Recovery actions (simulated)

### Recovery Feature
- The **Recover** function is demonstrated by recording and reporting simulated recovery events (e.g., package updates after a threat is detected).
- Recovery events are visible in the dashboard and included in the compliance report.
- To test recovery, run `test_nist.py` or trigger events in the dashboard.

### How it works
- Events are mapped to NIST functions in `nist_framework.py`.
- The backend records Respond/Recover events for demo purposes.
- The dashboard UI displays function coverage and recommendations.

---

## 🎉 Success!

You now have a fully functional AI-powered threat detection system running locally! 

The system demonstrates:
- ✅ **Machine learning anomaly detection**
- ✅ **Real-time behavioral monitoring simulation**  
- ✅ **Vulnerability assessment capabilities**
- ✅ **Professional web interface**
- ✅ **Scalable architecture for production use**

Perfect for demos, learning, and prototyping advanced cybersecurity solutions! 🛡️