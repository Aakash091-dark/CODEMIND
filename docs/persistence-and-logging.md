# CODEMIND Persistence & Activity Logging

This document explains the persistence layer and comprehensive activity logging system in CODEMIND.

## Overview

CODEMIND automatically persists all analysis results, test runs, and user activities to PostgreSQL. This provides:

1. **Result Caching** - Run analysis once, view results anytime
2. **Historical Tracking** - See all past analyses and test runs
3. **Audit Trail** - Complete log of all user actions
4. **Performance Insights** - Track execution times and resource usage
5. **Debugging** - Understand what happened when things go wrong

## Database Schema

### 1. Analysis Runs (`analysis_runs`)

Stores complete code analysis results.

**Columns:**
- `id` - UUID primary key
- `user_id` - UUID foreign key to users
- `repository_id` - Repository identifier
- `repository_name` - Human-readable repository name
- `source_type` - `github`, `public_url`, or `zip`
- `scope` - Analysis scope (e.g., `python`)
- `files_scanned` - Number of files analyzed
- `total_findings` - Total issues found
- `findings` - JSON array of all findings
- `tools` - JSON array of tool statuses
- `ai_assessment` - Optional AI summary (JSON)
- `duration_seconds` - Analysis execution time
- `created_at` - Timestamp (indexed)

**Indexes:**
- `user_id` - Find user's analyses
- `repository_id` - Find repository analyses
- `created_at` - Sort by date

### 2. Test Runs (`test_runs`)

Stores AI-generated test code and execution results.

**Columns:**
- `id` - UUID primary key
- `user_id` - UUID foreign key to users
- `repository_id` - Repository identifier
- `repository_name` - Repository name
- `source_type` - Repository source type
- `source_path` - File path being tested
- `source_symbol` - Function/class being tested
- `instructions` - User's test generation prompt
- `test_code` - Generated pytest code
- `model_used` - LLM model name
- `executed` - Boolean flag
- `exit_code` - Test exit code (0 = passed)
- `output` - Test execution output
- `coverage_percent` - Code coverage percentage
- `passed` - Boolean test result
- `generation_time_seconds` - Generation duration
- `execution_time_seconds` - Execution duration
- `created_at` - Generation timestamp
- `executed_at` - Execution timestamp

**Indexes:**
- `user_id` - Find user's tests
- `repository_id` - Find repository tests
- `created_at` - Sort by date

### 3. Activity Logs (`activity_logs`)

Comprehensive audit trail of all user actions.

**Columns:**
- `id` - UUID primary key
- `user_id` - UUID foreign key to users
- `action_type` - Specific action (e.g., `analysis_run`)
- `action_category` - Action category (e.g., `analysis`)
- `description` - Human-readable description
- `repository_id` - Optional repository context
- `repository_name` - Optional repository name
- `endpoint` - API endpoint called
- `method` - HTTP method
- `status` - `success`, `error`, or `warning`
- `error_message` - Error details if failed
- `metadata` - JSON with additional context
- `duration_ms` - Action duration in milliseconds
- `created_at` - Timestamp (indexed)

**Indexes:**
- `user_id` - Find user's activities
- `action_type` - Filter by action
- `action_category` - Filter by category
- `repository_id` - Find repository activities
- `created_at` - Sort by date

## API Endpoints

### Analysis History

#### `GET /api/v1/history/analysis`

Get user's analysis run history.

**Query Parameters:**
- `repository_id` (optional) - Filter by repository
- `limit` (default: 20, max: 100) - Results per page
- `offset` (default: 0) - Pagination offset

**Response:**
```json
{
  "analyses": [
    {
      "id": "uuid",
      "repository_id": "repo_123",
      "repository_name": "user/repo",
      "total_findings": 42,
      "files_scanned": 15,
      "has_ai_assessment": true,
      "created_at": "2024-12-22T10:30:00Z"
    }
  ],
  "total": 150,
  "has_more": true
}
```

#### `GET /api/v1/history/analysis/{run_id}`

Get detailed analysis results.

**Response:**
```json
{
  "id": "uuid",
  "repository_id": "repo_123",
  "repository_name": "user/repo",
  "source_type": "github",
  "scope": "python",
  "files_scanned": 15,
  "total_findings": 42,
  "findings": [...],
  "tools": [...],
  "ai_assessment": {
    "summary": "...",
    "model": "qwen2.5-coder:3b",
    "findings_analyzed": 15
  },
  "duration_seconds": 12.5,
  "created_at": "2024-12-22T10:30:00Z"
}
```

### Test History

#### `GET /api/v1/history/tests`

Get user's test run history.

**Query Parameters:**
- `repository_id` (optional) - Filter by repository
- `limit` (default: 20, max: 100) - Results per page
- `offset` (default: 0) - Pagination offset

**Response:**
```json
{
  "tests": [
    {
      "id": "uuid",
      "repository_id": "repo_123",
      "repository_name": "user/repo",
      "source_path": "utils.py",
      "source_symbol": "calculate_sum",
      "executed": true,
      "passed": true,
      "coverage_percent": 85.5,
      "created_at": "2024-12-22T10:35:00Z"
    }
  ],
  "total": 50,
  "has_more": true
}
```

