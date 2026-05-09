# 📄 InfoVerse Query Master

This project is a Retrieval-Augmented Generation (RAG) based conversational AI application that allows users to upload documents and interact with them through a chat interface. Instead of answering purely from a language model’s internal knowledge, the system retrieves relevant information from uploaded files and uses that context to generate grounded responses. The application was built to explore how modern LLMs can be combined with vector databases and retrieval pipelines to create more reliable and context-aware AI systems.

---

# What is RAG?

Retrieval-Augmented Generation (RAG) is an architecture that combines:

- **Retrieval** → searching relevant information from external data
- **Generation** → generating natural language responses using LLMs

Traditional language models may hallucinate or provide generic responses because they only rely on pretrained knowledge.

RAG solves this by:
1. Retrieving relevant document chunks
2. Injecting them into the prompt
3. Generating responses grounded in the retrieved context

This makes responses:
- more accurate,
- more explainable,
- and document-aware.

---

# Project Workflow

The application follows a complete RAG pipeline from document ingestion to response generation.

![Home Page](assets/workflow.png)

---

# Application Workflow

The application follows a complete Retrieval-Augmented Generation (RAG) pipeline that transforms uploaded documents into searchable semantic knowledge and uses that knowledge to generate context-aware responses.

Each stage of the workflow is modular and designed to mimic how modern production RAG systems operate.

---

# 1. Document Upload

The workflow begins with document ingestion through the Streamlit interface. Users can upload multiple documents simultaneously using the sidebar upload component. The uploaded files are immediately displayed under the **“Your Data”** section, allowing users to keep track of the currently indexed knowledge sources.

The application currently supports:
- PDF documents (`.pdf`)
- Microsoft Word documents (`.docx`)
- Plain text files (`.txt`)

The upload pipeline is dynamic, meaning documents can also be added during an active chat session. When a new file is uploaded:
1. the current chat pauses,
2. the document is processed and indexed,
3. embeddings are stored in the vector database,
4. and the chat session resumes automatically.

This allows the knowledge base to grow incrementally during interaction.

---

# 2. Text Extraction

Once documents are uploaded, the system extracts raw textual content from each file using format-specific loaders. Different extraction strategies are used depending on the document type because each format stores information differently internally.

### .PDF Extraction
PDF files are processed page-by-page using PDF parsing utilities.  
The text from every page is extracted sequentially and combined into a single textual stream.

This approach preserves:
- reading order,
- contextual continuity,
- and document structure as much as possible.


### .DOCX Extraction
Word documents are processed paragraph-wise using document object models.

The loader extracts:
- headings,
- paragraphs,
- and formatted textual sections.

This produces cleaner semantic structure compared to raw binary extraction.


### .TXT Extraction
Text files are directly read using standard file reading methods since they already contain raw textual content.

The extracted content from all file formats is normalized into a unified text representation before entering the chunking pipeline.

---

# 3. Chunking

Large documents cannot be directly embedded efficiently because embedding models have context length limitations and retrieval quality decreases when extremely large text blocks are stored as a single unit.

To solve this, the extracted text is divided into smaller semantic chunks before embedding generation.

The project uses LangChain’s `RecursiveCharacterTextSplitter` for chunking.

Unlike fixed-size splitting approaches that blindly cut text after a certain number of characters, the recursive splitter attempts to preserve semantic structure by recursively checking multiple separator levels such as:
1. paragraph breaks,
2. line breaks,
3. sentence boundaries,
4. spaces,
5. and finally character-level splitting only when necessary.

This strategy helps maintain contextual continuity inside each chunk and significantly improves semantic retrieval quality.

The chunking process is configured using:
- `chunk_size`
- and `chunk_overlap`

### Chunk Size
Chunk size controls how much text is stored inside a single chunk.

Larger chunks:
- preserve more context,
- but may introduce irrelevant information during retrieval.

Smaller chunks:
- improve retrieval precision,
- but may lose surrounding context.

The project uses balanced chunk sizes to optimize both retrieval relevance and contextual completeness.



### Chunk Overlap
Chunk overlap ensures that adjacent chunks share a portion of text with one another. This prevents important information from being lost at chunk boundaries.
For example, if a sentence begins near the end of one chunk and continues into the next, overlap helps preserve continuity so the retrieval system can still access the complete semantic meaning.


