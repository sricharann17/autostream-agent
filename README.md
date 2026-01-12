# AutoStream – Social-to-Lead Agentic Workflow

AutoStream is a conversational AI agent designed to handle social-media inquiries, provide accurate product information, and convert high-intent users into qualified leads through a structured, state-driven workflow.

The system demonstrates how agentic design patterns can be applied to real-world business use cases such as customer support, product discovery, and lead generation.

## 🚀 How to Run the Project Locally

### Prerequisites
- Python 3.9 or higher
- An OpenAI API key

### Setup Instructions
- Clone the repository
  ```
  git clone <repository-url>
  cd autostream-agent
  ```

- Create and activate a virtual environment
  - Windows
    ```
    python -m venv venv
    venv\Scripts\activate
    ```
  - macOS / Linux
    ```
    python3 -m venv venv
    source venv/bin/activate
    ```

- Install dependencies
  ```
  python -m pip install -r requirements.txt
  ```

- Configure environment variables
  - Create a .env file in the project root:
    ```
    OPENAI_API_KEY=your_openai_api_key_here
    ```

- Run the agent tests
  ```
  python test_agent.py
  ```
  This will simulate greeting, pricing inquiry, and lead capture flows.

## 🏗️ Architecture Explanation

This project uses LangGraph to build a deterministic, state-driven conversational agent instead of a single monolithic LLM chain.

LangGraph was chosen because it allows explicit control over conversation flow through nodes and conditional transitions. This is critical for real-world agentic systems where different behaviors are required based on user intent, such as switching from information delivery to lead capture.

The agent maintains a shared AgentState object across conversation turns. This state stores the conversation history, current intent, collected lead details, knowledge base content, and flow-specific flags. By persisting this state, the agent remembers prior user inputs, avoids repeating greetings, and progresses logically through multi-step workflows like lead qualification.

The architecture is modular:

- Intent Classification Node detects user intent.
- RAG Node retrieves grounded answers from a local knowledge base.
- Lead Collection Node gathers user details step-by-step.
- Tool Execution Node captures leads safely after validation.

This approach ensures reliability, debuggability, and easy extensibility.

## 📲 WhatsApp Deployment Using Webhooks

To deploy this agent on WhatsApp, the system can be integrated using the WhatsApp Business Cloud API and webhooks.

Incoming WhatsApp messages would trigger a webhook call to a backend service hosting this agent. Each message would be passed to the agent’s chat() method, along with a session identifier (such as the user’s phone number). The agent’s state would be stored per user to maintain conversation continuity.

The agent’s response would then be sent back to WhatsApp using the Cloud API’s message endpoint. Lead data collected by the agent can be stored in a database or forwarded to a CRM system.

This webhook-based approach allows the same agent logic to be reused across platforms such as WhatsApp, Instagram, or web chat with minimal changes.

## 📌 Key Highlights
- State-driven conversational workflow using LangGraph
- Grounded responses using a local knowledge base (no hallucination)
- Robust multi-step lead capture with validation
- Easily deployable across messaging platforms
- Designed with real-world business automation in mind
