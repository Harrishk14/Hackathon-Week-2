import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import FileChatMessageHistory
from langchain_community.callbacks.manager import get_openai_callback

load_dotenv()

class TNGovUltimateCRAGPipeline:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(current_dir) if current_dir.endswith('src') else current_dir
        self.index_dir = os.path.join(base_dir, "db", "faiss_index")
        self.memory_dir = os.path.join(base_dir, "db", "chat_history")
        os.makedirs(self.memory_dir, exist_ok=True)
        
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OPENAI_API_KEY missing from environment setup.")
            
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0) # Lowered to absolute 0 for strict consistency
        
        # 1. Initialize Semantic Vector Store
        self.db = FAISS.load_local(self.index_dir, self.embeddings, allow_dangerous_deserialization=True)
        faiss_retriever = self.db.as_retriever(search_kwargs={"k": 4})
        
        # 2. Extract Document Objects to Hydrate Lexical BM25 Matrix
        raw_docs = list(self.db.docstore._dict.values())
        bm25_retriever = BM25Retriever.from_documents(raw_docs)
        bm25_retriever.k = 3
        
        # 3. Formulate Robust Hybrid Ensemble Search Layer
        self.hybrid_retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, faiss_retriever], 
            weights=[0.4, 0.6]
        )
        
        # 4. Setup CRAG In-line Evaluator Logic
        # --- UPDATE THIS BLOCK IN YOUR rag_pipeline.py ---
        self.grader_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a lenient quality control auditor for Tamil Nadu government data chunks.
Your job is to determine if the context contains enough fragmented details, numbers, text fragments, or keywords to answer the user's question.

- If the context contains relevant data point fractions (even if short or raw table styles), grade it as "CORRECT".
- ONLY grade it as "INCORRECT" if the text is completely unrelated, blank, or belongs to an entirely different department topic.

Output a raw JSON object with exactly two keys:
1. "grade": "CORRECT" or "INCORRECT"
2. "rationale": "A brief sentence explaining your choice."

Context Documents:
{context}

User Question:
{question}"""),
        ])
        self.grader_chain = self.grader_prompt | self.llm | JsonOutputParser()

    def _format_docs(self, docs):
        return "\n\n".join(f"[Source: {doc.metadata.get('source_url', 'Portal Resource')}]\n{doc.page_content}" for doc in docs)

    def _get_message_history(self, session_id: str):
        history_file = os.path.join(self.memory_dir, f"{session_id}.json")
        return FileChatMessageHistory(history_file)

    def evaluate_and_route(self, inputs):
        """CRAG Gatekeeper: Validates retrieved documentation prior to generating answers."""
        query = inputs["question"]
        docs = self.hybrid_retriever.invoke(query)
        formatted_context = self._format_docs(docs)
        
        # Run local evaluation trace
        assessment = self.grader_chain.invoke({"context": formatted_context, "question": query})
        
        if assessment["grade"] == "INCORRECT":
            # Corrective Action: Inject fallback instructions if local text blocks fail the test
            return {
                "context": "CRAG_FALLBACK_ALERT: The database lacks verified operational documents for this specific detail.",
                "override_needed": True
            }
            
        return {
            "context": formatted_context,
            "override_needed": False,
            "sources": list(set(doc.metadata.get("source_url") for doc in docs if doc.metadata.get("source_url")))
        }

    def build_crag_chain(self):
        """Constructs the unified hybrid, conversational CRAG workflow block."""
        generation_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the master Tamil Nadu AI Portal Assistant. 
Answer the question accurately using the provided context snippets. 
- If the context contains 'CRAG_FALLBACK_ALERT', state politely that exact operational files or eligibility forms for this criteria aren't fully indexed yet, and tell them exactly which official department platform they need to look up.
- Never hallucinate, crosscheck rules meticulously, and state the correct managing department clearly.

Context Materials:
{context}"""),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}")
        ])

        # Core logic combining the hybrid retriever routing and the conversational engine
        core_workflow = (
            RunnableParallel({
                "routing_data": self.evaluate_and_route,
                "question": lambda x: x["question"],
                "history": lambda x: x["history"]
            })
            | {
                "context": lambda x: x["routing_data"]["context"],
                "question": lambda x: x["question"],
                "history": lambda x: x["history"],
                "sources": lambda x: x["routing_data"].get("sources", [])
            }
            | RunnableParallel({
                "answer": generation_prompt | self.llm | StrOutputParser(),
                "sources": lambda x: x["sources"]
            })
        )

        return RunnableWithMessageHistory(
            core_workflow,
            self._get_message_history,
            input_messages_key="question",
            history_messages_key="history",
            output_messages_key="answer"
        )

    def query_bot(self, user_query: str, session_key: str = "default_user"):
        chain = self.build_crag_chain()
        
        with get_openai_callback() as cb:
            output = chain.invoke(
                {"question": user_query},
                config={"configurable": {"session_id": session_key}}
            )
            metrics = {
                "prompt": cb.prompt_tokens,
                "completion": cb.completion_tokens,
                "cost": cb.total_cost
            }
            
        return {
            "answer": output["answer"], 
            "sources": output["sources"], 
            "metrics": metrics
        }

if __name__ == "__main__":
    bot = TNGovUltimateCRAGPipeline()
    res = bot.query_bot("Which department manages the CM Uzhavar Pathukapu Thittam?")
    print("\n[CRAG Active Output]:", res["answer"])