### Why Recursive Chunking Was Chosen

Recursive chunking was selected because it:
- preserves semantic structure better than fixed splitting,
- improves retrieval quality,
- reduces fragmented context,
- and integrates efficiently with LangChain-based RAG pipelines.

This becomes especially important for:
- research papers,
- reports,
- technical documentation,
- and long-form structured content.


### Metadata Association

Each generated chunk is stored together with metadata such as:
- source filename,
- chunk index,
- and document association.

This metadata later helps the application:
- identify which document contributed to an answer,
- display reasoning references,
- and improve explainability during retrieval.

---

# 4. Embedding Generation

After chunking, each chunk is converted into vector embeddings using OpenAI embedding models. Embeddings are dense numerical vector representations that capture the semantic meaning of text.

Instead of relying on exact keyword matching, embeddings allow the system to perform semantic similarity search. This means:
- related concepts,
- paraphrased information,
- and semantically similar text

which can still be retrieved even when exact wording differs.

For example, queries like:
- “annual revenue”
- “company earnings”
- “financial performance”

This may retrieve similar chunks because their semantic representations are closely aligned in vector space. Each chunk embedding is generated independently and then stored for future retrieval.

---

# 5. Vector Storage using ChromaDB

The generated embeddings are stored inside ChromaDB, which acts as the semantic memory layer of the application.

ChromaDB stores:
- embeddings,
- chunk text,
- and associated metadata.

The database enables efficient nearest-neighbor similarity search between:
- user queries
- and stored document chunks.

The project uses persistent ChromaDB storage, meaning embeddings remain available across application restarts and do not need to be regenerated repeatedly. This persistence layer significantly improves performance and scalability for larger document collections.

ChromaDB was chosen because it:
- is lightweight,
- integrates easily with Python,
- supports persistence,
- and works well for local RAG applications.

---

# 6. Query Processing

When the user submits a query through the chat interface, the query undergoes the same semantic embedding process as document chunks.

The workflow is as follows:

### Step 1 — Query Embedding
The user query is converted into an embedding vector using the same embedding model used during ingestion.

Using the same embedding space ensures semantic consistency between:
- stored chunks
- and incoming queries.


### Step 2 — Similarity Retrieval
- The query embedding is compared against all stored document embeddings inside ChromaDB.
- The retriever returns the top-k most semantically relevant chunks based on vector similarity.
- These retrieved chunks form the contextual knowledge base for answer generation.


### Step 3 — Prompt Construction
The retrieved chunks are injected into a structured prompt template along with the user query.

The prompt instructs the language model to:
- answer only using retrieved context,
- avoid hallucination,
- and provide structured responses.


### Step 4 — LLM Inference
The final prompt is sent to the OpenAI chat model for response generation. The language model synthesizes the retrieved information into a coherent natural language response.

---

# 7. Response Generation

Responses are generated using OpenAI chat completion models.

The assistant is explicitly instructed to produce:
- structured markdown,
- headings,
- paragraphs,
- numbered explanations,
- bullet points,
- and tables whenever appropriate.

This improves readability and creates a more polished conversational experience compared to plain-text responses.

The project also supports streaming response generation.  
Instead of waiting for the entire response to complete, tokens are streamed incrementally to the UI, creating a real-time conversational experience similar to modern AI assistants.

Streaming improves:
- responsiveness,
- perceived speed,
- and overall user interaction quality.

---

# 8. Explainability / Reasoning

One of the key goals of the project is transparency. For every generated response, users can optionally inspect the reasoning pipeline through the **“Show Reasoning”** functionality.

The reasoning section displays:
- retrieved chunks,
- source filenames,
- and contextual references used during retrieval.

This allows users to understand:
- where the information came from,
- why a particular response was generated,
- and which document contributed to the answer.

This explainability layer improves:
- trustworthiness,
- debuggability,
- and interpretability of the RAG system.

---

# 9. Persistent Storage

The application includes persistent storage layers to ensure that indexed knowledge and chat sessions survive reruns and future sessions.

The system persistently stores:
- vector embeddings,
- uploaded document knowledge,
- chat history,
- and exported PDF conversations.

### ChromaDB Persistence
ChromaDB stores embeddings on disk so documents do not need to be reprocessed repeatedly.


