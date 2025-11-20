# Bulk Ticket Creation Script

This directory contains scripts and examples for creating multiple tickets at once.

## Usage

### Basic Usage

```bash
# Dry run (default) - shows what would be created
python scripts/bulk_ticket_creator.py --file scripts/examples/tickets_list.json

# Actually create tickets
python scripts/bulk_ticket_creator.py --file scripts/examples/tickets_list.json --no-dry-run

# Use template-based generation
python scripts/bulk_ticket_creator.py --file scripts/examples/template_config.yaml --no-dry-run

# Custom batch size and verbose logging
python scripts/bulk_ticket_creator.py --file scripts/examples/mixed_config.json --no-dry-run --batch-size 5 --verbose
```

### Configuration Formats

#### 1. Direct Ticket List (`tickets_list.json`)
Create tickets directly from a list:
```json
{
  "tickets": [
    {
      "title": "Ticket title",
      "description": "Detailed description",
      "category": "Bug",
      "team": "Manchester City",
      "priority": "HIGH"
    }
  ]
}
```

#### 2. Template-based Generation (`template_config.yaml`)
Generate multiple similar tickets with variations:
```yaml
template:
  base_title: "Setup environment for {environment} - {component}"
  base_description: "Setup and configure {component} for {environment}"
  category: "DevOps"
  team: "Manchester United"
  priority: "MEDIUM"
  variations:
    - environment: "production"
      component: "web-server"
    - environment: "staging"
      component: "database"
```

#### 3. Mixed Configuration (`mixed_config.json`)
Combine direct tickets and template generation:
```json
{
  "tickets": [...],
  "template": {...}
}
```

### Available Teams
- Manchester City
- Arsenal
- Liverpool
- Aston Villa
- Tottenham Hotspur
- Chelsea
- Newcastle United
- Manchester United
- West Ham United
- Brighton & Hove Albion

### Available Priorities
- LOW
- MEDIUM
- HIGH
- URGENT

## Examples

See the `examples/` directory for complete configuration examples:
- `tickets_list.json` - Direct ticket creation
- `template_config.yaml` - Template-based generation
- `mixed_config.json` - Combined approach

## Command Line Options

- `--file`: Path to configuration file (JSON/YAML)
- `--dry-run`: Show what would be created (default)
- `--no-dry-run`: Actually create tickets
- `--batch-size`: Tickets per batch (default: 10)
- `--verbose`: Enable detailed logging