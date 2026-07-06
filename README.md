# JRR Graphics Design Services

Multi-portal Django web application for managing a graphic design and apparel printing business. Features four distinct portals for admin staff, graphic artists, accounting, and clients.

## Portals

| Portal | URL | Access |
|--------|-----|--------|
| **Admin Staff** | `/panel/` | Manage orders, assign artists, update status |
| **Graphic Artist** | `/graphic/` | View assigned orders, update design progress |
| **Accounting** | `/accounting/` | View orders, record payments |
| **Client** | `/client/` | Register, view orders, track progress |
| **Django Admin** | `/admin/` | Superuser administration |

## Test Accounts

All accounts use password: `JrrGraphics2025!`

### Superuser
| Username | Email | Role |
|----------|-------|------|
| `admin` | admin@jrrgraphics.com | Full system access |

### Admin Staff (cross-portal access)
| Username | Email |
|----------|-------|
| `jane_admin` | jane@jrrgraphics.com |
| `john_admin` | john@jrrgraphics.com |

### Accounting
| Username | Email |
|----------|-------|
| `alice_accounts` | alice@jrrgraphics.com |
| `bob_accounts` | bob@jrrgraphics.com |
| `carol_accounts` | carol@jrrgraphics.com |

### Graphic Artists
| Username | Email |
|----------|-------|
| `dave_designer` | dave@jrrgraphics.com |
| `eve_artist` | eve@jrrgraphics.com |
| `frank_illustrator` | frank@jrrgraphics.com |
| `grace_creator` | grace@jrrgraphics.com |

### Clients
| Username | Email |
|----------|-------|
| `helen_client` | helen@example.com |
| `ivan_client` | ivan@example.com |
| `judy_client` | judy@example.com |
| `kevin_client` | kevin@example.com |
| `lisa_client` | lisa@example.com |

## Quick Start

```bash
# Set up virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install django

# Run migrations
python3 manage.py migrate

# Seed test accounts
python3 manage.py seed_data

# Seed demo orders
python3 manage.py seed_demo_data

# Start server
python3 manage.py runserver 0.0.0.0:8000
```

## Demo Data

Running `seed_demo_data` creates 20 realistic orders across 5 clients, assigned to 4 graphic artists, with 12 payment records (9 paid, 3 pending) and 25 order files.

## Architecture

- **Django 5.2** with SQLite
- 5 apps: `orders` (shared models), `admin_jrr`, `graphic_artist`, `accounting`, `client`
- Business logic in `services.py` layer per app
- Group-based authorization decorators
- URL namespacing (`app_name` in every `urls.py`)
- Professional UI with Inter font, Font Awesome 6, and CSS custom properties
- Responsive sidebar layout with mobile breakpoints

## Data Model

- **Order** – client, handled_by, assigned_artist, title, apparel_type, quantity, deadline, status, design_notes
- **OrderFile** – order FK, file, description
- **Payment** – order OneToOne, type (Cash/GCash), amount, status, reference_number, paid_at