#### `GET /api/v1/history/tests/{run_id}`

Get detailed test run results.

**Response:**
```json
{
  "id": "uuid",
  "repository_id": "repo_123",
  "repository_name": "user/repo",
  "source_type": "github",
  "source_path": "utils.py",
  "source_symbol": "calculate_sum",
  "instructions": "Test with normal and edge cases",
  "test_code": "def test_calculate_sum(): ...",
  "model_used": "qwen2.5-coder:3b",
  "executed": true,
  "exit_code": 0,
  "output": "...",
  "coverage_percent": 85.5,
  "passed": true,
  "generation_time_seconds": 3.2,
  "execution_time_seconds": 1.8,
  "created_at": "2024-12-22T10:35:00Z",
  "executed_at": "2024-12-22T10:36:00Z"
}
```

### Activity Logs

#### `GET /api/v1/history/activity`

Get user's activity log.

**Query Parameters:**
- `action_category` (optional) - Filter by category
- `repository_id` (optional) - Filter by repository
- `page` (default: 1) - Page number
- `page_size` (default: 50, max: 100) - Items per page

**Response:**
```json
{
  "logs": [
    {
      "id": "uuid",
      "action_type": "analysis_run",
      "action_category": "analysis",
      "description": "Running code analysis on user/repo",
      "repository_id": "repo_123",
      "repository_name": "user/repo",
      "endpoint": "/api/v1/intelligence/analysis",
      "method": "POST",
      "status": "success",
      "error_message": null,
      "metadata": {
        "analysis_run_id": "uuid",
        "total_findings": 42,
        "use_ai": true
      },
      "duration_ms": 12500,
      "created_at": "2024-12-22T10:30:00Z"
    }
  ],
  "total": 500,
  "page": 1,
  "page_size": 50,
  "has_more": true
}
```

## Action Types & Categories

### Action Categories

- `authentication` - Login, logout, signup
- `repository` - Import, delete, view
- `analysis` - Code analysis operations
- `ai_assistant` - AI chat and explanations
- `testing` - Test generation and execution
- `code_intelligence` - Symbol parsing, dependencies
- `github` - GitHub integration operations
- `system` - System-level operations

### Action Types

**Repository:**
- `repo_import_github` - Import from GitHub
- `repo_import_zip` - Import from ZIP
- `repo_import_url` - Import from URL
- `repo_delete` - Delete repository
- `repo_view` - View repository

**Analysis:**
- `analysis_run` - Run code analysis
- `analysis_view` - View analysis results
- `analysis_fix_suggest` - Get AI fix suggestion

**AI Assistant:**
- `ai_chat_query` - Ask question about code
- `ai_code_explain` - Request code explanation

**Testing:**
- `test_generate` - Generate test cases
- `test_run` - Execute tests
- `test_view` - View test results

**Code Intelligence:**
- `symbols_parse` - Parse code symbols
- `symbols_view` - View symbols
- `dependency_graph` - Generate dependency graph

**GitHub:**
- `github_connect` - Connect GitHub account
- `github_disconnect` - Disconnect GitHub
- `github_repos_list` - List repositories

**Authentication:**
- `user_signup` - User registration
- `user_signin` - User login
- `user_signout` - User logout

## Automatic Persistence

All intelligence endpoints automatically persist results:

### Analysis Endpoint

```python
POST /api/v1/intelligence/analysis
{
  "repository_id": "repo_123",
  "source_type": "github",
  "use_ai": true
}
```

**What Gets Stored:**
1. ✅ Analysis run record with all findings
2. ✅ Activity log entry
3. ✅ Execution timing
4. ✅ AI assessment (if use_ai=true)

### Test Generation Endpoint

```python
POST /api/v1/intelligence/tests/generate
{
  "repository_id": "repo_123",
  "source_type": "github",
  "path": "utils.py",
  "symbol_name": "calculate_sum",
  "instructions": "Test with edge cases"
}
```

**What Gets Stored:**
1. ✅ Test run record with generated code
2. ✅ Activity log entry
3. ✅ Generation timing
4. ✅ Model used

### Test Execution Endpoint

```python
POST /api/v1/intelligence/tests/run
{
  "repository_id": "repo_123",
  "source_type": "github",
  "test_code": "def test_something(): ..."
}
```

**What Gets Stored:**
1. ✅ Test run record (new or updated)
2. ✅ Activity log entry
3. ✅ Execution results (exit code, output, coverage)
4. ✅ Execution timing

### AI Chat Endpoint

```python
POST /api/v1/intelligence/chat
{
  "repository_id": "repo_123",
  "source_type": "github",
  "question": "What does this function do?",
  "reasoning": false
}
```

**What Gets Stored:**
1. ✅ Activity log entry with metadata
2. ✅ Query timing
3. ✅ Citations count
4. ✅ Model used

## Activity Logger Usage

For custom endpoints, use the activity logger:

