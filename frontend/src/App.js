nano frontend/src/App.jsimport React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [statistics, setStatistics] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [formData, setFormData] = useState({
    'Number of Services': '',
    'Number of Medicare Beneficiaries': '',
    'Number of Distinct Medicare Beneficiary/Per Day Services': '',
    'Average Medicare Allowed Amount': '',
    'Average Submitted Charge Amount': '',
    'Average Medicare Payment Amount': '',
    'Average Medicare Standardized Amount': '',
    'Medicare Participation Indicator': 'Y',
    'Place of Service': 'F',
    'HCPCS Drug Indicator': 'N'
  });

  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

  useEffect(() => {
    checkBackend();
  }, []);

  const checkBackend = async () => {
    try {
      await axios.get(`${API_URL}/health`);
      console.log('Backend is connected');
    } catch (error) {
      console.error('Backend connection failed');
    }
  };

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setMessage('');
    setPrediction(null);
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    
    if (!file) {
      setMessage('Please select a file first');
      return;
    }

    setLoading(true);
    setMessage('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      setMessage(`✓ ${response.data.message} - ${response.data.records} records loaded`);
      fetchStatistics();
    } catch (error) {
      setMessage(`✗ Error: ${error.response?.data?.error || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleTrain = async () => {
    setLoading(true);
    setMessage('Training model... This may take a moment.');

    try {
      const response = await axios.post(`${API_URL}/train`);
      
      setMessage(
        `✓ Model trained successfully!\n` +
        `Total records: ${response.data.total_records}\n` +
        `Fraudulent detected: ${response.data.fraudulent_detected} (${response.data.fraud_percentage.toFixed(2)}%)\n` +
        `Normal detected: ${response.data.normal_detected}`
      );
      
      fetchStatistics();
    } catch (error) {
      setMessage(`✗ Error: ${error.response?.data?.error || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const fetchStatistics = async () => {
    try {
      const response = await axios.get(`${API_URL}/statistics`);
      setStatistics(response.data);
    } catch (error) {
      console.error('Failed to fetch statistics');
    }
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);
    setPrediction(null);

    try {
      const response = await axios.post(`${API_URL}/predict`, formData);
      setPrediction(response.data);
    } catch (error) {
      setMessage(`✗ Error: ${error.response?.data?.error || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🏥 Healthcare Fraud Detection System</h1>
        <p>Machine Learning-based Provider Fraud Analysis</p>
      </header>

      <div className="container">
        {/* Statistics Panel */}
        {statistics && (
          <div className="stats-panel">
            <h3>📊 System Statistics</h3>
            <div className="stats-grid">
              <div className="stat-box">
                <div className="stat-label">Total Records</div>
                <div className="stat-value">{statistics.total_records}</div>
              </div>
              <div className="stat-box">
                <div className="stat-label">Model Status</div>
                <div className="stat-value">
                  {statistics.model_trained ? '✓ Trained' : '✗ Not Trained'}
                </div>
              </div>
              {statistics.model_trained && (
                <>
                  <div className="stat-box fraud">
                    <div className="stat-label">Fraudulent</div>
                    <div className="stat-value">{statistics.fraudulent_count}</div>
                  </div>
                  <div className="stat-box normal">
                    <div className="stat-label">Normal</div>
                    <div className="stat-value">{statistics.normal_count}</div>
                  </div>
                </>
              )}
            </div>
          </div>
        )}

        {/* Step 1: Upload Data */}
        <div className="section">
          <h2>Step 1: Upload Training Data</h2>
          <form onSubmit={handleUpload} className="upload-form">
            <input
              type="file"
              onChange={handleFileChange}
              accept=".csv"
              disabled={loading}
            />
            <button type="submit" disabled={loading || !file}>
              {loading ? 'Uploading...' : 'Upload CSV'}
            </button>
          </form>
        </div>

        {/* Step 2: Train Model */}
        <div className="section">
          <h2>Step 2: Train the Model</h2>
          <button
            onClick={handleTrain}
            disabled={loading || !statistics}
            className="train-button"
          >
            {loading ? 'Training...' : 'Train Fraud Detection Model'}
          </button>
        </div>

        {/* Message Display */}
        {message && (
          <div className={`message ${message.includes('✗') ? 'error' : 'success'}`}>
            <pre>{message}</pre>
          </div>
        )}

        {/* Step 3: Make Predictions */}
        {statistics?.model_trained && (
          <div className="section">
            <h2>Step 3: Predict Fraud</h2>
            <form onSubmit={handlePredict} className="predict-form">
              <div className="form-grid">
                <div className="form-group">
                  <label>Number of Services:</label>
                  <input
                    type="number"
                    name="Number of Services"
                    value={formData['Number of Services']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Number of Medicare Beneficiaries:</label>
                  <input
                    type="number"
                    name="Number of Medicare Beneficiaries"
                    value={formData['Number of Medicare Beneficiaries']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Beneficiary/Per Day Services:</label>
                  <input
                    type="number"
                    name="Number of Distinct Medicare Beneficiary/Per Day Services"
                    value={formData['Number of Distinct Medicare Beneficiary/Per Day Services']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Average Medicare Allowed Amount ($):</label>
                  <input
                    type="number"
                    step="0.01"
                    name="Average Medicare Allowed Amount"
                    value={formData['Average Medicare Allowed Amount']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Average Submitted Charge Amount ($):</label>
                  <input
                    type="number"
                    step="0.01"
                    name="Average Submitted Charge Amount"
                    value={formData['Average Submitted Charge Amount']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Average Medicare Payment Amount ($):</label>
                  <input
                    type="number"
                    step="0.01"
                    name="Average Medicare Payment Amount"
                    value={formData['Average Medicare Payment Amount']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Average Medicare Standardized Amount ($):</label>
                  <input
                    type="number"
                    step="0.01"
                    name="Average Medicare Standardized Amount"
                    value={formData['Average Medicare Standardized Amount']}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Medicare Participation:</label>
                  <select
                    name="Medicare Participation Indicator"
                    value={formData['Medicare Participation Indicator']}
                    onChange={handleInputChange}
                  >
                    <option value="Y">Yes</option>
                    <option value="N">No</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Place of Service:</label>
                  <select
                    name="Place of Service"
                    value={formData['Place of Service']}
                    onChange={handleInputChange}
                  >
                    <option value="F">Facility</option>
                    <option value="O">Office</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>HCPCS Drug Indicator:</label>
                  <select
                    name="HCPCS Drug Indicator"
                    value={formData['HCPCS Drug Indicator']}
                    onChange={handleInputChange}
                  >
                    <option value="N">No</option>
                    <option value="Y">Yes</option>
                  </select>
                </div>
              </div>

              <button type="submit" disabled={loading} className="predict-button">
                {loading ? 'Analyzing...' : 'Predict Fraud Risk'}
              </button>
            </form>

            {/* Prediction Result */}
            {prediction && (
              <div className={`prediction-result ${prediction.is_fraud ? 'fraud-detected' : 'normal'}`}>
                <h3>Prediction Result</h3>
                <div className="result-grid">
                  <div className="result-item">
                    <strong>Status:</strong>
                    <span className={prediction.is_fraud ? 'fraud-badge' : 'normal-badge'}>
                      {prediction.risk_level}
                    </span>
                  </div>
                  <div className="result-item">
                    <strong>Fraud Detected:</strong>
                    <span>{prediction.is_fraud ? 'YES ⚠️' : 'NO ✓'}</span>
                  </div>
                  <div className="result-item">
                    <strong>Anomaly Score:</strong>
                    <span>{prediction.anomaly_score.toFixed(4)}</span>
                  </div>
                  <div className="result-item">
                    <strong>Confidence:</strong>
                    <span>{prediction.confidence.toFixed(4)}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <footer className="App-footer">
        <p>Healthcare Fraud Detection System | Machine Learning Project</p>
      </footer>
    </div>
  );
}

export default App;import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [message, setMessage] = useState('');

  return (
    <div className="App">
      <h1>Healthcare Fraud Detection</h1>
      <p>⚠️ Replace this file with the full App.js from artifacts</p>
    </div>
  );
}

export default App;
