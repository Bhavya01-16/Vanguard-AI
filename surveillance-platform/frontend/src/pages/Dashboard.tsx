import React, { useState, useEffect } from 'react';
import SurveillanceMap from '../components/SurveillanceMap';
import { getCameras, searchPerson, uploadVideo, seedDemoData, simulateVideoUpload } from '../services/api';

const Dashboard: React.FC = () => {
  const [cameras, setCameras] = useState<any[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [personPath, setPersonPath] = useState<any[]>([]);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [selectedCameraId, setSelectedCameraId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');
  const [activeIngestTab, setActiveIngestTab] = useState<'simulate' | 'upload'>('simulate');
  const [demoScenario, setDemoScenario] = useState('P1001');

  useEffect(() => {
    fetchCameras();
  }, []);

  const fetchCameras = async () => {
    try {
      const data = await getCameras();
      setCameras(data);
      if (data.length > 0 && !selectedCameraId) setSelectedCameraId(data[0].camera_id);
    } catch (err) {
      console.error('Failed to fetch cameras', err);
    }
  };

  const toggleTheme = () => {
    const newTheme = theme === 'dark' ? 'light' : 'dark';
    setTheme(newTheme);
    if (newTheme === 'light') {
      document.body.classList.add('light-theme');
    } else {
      document.body.classList.remove('light-theme');
    }
  };

  const handleSeedDemo = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await seedDemoData();
      alert(res.message);
      await fetchCameras();
      setSearchQuery('P1001'); // Auto-fill search to guide user
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || 'Seeding simulation data failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery) return;
    
    setLoading(true);
    setError('');
    try {
      const result = await searchPerson(searchQuery);
      setPersonPath(result.locations);
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || 'Person ID not found. Tip: Try seeding demo data and searching "P1001"');
      setPersonPath([]);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile || !selectedCameraId) return;
    
    setLoading(true);
    try {
      await uploadVideo(selectedCameraId, uploadFile);
      alert('Custom video uploaded and is now processing in the background!');
      setUploadFile(null);
    } catch (err) {
      console.error(err);
      alert('Upload failed');
    } finally {
      setLoading(false);
    }
  };

  const handleSimulateUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCameraId) {
      alert('Please select a camera (or click "Seed Demo Environment" to generate cameras first).');
      return;
    }
    
    setLoading(true);
    try {
      const res = await simulateVideoUpload(selectedCameraId, demoScenario);
      alert(res.message || 'Simulation task triggered successfully!');
    } catch (err: any) {
      console.error(err);
      alert(err.response?.data?.detail || 'Simulation trigger failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header>
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{marginRight: '0.2rem'}}>
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
            <circle cx="9" cy="9" r="2"></circle>
            <path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"></path>
          </svg>
          Vanguard AI
        </h1>
        <button className="theme-toggle-btn" onClick={toggleTheme}>
          {theme === 'dark' ? (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="5"></circle>
                <line x1="12" y1="1" x2="12" y2="3"></line>
                <line x1="12" y1="21" x2="12" y2="23"></line>
                <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
                <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
                <line x1="1" y1="12" x2="3" y2="12"></line>
                <line x1="21" y1="12" x2="23" y2="12"></line>
                <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
                <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
              </svg>
              Light Mode
            </>
          ) : (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
              </svg>
              Dark Mode
            </>
          )}
        </button>
      </header>
      
      <main className="main-content">
        <aside className="sidebar">
          
          {/* Quick Demo seeding card */}
          <div className="glass-card demo-section">
            <h3>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
                <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
                <line x1="12" y1="22.08" x2="12" y2="12"></line>
              </svg>
              Simulation Control
            </h3>
            <p>Don't have videos? Seed the database with ready-to-use cameras, videos, and multi-camera person tracks instantly.</p>
            <button className="btn-secondary" onClick={handleSeedDemo} disabled={loading}>
              Seed Demo Environment
            </button>
          </div>

          {/* Search card */}
          <div className="glass-card search-section">
            <h3>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="11" cy="11" r="8"></circle>
                <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
              </svg>
              Search & ReID Trace
            </h3>
            <p>Enter a global Person ID (e.g. <strong>P1001</strong>) to trace their coordinates chronologically across active cameras.</p>
            <form onSubmit={handleSearch} className="input-group">
              <input 
                type="text" 
                placeholder="e.g. P1001" 
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
              />
              <button type="submit" disabled={loading}>
                {loading ? 'Searching...' : 'Trace Path'}
              </button>
            </form>
            {error && <div className="alert-message" style={{borderColor: '#ef4444', color: 'var(--text-primary)'}}>{error}</div>}
            
            {personPath.length > 0 && (
              <div className="search-results">
                <h4>Chronological Detections</h4>
                {personPath.map((loc, idx) => (
                  <div key={idx} className="path-node">
                    <span style={{fontSize: '1rem'}}>📍</span>
                    <div className="path-node-info">
                      <span className="path-node-title">{loc.camera_name}</span>
                      <span className="path-node-time">
                        {new Date(loc.start_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Ingestion card with simulated and upload options */}
          <div className="glass-card upload-section">
            <h3>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
              </svg>
              Video Ingestion
            </h3>
            
            <div className="demo-tabs">
              <button 
                type="button"
                className={`demo-tab-btn ${activeIngestTab === 'simulate' ? 'active' : ''}`}
                onClick={() => setActiveIngestTab('simulate')}
              >
                Simulate Video
              </button>
              <button 
                type="button"
                className={`demo-tab-btn ${activeIngestTab === 'upload' ? 'active' : ''}`}
                onClick={() => setActiveIngestTab('upload')}
              >
                Upload File
              </button>
            </div>

            {activeIngestTab === 'simulate' ? (
              <form onSubmit={handleSimulateUpload} className="input-group">
                <label>Target Camera</label>
                <select 
                  value={selectedCameraId} 
                  onChange={e => setSelectedCameraId(e.target.value)}
                >
                  {cameras.length === 0 && <option value="">(No Cameras. Seed DB first)</option>}
                  {cameras.map(c => (
                    <option key={c.camera_id} value={c.camera_id}>{c.camera_name}</option>
                  ))}
                </select>

                <label>Example Video Scenario</label>
                <select 
                  value={demoScenario} 
                  onChange={e => setDemoScenario(e.target.value)}
                >
                  <option value="P1001">Entrance Clip (Contains Person P1001)</option>
                  <option value="P1002">Courtyard Clip (Contains Person P1002)</option>
                  <option value="NEW">New Clip (Contains Unknown Person)</option>
                </select>

                <button type="submit" disabled={loading || cameras.length === 0}>
                  {loading ? 'Simulating...' : 'Run Simulated Ingest'}
                </button>
              </form>
            ) : (
              <form onSubmit={handleUpload} className="input-group">
                <label>Select Camera</label>
                <select 
                  value={selectedCameraId} 
                  onChange={e => setSelectedCameraId(e.target.value)}
                >
                  {cameras.length === 0 && <option value="">(No Cameras. Seed DB first)</option>}
                  {cameras.map(c => (
                    <option key={c.camera_id} value={c.camera_id}>{c.camera_name}</option>
                  ))}
                </select>
                
                <label>Video File</label>
                <input 
                  type="file" 
                  accept="video/*"
                  onChange={e => e.target.files && setUploadFile(e.target.files[0])}
                />
                <button type="submit" disabled={!uploadFile || loading}>
                  {loading ? 'Uploading...' : 'Upload & Process'}
                </button>
              </form>
            )}
          </div>
          
        </aside>
        
        <SurveillanceMap cameras={cameras} personPath={personPath} theme={theme} />
      </main>
    </div>
  );
};

export default Dashboard;
