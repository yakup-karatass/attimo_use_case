# AI Engineer Intern

# Take Home Assessment

## 1) Assessment Details

### Project Title

AI Knowledge Assistant (RAG + LLM + Streamlit)

### Objective

Build a small AI application that answers user questions using uploaded documents. The
system must use:
● Embeddings + similarity search to retrieve relevant content
● An LLM to generate answers using retrieved context
● A Streamlit interface for interaction
This assessment evaluates:
● Python fundamentals and clean engineering practices
● Practical LLM integration with error handling
● Understanding of embeddings and retrieval
● Ability to deliver a working end-to-end application
● Performance awareness and basic optimization

## 2) Must Have

### A) Streamlit Interface (Required)

The Streamlit app must include:

1. **Document Upload / Ingestion**
    ○ Upload documents through the UI (pdf/txt/md)
    ○ Show ingestion status (success/failure)
2. **Question Answering**
    ○ Input box for questions
    ○ Display the answer clearly
    ○ Display sources used (file name + chunk ID or snippet)


3. **Usability**
    ○ Clear error messages
    ○ Show which documents are currently loaded
    ○ Option to reset or re-upload documents

### B) Retrieval System (Embeddings + Similarity Search)

The system must:
● Split documents into chunks
● Generate embeddings
● Store them in a vector database (ChromaDB / Pinecone / Weaviate / equivalent)
● Retrieve the most relevant chunks for a given question

### C) LLM Integration (Grounded Answers)

The final answer must:
● Use retrieved content as context
● Include references to the retrieved sources
● Avoid making up answers when information is not present in the documents

### D) Performance Requirement (Mandatory)

**Inference time must be less than 5 seconds.**
Definition of inference time for this assessment:
● Time from clicking “Ask” in Streamlit
to the answer being displayed to the user.
To meet this requirement, candidates are expected to implement practical performance choices
such as:
● Limiting retrieved chunks (example: top 3–5)
● Keeping context size controlled (do not pass entire documents)
● Using a fast LLM model option when possible
● Caching embeddings and document indexing (so ingestion is not repeated)
● Avoiding unnecessary recomputation on each question
The solution must not feel slow or blocked for normal questions.

### E) Reliability and Engineering Practices

Must include:


```
● Proper Python project structure (not a single script)
● Dependency management (requirements.txt or pyproject.toml)
● Virtual environment support
● Input validation (empty question, missing documents)
● Clear error handling for API failures (timeouts, rate limits, missing key)
● Basic logging or meaningful debug output
```
### F) Git and Documentation

Must include:
● GitHub repository with meaningful commits
● README containing:
○ Setup instructions
○ How to run Streamlit
○ How ingestion works
○ How retrieval works
○ Prompt approach (brief)
○ Performance strategy (how you ensured < 5 seconds)
○ Limitations and future improvements

## 3) Nice to Have

### Deployment

```
● Deployed Streamlit app (any platform)
● Deployed backend if separated
● Vercel deployment is a plus but not required
```
### Better Retrieval and Answer Quality

```
● Better chunking strategy (overlap, headings, metadata)
● Cleaner and more consistent citations
● Stronger “I don’t know” handling
```
### Product Improvements

```
● Conversation history in Streamlit
● Streaming responses
● Filters by document or category
```
## 4) Success Criteria


### 1. End-to-End Functionality

```
● Documents can be uploaded and processed
● Questions return answers grounded in retrieved content
● Sources are displayed clearly
```
### 2. Performance

```
● Inference time is consistently under 5 seconds for normal questions
● Candidate explains how they achieved this
```
### 3. Engineering Quality

```
● Clean Python code structure
● Proper error handling and input validation
● Dependencies and setup are straightforward
```
### 4. Correct Retrieval Usage

```
● Embeddings and similarity search are implemented correctly
● Retrieved chunks are relevant and used in the final response
```
### 5. Communication

```
● README is clear and complete
● Candidate can explain design choices and tradeoffs
```

