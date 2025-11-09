import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { campaignsAPI } from '../api/campaigns';
import './Dashboard.css';

const Dashboard = () => {
  const navigate = useNavigate();
  const [campaigns, setCampaigns] = useState([]);
  const [selectedCampaignId, setSelectedCampaignId] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadCampaigns();
  }, []);

  const loadCampaigns = async () => {
    try {
      setLoading(true);
      const response = await campaignsAPI.list();
      if (Array.isArray(response)) {
        setCampaigns(response);
        if (response.length > 0 && !selectedCampaignId) {
          setSelectedCampaignId(response[0].id.toString());
        }
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load campaigns');
    } finally {
      setLoading(false);
    }
  };

  const handleCampaignChange = (e) => {
    const campaignId = e.target.value;
    setSelectedCampaignId(campaignId);
    if (campaignId) {
      navigate(`/campaign/${campaignId}`);
    }
  };

  if (loading) {
    return <div className="loading">Loading campaigns...</div>;
  }

  return (
    <div className="dashboard-page">
      <div className="dashboard-header">
        <h1>Lead Nurturing Campaigns</h1>
        <div className="header-actions">
          <button onClick={() => navigate('/shortlist')} className="primary-button">
            Create New Campaign
          </button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="campaign-selector">
        <label htmlFor="campaign-select">Select Campaign:</label>
        <select
          id="campaign-select"
          value={selectedCampaignId}
          onChange={handleCampaignChange}
        >
          <option value="">Select a campaign...</option>
          {campaigns.map((campaign) => (
            <option key={campaign.id} value={campaign.id}>
              {campaign.name} ({campaign.status})
            </option>
          ))}
        </select>
      </div>

      {campaigns.length === 0 && (
        <div className="empty-state">
          <p>No campaigns yet. Create your first campaign to get started!</p>
          <button onClick={() => navigate('/shortlist')} className="primary-button">
            Create Campaign
          </button>
        </div>
      )}

      {selectedCampaignId && (
        <div className="redirect-notice">
          <p>Redirecting to campaign dashboard...</p>
        </div>
      )}
    </div>
  );
};

export default Dashboard;

