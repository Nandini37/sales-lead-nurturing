import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { campaignsAPI } from '../api/campaigns';
import ConversationViewer from '../components/ConversationViewer';
import './CampaignDashboard.css';

const CampaignDashboard = () => {
  const { campaignId } = useParams();
  const navigate = useNavigate();
  const [campaign, setCampaign] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [selectedLead, setSelectedLead] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [sending, setSending] = useState(false);

  useEffect(() => {
    loadCampaignData();
  }, [campaignId]);

  const loadCampaignData = async () => {
    try {
      setLoading(true);
      const [campaignRes, metricsRes] = await Promise.all([
        campaignsAPI.get(campaignId),
        campaignsAPI.getMetrics(campaignId),
      ]);

      if (campaignRes.status === 'success') {
        setCampaign(campaignRes.data);
      }
      if (metricsRes) {
        setMetrics(metricsRes);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load campaign data');
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessages = async () => {
    if (!window.confirm('Send personalized messages to all campaign leads?')) {
      return;
    }

    setSending(true);
    try {
      const response = await campaignsAPI.sendMessages(campaignId);
      if (response.status === 'success') {
        alert(`Successfully sent ${response.data.sent_count} messages!`);
        loadCampaignData();
      } else {
        setError(response.message || 'Failed to send messages');
      }
    } catch (err) {
      setError(err.response?.data?.message || 'An error occurred');
    } finally {
      setSending(false);
    }
  };

  const handleExecuteCampaign = async () => {
    if (!window.confirm('Execute complete campaign workflow?')) {
      return;
    }

    setSending(true);
    try {
      const response = await campaignsAPI.execute(campaignId);
      if (response.status === 'success') {
        alert('Campaign executed successfully!');
        loadCampaignData();
      } else {
        setError(response.message || 'Failed to execute campaign');
      }
    } catch (err) {
      setError(err.response?.data?.message || 'An error occurred');
    } finally {
      setSending(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading campaign data...</div>;
  }

  if (error && !campaign) {
    return <div className="error-container">{error}</div>;
  }

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <h1>Campaign Dashboard</h1>
        <div className="header-actions">
          <button onClick={() => navigate('/dashboard')} className="secondary-button">
            Back to Dashboard
          </button>
        </div>
      </div>

      {campaign && (
        <div className="campaign-info">
          <h2>{campaign.name}</h2>
          <p>{campaign.description || 'No description'}</p>
          <div className="campaign-details">
            <span>Project: {campaign.campaign_project}</span>
            <span>Channel: {campaign.message_channel}</span>
            <span>Status: {campaign.status}</span>
          </div>
        </div>
      )}

      {error && <div className="error-message">{error}</div>}

      {metrics && (
        <div className="metrics-section">
          <h2>Campaign Metrics</h2>
          <div className="metrics-grid">
            <div className="metric-card">
              <div className="metric-label">Leads Shortlisted</div>
              <div className="metric-value">{metrics.leads_shortlisted || 0}</div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Messages Sent</div>
              <div className="metric-value">{metrics.messages_sent || 0}</div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Leads Responded</div>
              <div className="metric-value">{metrics.unique_leads_responded || 0}</div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Goals Achieved</div>
              <div className="metric-value">{metrics.unique_leads_goal_achieved || 0}</div>
            </div>
          </div>
        </div>
      )}

      <div className="actions-section">
        <button
          onClick={handleSendMessages}
          disabled={sending}
          className="primary-button"
        >
          {sending ? 'Sending...' : 'Send Messages to Leads'}
        </button>
        <button
          onClick={handleExecuteCampaign}
          disabled={sending}
          className="primary-button"
        >
          {sending ? 'Executing...' : 'Execute Campaign Workflow'}
        </button>
      </div>

      {selectedLead && (
        <ConversationViewer
          lead={selectedLead}
          campaignId={campaignId}
          onClose={() => setSelectedLead(null)}
        />
      )}
    </div>
  );
};

export default CampaignDashboard;

