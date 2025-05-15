# Hair Salon Website Project

A full-stack Flask web application for managing a hair salon business, allowing clients to book appointments with professionals, and leave feedback.

## Team Members
- Christian (Team Leader)
- Riad
- Vinicius
- Abdullah

## Project Overview

This project implements a Hair Salon website with multiple user roles (visitors, clients, professionals, and administrators) to manage salon appointments and services. The application uses Flask blueprints architecture to provide clear separation of concerns and modular development.

Our implementation focuses on creating an intuitive platform where:
- Clients can easily register, browse professionals, book appointments, and leave feedback
- Professionals can manage their schedule and respond to client feedback
- Administrators can oversee all operations and maintain system integrity

## Features

### User Authentication and Profile Management
- Secure registration and login system with bcrypt password hashing
- Role-based access control (clients, professionals, administrators)
- Profile customization with photo upload capability
- Specialized professional profiles with specialty and rate information

### Appointment Booking and Management
- Interactive appointment scheduling system
- Service selection with duration estimation
- Status tracking (pending, confirmed, completed, cancelled)
- Notes and special requests functionality
- Appointment history and upcoming appointments view

### Feedback and Rating System
- Client feedback for completed appointments
- Numeric rating system (1-10 scale) for service quality assessment
- Professional response capability for addressing feedback
- Report management for administrators

### Administrative Dashboard
- Comprehensive user management (create, edit, flag, warn, delete)
- Appointment oversight with modification capabilities
- Report monitoring and moderation tools
- Admin action logging for complete accountability
- Different admin roles with varying permissions

### RESTful API Integration
- JWT-authenticated API endpoints
- Access to appointment, user, and report data
- API documentation page

## Technology Stack
- **Backend**: Python with Flask 3.1.0
- **Database**: PostgreSQL with psycopg2
- **Authentication**: Flask-Login for web UI, JWT for API access
- **Security**: Flask-Bcrypt for password hashing, Flask-WTF for CSRF protection
- **Frontend**: HTML, CSS (Flex/Grid), JavaScript
- **Image Processing**: Pillow for profile image handling
- **Version Control**: Git (GitLab)

## Project Structure
The application is organized into six main blueprints:

### Admin Blueprint
- Dashboard for system administration
- User management interface
- Appointment oversight tools
- Report moderation capabilities
- Admin action logging

### User Blueprint
- Authentication flows (login, registration, logout)
- Profile management
- Separate registration paths for clients and professionals
- Profile image upload and processing

### Appointment Blueprint
- Appointment creation and booking
- Appointment viewing, updating, and cancellation
- Professional selection
- Service type and duration configuration

### Report Blueprint
- Feedback submission for completed appointments
- Rating system implementation
- Response capability for professionals
- Report viewing and management

### API Blueprint
- RESTful endpoints with JWT authentication
- Data retrieval endpoints
- API documentation

### Main Blueprint
- Home page and main navigation
- About page and general information

## Database Design

Our database schema includes:

1. **Users Table** - Stores all user information with role differentiation
   - Common fields for all users: username, email, password, etc.
   - Role-specific fields for professionals (specialty, hourly rate)
   - Admin flags and permissions

2. **Appointments Table** - Links clients and professionals
   - Service details (type, duration, notes)
   - Status tracking with timestamps
   - Relationship to both client and professional users

3. **Reports Table** - Stores feedback for appointments
   - Ratings and text content
   - Professional responses
   - Creation and update timestamps

4. **Comments Table** - For additional communication on appointments
   - Linked to specific appointments and users
   - Timestamped for chronological display

5. **Admin Logs Table** - Tracks administrative actions
   - Records the admin, action, target, and details
   - Provides accountability for system changes

## Implementation Decisions and Justifications

### Blueprint Architecture
We implemented Flask blueprints to separate concerns and allow for modular development. This architecture enables each team member to work on specific sections with minimal conflicts and provides clear code organization. The blueprint structure also facilitates easier maintenance and future expansion.

### Database Design Choices
- **Single Users Table with Role Fields**: Rather than creating separate tables for clients and professionals, we opted for a single users table with role differentiation. This simplifies user management while still allowing for role-specific fields and functionalities.
- **Specialized Professional Fields**: Added fields for specialty and hourly rate directly in the users table to streamline queries and reduce joins.
- **Comprehensive Logging**: Implemented detailed admin logs to ensure accountability and provide an audit trail for all administrative actions.

### Security Implementation
- **Password Hashing**: Utilized bcrypt for secure password storage rather than simpler hashing methods.
- **CSRF Protection**: Implemented across all forms to prevent cross-site request forgery attacks.
- **Role-Based Access Control**: Carefully implemented to ensure users can only access appropriate resources.
- **Image Upload Security**: Restricted file types and implemented resizing to prevent abuse.

### User Experience Enhancements
- **Tailored Registration Flows**: Created separate registration paths for clients and professionals to collect appropriate information.
- **Flash Messages**: Implemented comprehensive feedback messages to guide users through the application.
- **Profile Picture Customization**: Added profile picture upload functionality to personalize user profiles.

### Performance Considerations
- **Database Connection Pooling**: Implemented connection management to handle multiple concurrent users.
- **Image Resizing**: Automatically resize uploaded profile images to optimize storage and loading speed.
- **Pagination**: Added pagination for appointment listings to handle large datasets efficiently.

## Installation and Setup
- ** git clone https://gitlab.com/Christian.Graceffa/winter2025webdev3project.git