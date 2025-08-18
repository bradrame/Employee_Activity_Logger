# Employee Logger
![loginPage](https://github.com/user-attachments/assets/bf6b859b-e4cd-41ef-b7e1-6939ec6238a7)

A multi-user employee activity logging application with authentication, date filtering, and print functionality that stores timestamped log entries in a local SQLite database.

![setupPage](https://github.com/user-attachments/assets/76a72f79-43e4-461b-9cf4-bf1ef2140604)

## Features

- **User Authentication**: Secure login system with individual employee accounts
- **Activity Logging**: Create, edit, and delete timestamped log entries
- **Date Filtering**: View logs by custom date ranges or default 2-day view
- **Print Support**: Print-friendly log reports with date ranges
- **Multi-User Support**: Multiple employees can maintain separate logged activities
- **Local Database**: All data stored locally in SQLite database
- **User Management**: Create new employee accounts with approval code

![homePage](https://github.com/user-attachments/assets/e75844ca-06eb-4be0-b6fa-836190f516d7)

## Requirements

- Windows 10/11 (or Python environment for development)
- No additional software needed for the standalone EXE version

## Installation & Usage

### For End Users (Standalone EXE)
1. Download `Employee_Logger.exe`
2. Place it in an empty folder
3. Double-click to run
4. The application will create a `database.db` file in the same directory

### For Developers
```bash
# Clone the repository
git clone <repository-url>
cd employee-logger

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install flask pyautogui pywebview

# Run the application
python main.py
```

## Creating New Users

1. Click "Create New User" on the login screen
2. Fill in employee name, password, and initials
3. Enter the approval code: `(request approval code)`
4. Click "Approve" to create the account

## Building EXE from Source

```bash
# Activate virtual environment
venv\Scripts\activate

# Build executable
pyinstaller --onefile --windowed --name Employee_Logger main.py --add-data "database.py;." --add-data "query.py;." --add-data "query.sql;." --add-data "templates;templates"
```

The EXE will be created in the `dist/` folder.

## File Structure

```
employee-logger/
├── main.py              # Flask application and webview setup
├── database.py          # Database connection manager
├── query.py            # SQL query executor
├── query.sql           # Database initialization script
├── templates/
│   └── index.html      # Frontend interface
├── database.db         # SQLite database (created at runtime)
└── README.md
```

## Usage Instructions

1. **Login**: Enter your employee name and password
2. **Log Activity**: Type your activity in the text area and click "Submit"
3. **View Logs**: Browse recent activities with timestamps and initials
4. **Filter by Date**: Use the date range picker to view specific periods
5. **Edit/Delete**: Only edit or delete your own log entries
6. **Print**: Generate printable reports with the Print button
7. **Logout**: Click "Log Out" to switch users or exit

## Database Schema

### Users Table
- `id`: Primary key
- `Employee`: Employee name
- `Password`: User password
- `Initials`: Employee initials (displayed on logs)

### Logs Table
- `id`: Primary key
- `employee_id`: Foreign key to users table
- `timestamp`: ISO format timestamp
- `message`: Log entry content

## Security Notes

- Passwords are stored in plain text (suitable for local/trusted environments only)
- Database file is unencrypted and stored locally
- Application runs locally - no network communication
- Approval code required for new user creation

## Troubleshooting

### Application won't start
- Ensure you're running on Windows
- Try running from command line to see error messages
- Check that `database.db` can be created in the application directory

### Can't create users
- Verify the approval code is exactly: `(request approval code)`
- Check that the database file has write permissions
- Ensure all required fields are filled

### Database errors
- Delete `database.db` to reset (will lose all data)
- Ensure the application has write permissions in its directory

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

[Add your license here]

## Support

[Add support contact information here]