```python
from app.services.logging import get_activity_logger
from app.models.activity_log import ActionType, ActionCategory

# In your endpoint
activity_logger = get_activity_logger(db, user)

# Simple logging
activity_logger.log(
    ActionType.REPO_VIEW,
    ActionCategory.REPOSITORY,
    f"Viewing repository {repo.name}",
    repository_id=repo.id,
    repository_name=repo.name,
)

# Context manager with automatic timing
with activity_logger.log_action(
    ActionType.ANALYSIS_RUN,
    ActionCategory.ANALYSIS,
    f"Running analysis on {repo.name}",
    repository_id=repo.id,
) as ctx:
    # Do work
    result = analyze_code()
    
    # Add metadata
    ctx["metadata"] = {
        "findings": len(result),
        "tools_used": ["semgrep", "ruff"],
    }
```

## Frontend Integration Guide

### Display Analysis History

```typescript
// Fetch analysis history
const response = await fetch(
  `/api/v1/history/analysis?repository_id=${repoId}&limit=20`,
  {
    headers: { Authorization: `Bearer ${token}` }
  }
);

const { analyses, total, has_more } = await response.json();

// Display in table/list
analyses.forEach(analysis => {
  console.log(`${analysis.created_at}: ${analysis.total_findings} findings`);
});
```

### Display Test History

```typescript
// Fetch test history
const response = await fetch(
  `/api/v1/history/tests?repository_id=${repoId}`,
  {
    headers: { Authorization: `Bearer ${token}` }
  }
);

const { tests } = await response.json();

// Show passed/failed status
tests.forEach(test => {
  const status = test.passed ? '✅ Passed' : '❌ Failed';
  console.log(`${test.source_symbol}: ${status} (${test.coverage_percent}% coverage)`);
});
```

### Display Activity Logs

```typescript
// Fetch activity logs
const response = await fetch(
  `/api/v1/history/activity?action_category=analysis&page=1`,
  {
    headers: { Authorization: `Bearer ${token}` }
  }
);

const { logs, total } = await response.json();

// Display in timeline
logs.forEach(log => {
  console.log(`[${log.created_at}] ${log.description} (${log.duration_ms}ms)`);
});
```

### View Detailed Results

```typescript
// Get specific analysis details
const analysisId = 'uuid-here';
const response = await fetch(
  `/api/v1/history/analysis/${analysisId}`,
  {
    headers: { Authorization: `Bearer ${token}` }
  }
);

const analysis = await response.json();

// Display findings by severity
const high = analysis.findings.filter(f => f.severity === 'high');
const medium = analysis.findings.filter(f => f.severity === 'medium');

console.log(`High: ${high.length}, Medium: ${medium.length}`);
```

## Performance Considerations

### Database Indexes

All tables have appropriate indexes for fast queries:
- User lookups are O(log n) with B-tree index
- Repository filtering is indexed
- Date sorting uses indexed created_at column

### Query Optimization

**Pagination:**
- Always use `limit` and `offset` for large result sets
- Default limits prevent accidentally fetching thousands of records

**Filtering:**
- Filter by `repository_id` when viewing repository-specific data
- Filter by `action_category` for specific activity types

### Data Retention

Consider implementing data retention policies:

```sql
-- Delete old activity logs (older than 90 days)
DELETE FROM activity_logs 
WHERE created_at < NOW() - INTERVAL '90 days';

-- Archive old analyses
-- (Move to archive table or export to S3)
```

## Security

### Access Control

- ✅ All queries filtered by `user_id` automatically
- ✅ Users can only access their own data
- ✅ Foreign key constraints with CASCADE delete
- ✅ No cross-user data leakage

### Data Privacy

- ✅ Analysis findings may contain sensitive code snippets
- ✅ Test code may include business logic
- ✅ Activity logs track all user actions
- ✅ Ensure proper database encryption at rest

### Audit Trail

The activity log provides:
- **Who** - User ID
- **What** - Action type and description
- **When** - Timestamp with millisecond precision
- **Where** - API endpoint and method
- **How Long** - Duration in milliseconds
- **Result** - Success or error with details

## Troubleshooting

### No results returned

**Check:**
1. User is authenticated
2. Repository exists and belongs to user
3. Data was actually persisted (check database directly)

### Slow queries

**Solutions:**
1. Add more specific filters (repository_id, date range)
2. Reduce page_size
3. Check database indexes are created
4. Use EXPLAIN ANALYZE on slow queries

### Missing activity logs

**Check:**
1. Activity logger didn't raise exception
2. Database connection is healthy
3. Transaction was committed

## Summary

CODEMIND's persistence layer provides:

✅ **Complete History** - Never lose analysis results  
✅ **Audit Trail** - Track all user actions  
✅ **Performance Tracking** - Monitor execution times  
✅ **Easy Frontend Integration** - REST API with pagination  
✅ **Privacy & Security** - User-scoped data access  
✅ **Scalability** - Indexed queries and pagination  

All intelligence operations are automatically persisted, and the frontend can easily retrieve and display historical data through the `/api/v1/history` endpoints.
