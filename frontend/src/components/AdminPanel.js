import React, { useState, useEffect } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AdminPanel = () => {
  const [activeTab, setActiveTab] = useState('upload');
  const [scrapingTasks, setScrapingTasks] = useState([]);
  const [uploadForm, setUploadForm] = useState({
    title: '',
    description: '',
    category: 'residential',
    document_type: 'statute',
    file: null
  });
  const [uploadLoading, setUploadLoading] = useState(false);
  const [scrapingLoading, setScrapingLoading] = useState(false);

  useEffect(() => {
    loadScrapingTasks();
  }, []);

  const loadScrapingTasks = async () => {
    try {
      const response = await axios.get(`${API}/scraping/tasks`);
      setScrapingTasks(response.data);
    } catch (error) {
      console.error('Error loading scraping tasks:', error);
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!uploadForm.file) return;

    setUploadLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', uploadForm.file);
      formData.append('title', uploadForm.title);
      formData.append('description', uploadForm.description);
      formData.append('category', uploadForm.category);
      formData.append('document_type', uploadForm.document_type);

      await axios.post(`${API}/documents/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      alert('Document uploaded successfully!');
      setUploadForm({
        title: '',
        description: '',
        category: 'residential',
        document_type: 'statute',
        file: null
      });
      
      // Reset file input
      document.getElementById('file-upload').value = '';
      
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed: ' + (error.response?.data?.detail || error.message));
    } finally {
      setUploadLoading(false);
    }
  };

  const startScraping = async (source) => {
    setScrapingLoading(true);
    try {
      const sourceUrls = {
        mahabhulekh: 'https://bhulekh.mahabhumi.gov.in',
        igr_maharashtra: 'https://igrmaharashtra.gov.in',
        maharera: 'https://maharera.mahaonline.gov.in'
      };

      await axios.post(`${API}/scraping/start`, {
        source: source,
        target_url: sourceUrls[source] || sourceUrls.mahabhulekh
      });

      alert(`Scraping task started for ${source}!`);
      loadScrapingTasks();
    } catch (error) {
      console.error('Scraping start error:', error);
      alert('Failed to start scraping: ' + (error.response?.data?.detail || error.message));
    } finally {
      setScrapingLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      running: 'bg-blue-100 text-blue-800',
      completed: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Admin Panel</h1>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-8">
        <nav className="flex space-x-8">
          <button
            onClick={() => setActiveTab('upload')}
            className={`py-4 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'upload'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            Upload Documents
          </button>
          <button
            onClick={() => setActiveTab('scraping')}
            className={`py-4 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'scraping'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            Data Scraping
          </button>
        </nav>
      </div>

      {/* Upload Tab */}
      {activeTab === 'upload' && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-6">Upload Legal Document</h2>
          
          <form onSubmit={handleUpload} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Document Title *
              </label>
              <input
                type="text"
                value={uploadForm.title}
                onChange={(e) => setUploadForm({...uploadForm, title: e.target.value})}
                required
                className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                placeholder="Enter document title"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Description
              </label>
              <textarea
                value={uploadForm.description}
                onChange={(e) => setUploadForm({...uploadForm, description: e.target.value})}
                rows={3}
                className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                placeholder="Enter document description"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Category *
                </label>
                <select
                  value={uploadForm.category}
                  onChange={(e) => setUploadForm({...uploadForm, category: e.target.value})}
                  required
                  className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                >
                  <option value="commercial">Commercial</option>
                  <option value="residential">Residential</option>
                  <option value="agricultural">Agricultural</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Document Type *
                </label>
                <select
                  value={uploadForm.document_type}
                  onChange={(e) => setUploadForm({...uploadForm, document_type: e.target.value})}
                  required
                  className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                >
                  <option value="statute">Statute</option>
                  <option value="rule">Rule</option>
                  <option value="notification">Notification</option>
                  <option value="circular">Circular</option>
                  <option value="form">Form</option>
                  <option value="judgment">Judgment</option>
                  <option value="land_record">Land Record</option>
                  <option value="registration_document">Registration Document</option>
                  <option value="rera_document">RERA Document</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Document File *
              </label>
              <input
                id="file-upload"
                type="file"
                onChange={(e) => setUploadForm({...uploadForm, file: e.target.files[0]})}
                required
                accept=".pdf,.doc,.docx,.txt"
                className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              />
              <p className="text-sm text-gray-500 mt-1">
                Supported formats: PDF, DOC, DOCX, TXT (Max 10MB)
              </p>
            </div>

            <button
              type="submit"
              disabled={uploadLoading}
              className="w-full py-3 px-4 bg-blue-600 text-white font-medium rounded-md hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            >
              {uploadLoading ? 'Uploading...' : 'Upload Document'}
            </button>
          </form>
        </div>
      )}

      {/* Scraping Tab */}
      {activeTab === 'scraping' && (
        <div className="space-y-8">
          {/* Scraping Controls */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-6">Start Data Scraping</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <div className="mb-4">
                  <h3 className="font-medium text-gray-900">Mahabhulekh</h3>
                  <p className="text-sm text-gray-600">Land records & 7/12 extracts</p>
                </div>
                <button
                  onClick={() => startScraping('mahabhulekh')}
                  disabled={scrapingLoading}
                  className="w-full py-2 px-4 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
                >
                  Start Scraping
                </button>
              </div>

              <div className="text-center">
                <div className="mb-4">
                  <h3 className="font-medium text-gray-900">IGR Maharashtra</h3>
                  <p className="text-sm text-gray-600">Registration & stamp duty</p>
                </div>
                <button
                  onClick={() => startScraping('igr_maharashtra')}
                  disabled={scrapingLoading}
                  className="w-full py-2 px-4 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                >
                  Start Scraping
                </button>
              </div>

              <div className="text-center">
                <div className="mb-4">
                  <h3 className="font-medium text-gray-900">MahaRERA</h3>
                  <p className="text-sm text-gray-600">Real estate regulations</p>
                </div>
                <button
                  onClick={() => startScraping('maharera')}
                  disabled={scrapingLoading}
                  className="w-full py-2 px-4 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50"
                >
                  Start Scraping
                </button>
              </div>
            </div>
          </div>

          {/* Scraping Tasks */}
          <div className="bg-white rounded-lg shadow">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-xl font-semibold">Scraping Tasks</h2>
            </div>

            <div className="divide-y divide-gray-200">
              {scrapingTasks.map((task) => (
                <div key={task.id} className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium text-gray-900">
                        {task.source.replace('_', ' ').toUpperCase()}
                      </h3>
                      <p className="text-sm text-gray-600 mt-1">
                        {task.target_url}
                      </p>
                      <div className="mt-2 text-sm text-gray-500">
                        Created: {new Date(task.created_at).toLocaleString()}
                        {task.started_at && (
                          <> • Started: {new Date(task.started_at).toLocaleString()}</>
                        )}
                        {task.completed_at && (
                          <> • Completed: {new Date(task.completed_at).toLocaleString()}</>
                        )}
                      </div>
                    </div>

                    <div className="text-right">
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(task.status)}`}>
                        {task.status}
                      </span>
                      <div className="mt-2 text-sm text-gray-600">
                        Found: {task.documents_found} • Processed: {task.documents_processed}
                      </div>
                      {task.error_message && (
                        <div className="mt-1 text-sm text-red-600">
                          Error: {task.error_message}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}

              {scrapingTasks.length === 0 && (
                <div className="p-12 text-center text-gray-500">
                  <p>No scraping tasks found.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminPanel;