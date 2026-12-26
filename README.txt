PROJECT: Support Ticket Triage & Draft-with-Retry Agent

TECHNOLOGIES:
- Python
- LangGraph
- Groq LLM
- LangChain
- Knowledge Base

PROJECT FILES:
1. main.py - Main agent workflow
2. knowledge_base.py - Stores support information
3. tools.py - Contains deterministic tools
4. .env - Stores Groq API key

WORKFLOW:
1. Classify Ticket
2. Retrieve Context
3. Draft Reply
4. Verify Reply
5. Retry if rejected
6. Escalate to Human if verification fails again

HOW TO RUN:
1. Activate environment:
   .\.venv\Scripts\Activate.ps1

2. Run project:
   python main.py

TEST MESSAGES:

Billing:
I was charged twice for my order ORD101.

Bug:
My application crashes whenever I open it.

Access:
I cannot log in to my account.

Other:
I want to know about your services.

High Priority:
Someone accessed my account without permission.

IMPORTANT:
- Maximum 2 draft attempts.
- Approved replies finish the workflow.
- Failed high-risk tickets go to human support.
- Never share the Groq API key.





HOW TO GIVE INPUT:

Step 1: Run the project
python main.py

Step 2: Enter Ticket ID
Example: TICKET101

Step 3: Enter Customer Message
Example: I was charged twice for my order ORD101. Please check my payment.

MORE TEST INPUTS:

Test 1 - Billing
Ticket ID: TICKET101
Message: I was charged twice for my order ORD101.

Test 2 - Bug
Ticket ID: TICKET102
Message: My application crashes whenever I open it.

Test 3 - Access
Ticket ID: TICKET103
Message: I cannot log in to my account.

Test 4 - Other
Ticket ID: TICKET104
Message: I want to know about your services.

Test 5 - High Priority
Ticket ID: TICKET105
Message: Someone accessed my account without permission.

# Support Ticket Triage & Draft-with-Retry Agent

## 1. Project Overview

This project is an AI-powered customer support agent built using LangGraph and Groq LLM.

It accepts customer support messages, classifies tickets, retrieves relevant information from a local knowledge base, generates replies, and verifies them before approval.

If verification fails, the agent retries by improving the reply using the previous critique. High-risk tickets are escalated to human support.

## 2. Technologies Used

- Python
- LangGraph
- LangChain
- Groq LLM
- TypedDict
- Regular Expressions

## 3. Project Structure

support_ticket_agent/
│
├── main.py
├── knowledge_base.py
├── tools.py
├── .env
└── README.md

## 4. Agent Workflow

1. Customer submits a support ticket.
2. classify_ticket identifies the category and priority.
3. High-risk tickets are escalated to human support.
4. retrieve_context fetches relevant knowledge-base documents.
5. draft_reply generates a customer response.
6. verify_reply checks the response for correctness, tone, and policy compliance.
7. If verification fails, the agent retries up to two attempts.
8. If verification passes, the reply is approved.
9. If verification still fails, the ticket is escalated.

## 5. Ticket Categories

- Billing
- Bug
- Access
- Other

## 6. Tools

### lookup_order_status()
Checks the status of an order using a sample order database.

### policy_check()
Checks whether the ticket category is valid.

## 7. Retry Mechanism

The agent allows a maximum of two drafting attempts.

If the first reply fails verification, the critique is passed to the drafting node to improve the next response.

If the second attempt also fails, the ticket is escalated to human support.

## 8. Test Cases

| Test | Input | Expected Result |
|---|---|---|
| Happy Path | Duplicate payment issue | Reply approved |
| Retry Test | Login problem | First attempt rejected, second approved |
| Escalation | Hacked account | Human support escalation |

Note: The retry test uses simulated verification results to demonstrate the retry workflow. Normal operation uses the LLM-based verifier.

## 9. Audit Trail

The agent records important activities, including:

- Ticket classification
- Knowledge-base retrieval
- Reply generation attempts
- Verification results
- Human escalation

## 10. Conclusion

This project demonstrates an AI-based customer support workflow using LangGraph. It combines ticket classification, retrieval, response generation, verification, retry handling, deterministic tools, and human escalation.