import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { campaignsAPI } from '../api/campaigns';
import './CampaignSetup.css';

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

const CampaignSetup = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    campaign_project: '',
    message_channel: 'Email',
    sales_offer_details: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    // Get shortlisted leads count from navigation state
    if (location.state?.leadCount) {
      setFormData((prev) => ({
        ...prev,
        name: `Campaign - ${new Date().toLocaleDateString()}`,
      }));
    }
  }, [location]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      // Get shortlisted leads from sessionStorage
      const shortlistedLeads = JSON.parse(sessionStorage.getItem('shortlistedLeads') || '[]');
      const leadIds = shortlistedLeads.map((lead) => lead.id);

      const response = await campaignsAPI.create(formData);
      if (response.status === 'success') {
        const campaignId = response.data.campaign_id;

        // Add leads to campaign
        if (leadIds.length > 0) {
          await campaignsAPI.addLeads(campaignId, leadIds);
        }

        setSuccess('Campaign created successfully!');
        setTimeout(() => {
          navigate(`/campaign/${campaignId}`);
        }, 1500);
      } else {
        setError(response.message || 'Failed to create campaign');
      }
    } catch (err) {
      setError(err.response?.data?.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="campaign-setup-container">
      <div className="campaign-setup-card">
        <h1>Set Campaign Messaging</h1>
        <p className="subtitle">Configure your lead nurturing campaign</p>

        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="name">Campaign Name</label>
            <input
              type="text"
              id="name"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="description">Description (Optional)</label>
            <textarea
              id="description"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={3}
            />
          </div>

          <div className="form-group">
            <label htmlFor="campaign_project">Campaign Project Name</label>
            <select
              id="campaign_project"
              value={formData.campaign_project}
              onChange={(e) => setFormData({ ...formData, campaign_project: e.target.value })}
              required
            >
              <option value="">Select project...</option>
              {PROJECT_OPTIONS.map((project) => (
                <option key={project} value={project}>
                  {project}
                </option>
              ))}
            </select>
            <small>This is the target project you're selling (not the project the lead enquired about)</small>
          </div>

          <div className="form-group">
            <label htmlFor="message_channel">Nurturing Message Channel</label>
            <select
              id="message_channel"
              value={formData.message_channel}
              onChange={(e) => setFormData({ ...formData, message_channel: e.target.value })}
              required
            >
              <option value="Email">Email</option>
              <option value="WhatsApp">WhatsApp</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="sales_offer_details">Sales Offer Details (Optional)</label>
            <textarea
              id="sales_offer_details"
              value={formData.sales_offer_details}
              onChange={(e) => setFormData({ ...formData, sales_offer_details: e.target.value })}
              rows={4}
              placeholder="E.g., Special 10% discount for early buyers. Limited time offer!"
            />
            <small>This will be included in all messages just prior to the call-to-action</small>
          </div>

          <div className="button-group">
            <button
              type="button"
              onClick={() => navigate('/shortlist')}
              className="secondary-button"
            >
              Back to Shortlist
            </button>
            <button type="submit" disabled={loading} className="primary-button">
              {loading ? 'Creating Campaign...' : 'Create Campaign'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CampaignSetup;

