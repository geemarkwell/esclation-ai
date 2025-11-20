# Urgency Board System

A time-based ticket escalation system with automated bot decision making for support ticket management.

## Features

🎫 **Ticket Management**
- Create, read, update, delete tickets
- Priority levels (LOW, MEDIUM, HIGH, URGENT)
- Category-based organization
- Status tracking (OPEN, HIGH, CRITICAL, RESOLVED, ESCALATED, CLOSED)

⏰ **Time-based Escalation**
- Configurable escalation rules with time thresholds
- Automatic status updates based on ticket age
- Business hours and conditional escalation
- Escalation event tracking and history

🤖 **Bot Decision Engine**
- Automated complexity analysis using pattern matching
- Auto-resolution for simple issues (password resets, account unlocks)
- Intelligent escalation decisions
- Confidence scoring and reasoning

📊 **Analytics & Monitoring**
- Real-time board view with statistics
- Bot performance metrics
- Escalation candidate monitoring
- Ticket history and timeline

⚡ **Background Processing**
- Scheduled escalation checks (every 5 minutes)
- Automated bot decision execution (every 2 minutes)
- Daily maintenance and reporting
- Hourly ticket re-analysis for monitored items

## Architecture

Following SOLID principles with clean separation of concerns:

```
backend/
├── app/
│   ├── tickets/           # Ticket domain
│   │   ├── schemas.py     # Pydantic models
│   │   ├── repository.py  # Data access layer
│   │   ├── service.py     # Business logic
│   │   └── router.py      # API endpoints
│   ├── escalation/        # Escalation logic
│   │   └── service.py     # Time-based escalation
│   ├── bot/              # Bot decision engine
│   │   └── service.py    # AI decision logic
│   └── shared/           # Shared utilities
│       ├── database.py   # Database connection
│       ├── scheduler.py  # Background jobs
│       └── sample_data.py # Test data setup
├── schema.prisma         # Database schema
├── main.py              # FastAPI application
├── setup.py             # Setup script
└── requirements.txt     # Python dependencies
```

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Clone and navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Run the setup script**
   ```bash
   python setup.py
   ```

   This will:
   - Install Python dependencies
   - Generate Prisma client
   - Create SQLite database
   - Apply database schema
   - Add sample data (tickets and escalation rules)

3. **Start the server**
   ```bash
   uvicorn main:app --reload
   ```

4. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - Board View: http://localhost:8000/tickets/board/view
   - Health Check: http://localhost:8000/health

## API Endpoints

### Core Ticket Operations
```
POST   /tickets/                    # Create ticket
GET    /tickets/                    # List tickets (with filters)
GET    /tickets/{id}                # Get specific ticket
PUT    /tickets/{id}                # Update ticket
DELETE /tickets/{id}                # Delete ticket
```

### Board & Analytics
```
GET    /tickets/board/view          # Complete board view
GET    /tickets/analytics/summary   # System analytics
GET    /tickets/{id}/history        # Ticket timeline
```

### Escalation Management
```
POST   /tickets/{id}/escalate       # Manual escalation
GET    /tickets/escalation/candidates # Escalation candidates
POST   /tickets/escalation/run      # Trigger escalation process
POST   /tickets/escalation/rules    # Create escalation rule
GET    /tickets/escalation/rules    # List active rules
```

### Bot Operations
```
POST   /tickets/{id}/bot/analyze    # Trigger bot analysis
POST   /tickets/bot/decisions/{id}/execute # Execute bot decision
```

### System Status
```
GET    /                           # System status
GET    /health                     # Health check
GET    /scheduler/status           # Scheduler information
```

## Sample Usage

### Create a Simple Ticket (Bot Auto-Resolves)
```bash
curl -X POST "http://localhost:8000/tickets/" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Password reset request",
       "description": "I forgot my password and need help resetting it",
       "priority": "LOW",
       "category": "account"
     }'
```

### Create a Complex Ticket (Escalates to Human)
```bash
curl -X POST "http://localhost:8000/tickets/" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Database performance issues",
       "description": "Customer queries are timing out and affecting production",
       "priority": "HIGH",
       "category": "technical"
     }'
```

### View the Board
```bash
curl "http://localhost:8000/tickets/board/view"
```

### Trigger Manual Escalation Process
```bash
curl -X POST "http://localhost:8000/tickets/escalation/run"
```

## Bot Decision Logic

The bot analyzes tickets using pattern matching and makes decisions based on:

### Auto-Resolution (Simple Issues)
- Password reset requests
- Account unlock requests
- Login troubleshooting
- Profile update issues
- Missing email notifications

### Escalate to Human (Complex Issues)
- Database/system errors
- Security breaches
- Payment processing issues
- Custom development requests
- High priority categories (security, billing)

### Decision Factors
- **Content Analysis**: Keywords and patterns in title/description
- **Priority Level**: HIGH/URGENT tickets get escalated
- **Category**: Security, billing automatically escalate
- **Age**: Older tickets more likely to escalate
- **Confidence Scoring**: 0.0-1.0 confidence in decision

## Escalation Rules

Sample rules included:

1. **Standard Escalation**: LOW/MEDIUM → HIGH after 1 hour
2. **High Priority**: HIGH → CRITICAL after 30 minutes
3. **Security Issues**: ANY → ESCALATED after 5 minutes
4. **Business Hours**: Standard rules only during 9-5 weekdays
5. **Critical Systems**: System down → ESCALATED after 15 minutes

### Custom Rule Example
```json
{
  "name": "VIP Customer Priority",
  "time_threshold": 15,
  "target_status": "ESCALATED",
  "conditions": {
    "category": ["vip"],
    "priority": ["HIGH", "URGENT"],
    "business_hours_only": true
  }
}
```

## Background Processing

Automatic scheduled jobs:

- **Every 5 minutes**: Check escalation rules and auto-escalate tickets
- **Every 2 minutes**: Execute pending bot decisions
- **Every hour**: Re-analyze tickets in monitoring status
- **Daily at 2 AM**: System maintenance and performance reports

## Configuration

### Database
- Uses SQLite by default (`urgency_board.db`)
- To use PostgreSQL/MySQL, update `schema.prisma` datasource

### Escalation Timing
- Modify time thresholds in escalation rules
- Update scheduler intervals in `app/shared/scheduler.py`

### Bot Patterns
- Add complexity patterns in `app/bot/service.py`
- Configure auto-resolution responses
- Adjust confidence thresholds

## Development

### Reset Sample Data
```python
from app.shared.sample_data import reset_sample_data
from app.shared.database import db_manager

# Reset and recreate all sample data
await reset_sample_data(db_manager.client)
```

### Add Custom Escalation Rule
```python
from app.tickets.schemas import EscalationRuleCreate, TicketStatus

rule = EscalationRuleCreate(
    name="Custom Rule",
    time_threshold=60,  # minutes
    target_status=TicketStatus.HIGH,
    conditions={"category": ["support"]},
    is_active=True
)
```

### Monitor Scheduler
```bash
curl "http://localhost:8000/scheduler/status"
```

## Production Considerations

- [ ] Replace SQLite with PostgreSQL/MySQL for production
- [ ] Configure specific CORS origins instead of "*"
- [ ] Add authentication and authorization
- [ ] Implement proper logging with structured logs
- [ ] Add monitoring and alerting (Prometheus/Grafana)
- [ ] Set up database backups
- [ ] Configure email notifications for escalations
- [ ] Add rate limiting for API endpoints
- [ ] Implement audit trails for ticket changes
- [ ] Set up CI/CD pipeline with tests

## License

MIT License - See LICENSE file for details.