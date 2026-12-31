# AskHR- HR Policy Assistant

This project is a chat assistant that answers questions about company HR policies, such as leave, work from home, holidays, and notice periods.

## Live Deployement Link
https://hr-assistant-641815047111.us-central1.run.app/

## How it works

1. Policy documents are loaded and split into smaller pieces.
2. The pieces are converted into searchable representations and saved in Qdrant.
3. When someone asks a question, the assistant searches for relevant policy pieces.
4. A reranker sorts the search results by relevance.
5. Gemini uses the question and relevant policy text to write a response.

## Architecture
![Architecture](/assets/architecture.png)

## Main components

- **Streamlit chat page** — the screen where employees ask questions and read answers.
- **Policy documents** — text files in `data/` that provide the HR information.
- **Google Cloud Storage** — holds uploaded and processed policy documents.
- **Qdrant** — stores searchable policy information and returns relevant results.
- **Embeddings** — turn text into a format that helps the search find similar meanings, not only exact words.
- **Search and reranking** — find likely policy matches, then put the strongest matches first.
- **Conversation memory and cache** — keeps context during a conversation and can reuse answers to similar questions.
- **LangSmith** — can record information about AI requests to help monitor the app.

## Models and services

- **Gemini 3.5 Flash Lite** — writes answers to employee questions. The configured model can be changed with `LLM_MODEL_NAME`.
- **Gemini Embedding 2 Preview** — creates the searchable text representations.
- **Voyage Rerank 2.5 Lite** — reorders search results by how closely they match the question.
- **Qdrant** — stores and searches the policy representations.

## Run locally

1. Add the required service settings and keys to your local `.env` file. Do not share or commit this file.
2. Install the project packages:

   ```bash
   pip install -r requirements.txt
   ```

3. Prepare the policy search data:

   ```bash
   python ingest.py
   ```

4. Start the chat app:

   ```bash
   streamlit run app.py
   ```
