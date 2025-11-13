# PolicyGuard 2.0 - Quick Start Guide

## Getting Started

PolicyGuard 2.0 is now running and ready to use! You can access:
- **Frontend**: The web interface at port 5000
- **Backend API**: The FastAPI server at port 8000
- **API Docs**: Interactive API documentation at http://localhost:8000/docs

## Step-by-Step Tutorial

### Step 1: Upload Your First Policy

1. Navigate to the **Admin** page (top navigation bar)
2. Fill in the policy upload form:
   - **Policy Name**: e.g., "Travel Policy", "Remote Work Policy"
   - **Version**: e.g., "1.0", "2023-Q1"
   - **Valid From**: The date this policy becomes effective (e.g., 01/01/2024)
   - **PDF File**: Upload your policy PDF document
3. Click **Upload Policy**
4. Monitor progress in the "Recent Jobs" section - the system will:
   - Extract text from the PDF
   - Identify tables and images
   - Split content into chunks
   - Generate vector embeddings (using OpenAI)
   - Store everything in the database

### Step 2: Ask Questions About Your Policies

1. Go to the **Chat** page (home page)
2. Optional: Set a temporal filter date to query policies "as of" a specific date
3. Type your question in the chat box, for example:
   - "What is the travel expense limit?"
   - "What are the requirements for remote work?"
   - "Explain the vacation policy like I'm 5"
   - "How did the expense policy change between 2023 and 2024?"
4. Click **Send** or press Enter
5. View the AI response with citations showing which policy sections were used

### Step 3: View Analytics

1. Navigate to the **Analytics** page
2. See metrics including:
   - Total queries processed
   - Average response time
   - Success rate
   - Query type distribution
   - Temporal patterns (when policies are being queried)

## Advanced Features

### Temporal Filtering
Use the date picker on the Chat page to query policies as they existed on a specific date:
- "What was the travel policy on 03/15/2023?"
- Leave blank to use the current date

### Query Modes
The system automatically classifies your questions into types:
- **Informational**: General policy questions
- **Compliance Check**: "Am I allowed to...?" questions
- **Update Check**: "What changed...?" questions
- **Contradiction Check**: "Are there conflicts...?" questions
- **Timeline-Specific**: Date-based queries
- **Comparative**: Version comparison queries

### Multi-Turn Conversations
The chat maintains context, so you can ask follow-up questions:
1. "What is the vacation policy?"
2. "How does it apply to new employees?" (remembers context)
3. "What about holidays?" (still in context)

### Policy Versioning
Upload multiple versions of the same policy with different valid_from dates:
- Travel Policy v1.0 (valid from 01/01/2023)
- Travel Policy v2.0 (valid from 07/01/2023)
- Travel Policy v3.0 (valid from 01/01/2024)

The system automatically retrieves the correct version based on your query date.

## Example Policies to Try

Here are some policy types that work well:

1. **HR Policies**
   - Vacation and PTO policies
   - Remote work policies
   - Code of conduct
   - Dress code policies

2. **Finance Policies**
   - Expense reimbursement policies
   - Travel and entertainment policies
   - Procurement policies

3. **IT Policies**
   - Security policies
   - Acceptable use policies
   - Data privacy policies

4. **Operations Policies**
   - Safety policies
   - Quality assurance policies
   - Customer service policies

## Tips for Best Results

### Creating Good Policies
- Use clear, structured PDFs with proper headings
- Include tables for limits, rates, and structured data
- Add effective dates in the policy document
- Use consistent formatting

### Asking Good Questions
- Be specific: "What is the international travel meal allowance?" vs "Tell me about travel"
- Use natural language: Ask as you would ask a colleague
- Provide context: "For new employees hired in 2024, what is the vacation policy?"
- Ask follow-ups: Build on previous answers for deeper understanding

### Monitoring Performance
- Check the Analytics page regularly to see:
  - Which policies are queried most often
  - What types of questions users ask
  - Response times and success rates
  - Coverage gaps (topics with no answers)

## Troubleshooting

### Policy Upload Issues
- Ensure PDF is not password-protected
- Check that PDF has extractable text (not scanned images)
- Verify the valid_from date format (MM/DD/YYYY)

### Chat Not Responding
- Check the Recent Jobs section to ensure policy ingestion completed
- Verify API keys are configured in Replit Secrets
- Check backend logs for errors

### Missing Citations
- The decision engine requires citations for all claims
- If a policy doesn't contain relevant information, the system will say so
- Upload more comprehensive policies or policy versions

## API Integration

For programmatic access, use the FastAPI backend:

```bash
# Health check
curl http://localhost:8000/api/health

# List policies
curl http://localhost:8000/api/policies

# Chat query
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the vacation policy?",
    "session_id": "test-session"
  }'

# Get analytics
curl http://localhost:8000/api/analytics?days=30
```

Full API documentation is available at: http://localhost:8000/docs

## Next Steps

1. Upload your organization's policies
2. Try different types of queries
3. Share the application with your team
4. Monitor analytics to understand usage patterns
5. Consider deploying to production using Replit's deployment features

## Support & Feedback

For technical documentation, see:
- README.md - System architecture and setup
- /docs endpoint - Interactive API documentation
- replit.md - Project structure and development notes

Enjoy using PolicyGuard 2.0!
