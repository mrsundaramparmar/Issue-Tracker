from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import uuid
import re

app = Flask(__name__)
CORS(app)

# In-memory storage for issues
issues = []

# Sample data
sample_issues = [
    {
        "id": str(uuid.uuid4()),
        "title": "Fix login bug",
        "description": "Users cannot login with special characters in password",
        "status": "open",
        "priority": "high",
        "assignee": "john.doe",
        "createdAt": "2024-01-15T10:30:00Z",
        "updatedAt": "2024-01-16T14:20:00Z"
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Update user interface",
        "description": "Modernize the dashboard layout",
        "status": "in-progress",
        "priority": "medium",
        "assignee": "jane.smith",
        "createdAt": "2024-01-14T09:15:00Z",
        "updatedAt": "2024-01-17T11:45:00Z"
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Database optimization",
        "description": "Improve query performance for large datasets",
        "status": "closed",
        "priority": "low",
        "assignee": "bob.wilson",
        "createdAt": "2024-01-10T16:20:00Z",
        "updatedAt": "2024-01-20T13:10:00Z"
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Add email notifications",
        "description": "Send email alerts for critical issues",
        "status": "open",
        "priority": "medium",
        "assignee": "alice.brown",
        "createdAt": "2024-01-18T08:30:00Z",
        "updatedAt": "2024-01-18T08:30:00Z"
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Security audit",
        "description": "Conduct comprehensive security review",
        "status": "open",
        "priority": "high",
        "assignee": "charlie.davis",
        "createdAt": "2024-01-19T12:00:00Z",
        "updatedAt": "2024-01-19T12:00:00Z"
    }
]

# Initialize with sample data
issues = sample_issues.copy()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "ok"})

@app.route('/issues', methods=['GET'])
def get_issues():
    """Get issues with search, filter, sort, and pagination support"""
    # Get query parameters
    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    priority_filter = request.args.get('priority', '').strip()
    assignee_filter = request.args.get('assignee', '').strip()
    sort_by = request.args.get('sortBy', 'updatedAt')
    sort_order = request.args.get('sortOrder', 'desc')
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    
    # Start with all issues
    filtered_issues = issues.copy()
    
    # Apply search filter (search in title)
    if search:
        filtered_issues = [
            issue for issue in filtered_issues 
            if re.search(search, issue['title'], re.IGNORECASE)
        ]
    
    # Apply status filter
    if status_filter:
        filtered_issues = [
            issue for issue in filtered_issues 
            if issue['status'].lower() == status_filter.lower()
        ]
    
    # Apply priority filter
    if priority_filter:
        filtered_issues = [
            issue for issue in filtered_issues 
            if issue['priority'].lower() == priority_filter.lower()
        ]
    
    # Apply assignee filter
    if assignee_filter:
        filtered_issues = [
            issue for issue in filtered_issues 
            if assignee_filter.lower() in issue['assignee'].lower()
        ]
    
    # Apply sorting
    reverse_order = sort_order.lower() == 'desc'
    if sort_by == 'updatedAt' or sort_by == 'createdAt':
        filtered_issues.sort(key=lambda x: x[sort_by], reverse=reverse_order)
    elif sort_by == 'priority':
        priority_order = {'high': 3, 'medium': 2, 'low': 1}
        filtered_issues.sort(
            key=lambda x: priority_order.get(x['priority'], 0), 
            reverse=reverse_order
        )
    else:
        filtered_issues.sort(key=lambda x: x.get(sort_by, ''), reverse=reverse_order)
    
    # Calculate pagination
    total_count = len(filtered_issues)
    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    paginated_issues = filtered_issues[start_index:end_index]
    
    return jsonify({
        "issues": paginated_issues,
        "pagination": {
            "page": page,
            "pageSize": page_size,
            "totalCount": total_count,
            "totalPages": (total_count + page_size - 1) // page_size
        }
    })

@app.route('/issues/<issue_id>', methods=['GET'])
def get_issue(issue_id):
    """Get a single issue by ID"""
    issue = next((issue for issue in issues if issue['id'] == issue_id), None)
    if not issue:
        return jsonify({"error": "Issue not found"}), 404
    return jsonify(issue)

@app.route('/issues', methods=['POST'])
def create_issue():
    """Create a new issue"""
    data = request.get_json()
    
    # Validate required fields
    if not data or not data.get('title'):
        return jsonify({"error": "Title is required"}), 400
    
    # Create new issue with auto-generated fields
    new_issue = {
        "id": str(uuid.uuid4()),
        "title": data['title'],
        "description": data.get('description', ''),
        "status": data.get('status', 'open'),
        "priority": data.get('priority', 'medium'),
        "assignee": data.get('assignee', ''),
        "createdAt": datetime.utcnow().isoformat() + 'Z',
        "updatedAt": datetime.utcnow().isoformat() + 'Z'
    }
    
    issues.append(new_issue)
    return jsonify(new_issue), 201

@app.route('/issues/<issue_id>', methods=['PUT'])
def update_issue(issue_id):
    """Update an existing issue"""
    issue = next((issue for issue in issues if issue['id'] == issue_id), None)
    if not issue:
        return jsonify({"error": "Issue not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    # Update fields if provided
    if 'title' in data:
        issue['title'] = data['title']
    if 'description' in data:
        issue['description'] = data['description']
    if 'status' in data:
        issue['status'] = data['status']
    if 'priority' in data:
        issue['priority'] = data['priority']
    if 'assignee' in data:
        issue['assignee'] = data['assignee']
    
    # Always update the updatedAt timestamp
    issue['updatedAt'] = datetime.utcnow().isoformat() + 'Z'
    
    return jsonify(issue)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)