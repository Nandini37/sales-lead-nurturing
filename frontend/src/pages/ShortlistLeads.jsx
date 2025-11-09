import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { leadsAPI } from '../api/leads';
import './ShortlistLeads.css';

const PROJECT_OPTIONS = [
  'Altura',
  'Beachgate by Address',
  'Damac Bay by Cavalli',
  'DLF West Park',
  'Godrej Vistas',
  'Lumina Grand',
  'Sobha Crest',
  'Sobha Waves',
];

const UNIT_TYPE_OPTIONS = [
  'studio',
  '1 bed',
  '2 bed',
  '2 bed w study',
  '3 bed',
  '4 bed',
  'Duplex',
  'Penthouse',
];

const LEAD_STATUS_OPTIONS = [
  'Not Connected',
  'Connected',
  'Visit scheduled',
  'Visit done not purchased',
  'Purchased',
  'Not interested',
];

const ShortlistLeads = () => {
  const navigate = useNavigate();
  const [filters, setFilters] = useState({
    project_enquired: '',
    budget_min: '',
    budget_max: '',
    unit_type: [],
    lead_status: '',
    last_conversation_date_from: '',
    last_conversation_date_to: '',
  });
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const getFilterCount = () => {
    let count = 0;
    if (filters.project_enquired) count++;
    if (filters.budget_min || filters.budget_max) count++;
    if (filters.unit_type.length > 0) count++;
    if (filters.lead_status) count++;
    if (filters.last_conversation_date_from || filters.last_conversation_date_to) count++;
    return count;
  };

  const handleUnitTypeChange = (unitType) => {
    setFilters((prev) => ({
      ...prev,
      unit_type: prev.unit_type.includes(unitType)
        ? prev.unit_type.filter((t) => t !== unitType)
        : [...prev.unit_type, unitType],
    }));
  };

  const handleShortlist = async () => {
    if (getFilterCount() < 2) {
      setError('Please select at least 2 filter criteria');
      return;
    }

    setLoading(true);
    setError('');
    setResults(null);

    try {
      const filterData = {
        ...filters,
        unit_type: filters.unit_type.length > 0 ? filters.unit_type : undefined,
        project_enquired: filters.project_enquired || undefined,
        budget_min: filters.budget_min ? parseFloat(filters.budget_min) : undefined,
        budget_max: filters.budget_max ? parseFloat(filters.budget_max) : undefined,
        lead_status: filters.lead_status || undefined,
        last_conversation_date_from: filters.last_conversation_date_from || undefined,
        last_conversation_date_to: filters.last_conversation_date_to || undefined,
      };

      // Remove undefined values
      Object.keys(filterData).forEach((key) => {
        if (filterData[key] === undefined || filterData[key] === '') {
          delete filterData[key];
        }
      });

      const response = await leadsAPI.shortlist(filterData);
      if (response.status === 'success') {
        setResults(response.data);
      } else {
        setError(response.message || 'Failed to shortlist leads');
      }
    } catch (err) {
      setError(err.response?.data?.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleContinue = () => {
    if (results && results.leads) {
      // Store selected leads in sessionStorage or pass via navigation state
      sessionStorage.setItem('shortlistedLeads', JSON.stringify(results.leads));
      navigate('/campaign-setup', { state: { leadCount: results.count } });
    }
  };

  return (
    <div className="shortlist-container">
      <div className="shortlist-card">
        <h1>Shortlist Leads for Campaign</h1>
        <p className="subtitle">Select at least 2 filter criteria to shortlist leads</p>

        {error && <div className="error-message">{error}</div>}

        <div className="filters-section">
          <div className="filter-group">
            <label>Project Name Enquired</label>
            <select
              value={filters.project_enquired}
              onChange={(e) => setFilters({ ...filters, project_enquired: e.target.value })}
            >
              <option value="">Select project...</option>
              {PROJECT_OPTIONS.map((project) => (
                <option key={project} value={project}>
                  {project}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label>Budget Range</label>
            <div className="budget-range">
              <input
                type="number"
                placeholder="Min"
                value={filters.budget_min}
                onChange={(e) => setFilters({ ...filters, budget_min: e.target.value })}
              />
              <span>to</span>
              <input
                type="number"
                placeholder="Max"
                value={filters.budget_max}
                onChange={(e) => setFilters({ ...filters, budget_max: e.target.value })}
              />
            </div>
          </div>

          <div className="filter-group">
            <label>Unit Type (Multi-select)</label>
            <div className="checkbox-group">
              {UNIT_TYPE_OPTIONS.map((unitType) => (
                <label key={unitType} className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={filters.unit_type.includes(unitType)}
                    onChange={() => handleUnitTypeChange(unitType)}
                  />
                  <span>{unitType}</span>
                </label>
              ))}
            </div>
          </div>

          <div className="filter-group">
            <label>Lead Status</label>
            <select
              value={filters.lead_status}
              onChange={(e) => setFilters({ ...filters, lead_status: e.target.value })}
            >
              <option value="">Select status...</option>
              {LEAD_STATUS_OPTIONS.map((status) => (
                <option key={status} value={status}>
                  {status}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label>Last Conversation Date (Up to past 3 years)</label>
            <div className="date-range">
              <input
                type="date"
                value={filters.last_conversation_date_from}
                onChange={(e) =>
                  setFilters({ ...filters, last_conversation_date_from: e.target.value })
                }
              />
              <span>to</span>
              <input
                type="date"
                value={filters.last_conversation_date_to}
                onChange={(e) =>
                  setFilters({ ...filters, last_conversation_date_to: e.target.value })
                }
              />
            </div>
          </div>
        </div>

        <div className="filter-count">
          Selected criteria: <strong>{getFilterCount()}/5</strong> (minimum 2 required)
        </div>

        <button
          onClick={handleShortlist}
          disabled={loading || getFilterCount() < 2}
          className="primary-button"
        >
          {loading ? 'Shortlisting...' : 'Shortlist Leads'}
        </button>

        {results && (
          <div className="results-section">
            <div className="results-header">
              <h2>Results: {results.count} leads found</h2>
            </div>
            {results.leads && results.leads.length > 0 && (
              <div className="leads-preview">
                <p>Preview of shortlisted leads:</p>
                <ul>
                  {results.leads.slice(0, 5).map((lead) => (
                    <li key={lead.id}>
                      {lead.name} ({lead.email}) - {lead.project_enquired} - {lead.unit_type}
                    </li>
                  ))}
                  {results.leads.length > 5 && (
                    <li>... and {results.leads.length - 5} more leads</li>
                  )}
                </ul>
              </div>
            )}
            <button onClick={handleContinue} className="primary-button">
              Continue to Campaign Setup
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default ShortlistLeads;

