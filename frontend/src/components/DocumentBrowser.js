import React, { useState, useEffect } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const DocumentBrowser = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    category: '',
    document_type: '',
    source: '',
    search: ''
  });
  const [categories, setCategories] = useState([]);
  const [documentTypes, setDocumentTypes] = useState([]);
  const [sources, setSources] = useState([]);
  const [stats, setStats] = useState({});
  const [currentPage, setCurrentPage] = useState(1);
  const [totalDocuments, setTotalDocuments] = useState(0);
  const docsPerPage = 20;

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [filters, currentPage]);

  const loadInitialData = async () => {
    try {
      const [categoriesRes, typesRes, sourcesRes, statsRes] = await Promise.all([
        axios.get(`${API}/categories`),
        axios.get(`${API}/document-types`),
        axios.get(`${API}/sources`),
        axios.get(`${API}/documents/stats`)
      ]);

      setCategories(categoriesRes.data);
      setDocumentTypes(typesRes.data);
      setSources(sourcesRes.data);
      setStats(statsRes.data);
    } catch (error) {
      console.error('Error loading initial data:', error);
    }
  };

  const loadDocuments = async () => {
    setLoading(true);
    try {
      const params = {
        skip: (currentPage - 1) * docsPerPage,
        limit: docsPerPage,
        ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v))
      };

      const response = await axios.get(`${API}/documents`, { params });
      setDocuments(response.data);
      setTotalDocuments(response.data.length);
    } catch (error) {
      console.error('Error loading documents:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
    setCurrentPage(1);
  };

  const handleSearch = () => {
    setCurrentPage(1);
    loadDocuments();
  };

  const clearFilters = () => {
    setFilters({
      category: '',
      document_type: '',
      source: '',
      search: ''
    });
    setCurrentPage(1);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN');
  };

  const getCategoryColor = (category) => {
    const colors = {
      commercial: 'bg-blue-100 text-blue-800',
      residential: 'bg-green-100 text-green-800',
      agricultural: 'bg-yellow-100 text-yellow-800'
    };
    return colors[category] || 'bg-gray-100 text-gray-800';
  };

  const getTypeColor = (type) => {
    const colors = {
      statute: 'bg-purple-100 text-purple-800',
      rule: 'bg-indigo-100 text-indigo-800',
      notification: 'bg-red-100 text-red-800',
      circular: 'bg-orange-100 text-orange-800',
      form: 'bg-pink-100 text-pink-800',
      judgment: 'bg-cyan-100 text-cyan-800'
    };
    return colors[type] || 'bg-gray-100 text-gray-800';
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">
          Maharashtra Property Law Research Platform
        </h1>
        <p className="text-gray-600">
          Comprehensive legal research platform for Maharashtra State property laws and documentation
        </p>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-2xl font-bold text-blue-600">{stats.total_documents || 0}</div>
          <div className="text-gray-600">Total Documents</div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-2xl font-bold text-green-600">{stats.commercial || 0}</div>
          <div className="text-gray-600">Commercial</div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-2xl font-bold text-yellow-600">{stats.residential || 0}</div>
          <div className="text-gray-600">Residential</div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-2xl font-bold text-purple-600">{stats.agricultural || 0}</div>
          <div className="text-gray-600">Agricultural</div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">Search and Filter</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Category</label>
            <select
              value={filters.category}
              onChange={(e) => handleFilterChange('category', e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Categories</option>
              {categories.map(cat => (
                <option key={cat.value} value={cat.value}>{cat.label}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Document Type</label>
            <select
              value={filters.document_type}
              onChange={(e) => handleFilterChange('document_type', e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Types</option>
              {documentTypes.map(type => (
                <option key={type.value} value={type.value}>{type.label}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Source</label>
            <select
              value={filters.source}
              onChange={(e) => handleFilterChange('source', e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Sources</option>
              {sources.map(source => (
                <option key={source.value} value={source.value}>{source.label}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Search Text</label>
            <input
              type="text"
              value={filters.search}
              onChange={(e) => handleFilterChange('search', e.target.value)}
              placeholder="Search in title, description..."
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div className="flex gap-4">
          <button
            onClick={handleSearch}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:ring-2 focus:ring-blue-500"
          >
            Search
          </button>
          <button
            onClick={clearFilters}
            className="px-4 py-2 bg-gray-500 text-white rounded-md hover:bg-gray-600 focus:ring-2 focus:ring-gray-500"
          >
            Clear Filters
          </button>
        </div>
      </div>

      {/* Results */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-xl font-semibold">
            Documents {loading && <span className="text-sm text-gray-500">(Loading...)</span>}
          </h2>
        </div>

        <div className="divide-y divide-gray-200">
          {documents.map((doc) => (
            <div key={doc.id} className="p-6 hover:bg-gray-50">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h3 className="text-lg font-medium text-gray-900 mb-2">{doc.title}</h3>
                  {doc.description && (
                    <p className="text-gray-600 mb-3">{doc.description}</p>
                  )}
                  
                  <div className="flex flex-wrap gap-2 mb-3">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getCategoryColor(doc.category)}`}>
                      {doc.category}
                    </span>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getTypeColor(doc.document_type)}`}>
                      {doc.document_type.replace('_', ' ')}
                    </span>
                    <span className="px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                      {doc.source.replace('_', ' ')}
                    </span>
                  </div>

                  <div className="text-sm text-gray-500">
                    Created: {formatDate(doc.created_at)}
                    {doc.scraped_at && ` • Scraped: ${formatDate(doc.scraped_at)}`}
                  </div>
                </div>

                <div className="flex gap-2 ml-4">
                  {doc.source_url && (
                    <a
                      href={doc.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-3 py-1 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700"
                    >
                      View Source
                    </a>
                  )}
                  <button className="px-3 py-1 bg-gray-600 text-white text-sm rounded-md hover:bg-gray-700">
                    View Details
                  </button>
                </div>
              </div>
            </div>
          ))}

          {documents.length === 0 && !loading && (
            <div className="p-12 text-center text-gray-500">
              <p>No documents found matching your criteria.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DocumentBrowser;