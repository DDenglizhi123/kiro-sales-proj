# Sales Management System

A Django-based web application for managing customers, products, orders, deliveries, and payments.

## Setup Instructions

### Database Configuration

The application is configured to use MySQL. Before running migrations, ensure:

1. MySQL is installed and running
2. Create the database:
   ```sql
   CREATE DATABASE sales_management_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Update database credentials in `sales_management_system/settings.py` if needed (default: root user with no password)

### Installation

1. Create and activate virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run migrations:
   ```bash
   python manage.py migrate
   ```

3. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```

4. Run the development server:
   ```bash
   python manage.py runserver
   ```

## Project Structure

- `sales/` - Main application containing models for the sales management system
- `sales_management_system/` - Django project configuration
