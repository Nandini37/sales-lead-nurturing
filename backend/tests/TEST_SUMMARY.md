# Test Suite Summary

## Test Coverage

### ✅ Authentication API Tests (4/4 passing)
- `test_register_user` - User registration
- `test_register_duplicate_username` - Duplicate username handling
- `test_login_success` - Successful login with JWT token
- `test_login_invalid_credentials` - Invalid credentials handling

### ✅ Agent Tests (6/6 passing)
- `test_route_t2sql_query` - Router agent T2SQL routing
- `test_route_rag_query` - Router agent RAG routing
- `test_create_workflow` - Lead Nurturing workflow creation
- `test_execute_campaign_nonexistent` - Error handling for non-existent campaigns
- `test_create_workflow` - Response Handler workflow creation
- `test_handle_response_nonexistent` - Error handling for non-existent conversations

### ⚠️ Service Tests (Requires database migrations)
- `test_generate_personalized_message` - Message generation
- `test_build_lead_context` - Lead context building

### ⚠️ API Tests (Requires database setup)
- Lead filtering tests
- Campaign CRUD tests

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_api_auth.py -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

## Test Fixtures

Available fixtures in `conftest.py`:
- `test_user` - Test user for authentication
- `test_lead` - Sample lead with all fields
- `test_campaign` - Sample campaign
- `sample_leads` - Multiple test leads

## Notes

- Tests use SQLite in-memory database for speed
- JWT authentication is tested with real token generation
- Agent workflows are tested for creation and error handling
- Some tests require database migrations to be run first

