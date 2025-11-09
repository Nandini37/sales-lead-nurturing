# Frontend - Lead Nurturing Agent

React frontend application for the Lead Nurturing Workflow AI Agent.

## Features

- **Authentication**: Login and registration with JWT token management
- **Lead Shortlisting**: Filter leads based on multiple criteria (project, budget, unit type, status, dates)
- **Campaign Setup**: Create and configure lead nurturing campaigns
- **Campaign Dashboard**: View metrics and manage campaigns
- **Conversation Viewer**: View AI agent-customer conversation threads

## Tech Stack

- **React 19** - UI framework
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **Axios** - HTTP client for API calls
- **CSS3** - Styling

## Project Structure

```
frontend/
├── src/
│   ├── api/              # API client modules
│   │   ├── client.js    # Axios instance with interceptors
│   │   ├── auth.js       # Authentication API
│   │   ├── leads.js      # Leads API
│   │   └── campaigns.js  # Campaigns API
│   ├── components/       # Reusable components
│   │   ├── Layout.jsx    # Main layout with navigation
│   │   ├── ProtectedRoute.jsx  # Route protection
│   │   └── ConversationViewer.jsx  # Conversation modal
│   ├── context/          # React Context providers
│   │   └── AuthContext.jsx  # Authentication context
│   ├── pages/            # Page components
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── Dashboard.jsx
│   │   ├── ShortlistLeads.jsx
│   │   ├── CampaignSetup.jsx
│   │   └── CampaignDashboard.jsx
│   ├── App.jsx           # Main app component with routing
│   └── main.jsx          # Entry point
├── Dockerfile            # Production Docker image
├── nginx.conf            # Nginx configuration
└── package.json
```

## Setup

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Environment Variables

Create a `.env` file:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

### Production Build

```bash
npm run build
```

The built files will be in the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## Docker Deployment

### Build Docker Image

```bash
docker build -t lead-nurturing-frontend .
```

### Run Container

```bash
docker run -p 80:80 lead-nurturing-frontend
```

## API Integration

The frontend communicates with the Django backend API. Make sure the backend is running and accessible at the URL specified in `VITE_API_BASE_URL`.

### API Endpoints Used

- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `POST /api/leads/shortlist` - Shortlist leads with filters
- `GET /api/leads/` - List leads
- `GET /api/campaigns/` - List campaigns
- `POST /api/campaigns/` - Create campaign
- `GET /api/campaigns/{id}` - Get campaign details
- `GET /api/campaigns/{id}/metrics` - Get campaign metrics
- `POST /api/campaigns/{id}/add-leads` - Add leads to campaign
- `POST /api/campaigns/{id}/send-messages` - Send messages to leads
- `POST /api/campaigns/{id}/execute` - Execute campaign workflow

## User Flows

### 1. Authentication Flow
- User registers or logs in
- JWT token stored in localStorage
- Token automatically included in API requests
- Protected routes redirect to login if not authenticated

### 2. Campaign Creation Flow
1. Navigate to "Create Campaign"
2. Shortlist leads using filters (minimum 2 criteria required)
3. Review shortlisted leads
4. Continue to campaign setup
5. Configure campaign (project, channel, offers)
6. Create campaign
7. View campaign dashboard

### 3. Campaign Management Flow
1. View all campaigns in dashboard
2. Select a campaign
3. View metrics (leads shortlisted, messages sent, responses, goals)
4. Send messages to leads
5. Execute complete campaign workflow
6. View conversation threads

## Styling

The app uses custom CSS with a modern, clean design:
- Gradient buttons and cards
- Responsive layout
- Consistent color scheme (purple gradient theme)
- Mobile-friendly design

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### CORS Errors
Make sure the backend CORS settings include your frontend URL.

### API Connection Issues
- Verify `VITE_API_BASE_URL` is correct
- Check backend is running and accessible
- Verify network connectivity

### Build Errors
- Clear `node_modules` and reinstall: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (should be 18+)