### SQLite Chat Persistence
Chat conversations are stored using SQLite, allowing:
- chat restoration,
- session continuity,
- and historical conversation tracking.


### PDF Export Persistence
Generated chat PDFs are automatically saved into the history directory for later reference. This persistence architecture makes the application behave more like a real AI knowledge assistant rather than a temporary demo chatbot.

---

# Features

## 📁 Multi-Document Support

The application supports uploading and querying multiple documents simultaneously. Users can interact with information spread across PDFs, Word documents, and text files within a single chat session, allowing the retrieval system to search across all indexed knowledge sources together.


## 💬 Conversational Chat Interface

The system provides a conversational chat-based interface inspired by modern AI assistants. Users can ask natural language questions and receive structured, context-aware responses in an interactive format.


## 🧠 Context-Aware Retrieval

Instead of generating responses purely from pretrained model knowledge, the application retrieves relevant information from uploaded documents before generating an answer. This retrieval-based approach improves factual grounding and reduces hallucination.


## 🔍 Explainable Responses

Each generated response includes an optional reasoning view that allows users to inspect the retrieved chunks, source documents, and contextual references used during generation. This improves transparency and helps users understand how answers were produced.


## 💾 Chat Export

Chat conversations can be exported as formatted PDF documents. The exported files preserve structured formatting such as headings, markdown styling, bullet points, numbered lists, and tables to maintain readability outside the application.


## 🗃 Persistent Vector Database

The application uses persistent ChromaDB storage to retain document embeddings across sessions. This prevents repeated re-indexing of uploaded files and enables faster retrieval during future interactions.


## 🕸 Knowledge Graph Memory (Experimental)

The project includes an experimental knowledge graph memory module intended for future long-term conversational memory and relationship mapping between concepts. This component is designed as a foundation for future agentic and memory-aware AI workflows.

---

# Installation

## Clone the Repository

Begin by cloning the project repository to your local machine.

```bash
git clone https://github.com/himmu-01/InfoVerse-Query-Master.git

cd InfoVerse-Query-Master
```


## Create a Virtual Environment

It is recommended to use a virtual environment to isolate project dependencies.

### Linux / Mac

```bash
python -m venv venv

source venv/bin/activate
```

### Windows

```cmd
python -m venv venv

venv\Scripts\activate
```


## Install Dependencies

Install all required Python packages using the provided requirements file.

```bash
pip install -r requirements.txt
```


## Configure OpenAI API Key

The application uses OpenAI APIs for embedding generation and response generation.

### Linux / Mac

```bash
export OPENAI_API_KEY="your_api_key"
```

### Windows

```cmd
set OPENAI_API_KEY=your_api_key
```


## Run the Application

Start the Streamlit application using:

```bash
streamlit run app.py
```

Once the server starts, open the provided local URL in your browser to access the application.

---

# Future Improvements

The current implementation focuses on building a modular and explainable RAG pipeline, but several improvements are planned to further extend the system toward a production-scale AI knowledge assistant.
Some planned enhancements include:

- Migrating the backend to FastAPI for scalable API-based architecture
- Building a dedicated React frontend for improved UI/UX
- Implementing hybrid retrieval combining vector search and keyword search
- Adding citation-aware answer generation
- Integrating Neo4j-based knowledge graphs for advanced memory representation
- Supporting multi-user authentication and workspace isolation
- Introducing agentic workflows and tool-using AI agents
- Adding cloud deployment and containerized infrastructure
- Implementing document summarization and semantic search dashboards
- Supporting streaming document ingestion and background indexing pipelines

These improvements are intended to make the system more scalable, maintainable, and production-ready for real-world AI applications.

---

# Closing Notes

This project was built as an exploration of Retrieval-Augmented Generation systems and how modern language models can interact more effectively with private document collections.
Rather than focusing only on basic chatbot functionality, the implementation emphasizes:
- contextual retrieval,
- explainability,
- persistence,
- modular architecture,
- and extensibility for future improvements.

The goal of the project is to move beyond simple prompt-response systems and toward intelligent knowledge assistants capable of grounded reasoning over user-provided information.
As the project evolves, future iterations will focus on improving scalability, memory systems, retrieval quality, and long-term conversational intelligence.
````
