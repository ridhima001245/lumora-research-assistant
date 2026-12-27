import json
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models import Paper, PaperChunk, ChatSession, ChatMessage
from app.services.vector_store import vector_store
from app.services.llm_service import llm_service
from app.schemas.chat import SourceCitation

class CompanionService:
    def process_query(
        self, 
        db: Session, 
        project_id: int, 
        query: str, 
        session_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Executes interactive RAG query: retrieves top chunks, builds context,
        calls LLM, and persists message + source citations to DB.
        """
        # Ensure session exists
        if not session_id:
            session = ChatSession(project_id=project_id, title=query[:40] + ("..." if len(query) > 40 else ""))
            db.add(session)
            db.commit()
            db.refresh(session)
            session_id = session.id
        else:
            session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if not session:
                session = ChatSession(project_id=project_id, title=query[:40])
                db.add(session)
                db.commit()
                db.refresh(session)
                session_id = session.id

        # Save user message
        user_msg = ChatMessage(session_id=session_id, role="user", content=query)
        db.add(user_msg)
        db.commit()

        # Retrieve candidate chunks from papers in this project
        chunks = (
            db.query(PaperChunk, Paper.title, Paper.authors, Paper.publication_year)
            .join(Paper, Paper.id == PaperChunk.paper_id)
            .filter(Paper.project_id == project_id)
            .all()
        )

        chunk_dicts = []
        for c, title, authors, year in chunks:
            chunk_dicts.append({
                "chunk_id": c.id,
                "paper_id": c.paper_id,
                "paper_title": title,
                "paper_authors": authors,
                "publication_year": year,
                "section_type": c.section_type or "General",
                "content": c.content,
            })

        # Top-K semantic retrieval
        top_chunks = vector_store.search_top_k(query, chunk_dicts, k=5)

        # Call LLM service
        answer = llm_service.generate_chat_response(query, top_chunks)

        # Format source citations
        citations = []
        for tc in top_chunks:
            snippet = tc["content"][:220].strip() + ("..." if len(tc["content"]) > 220 else "")
            citations.append({
                "paper_id": tc["paper_id"],
                "paper_title": tc["paper_title"],
                "section_type": tc["section_type"],
                "similarity_score": tc["similarity_score"],
                "snippet": snippet
            })

        # Persist assistant response
        assistant_msg = ChatMessage(
            session_id=session_id,
            role="assistant",
            content=answer,
            sources_json=json.dumps(citations)
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        return {
            "session_id": session_id,
            "message_id": assistant_msg.id,
            "role": "assistant",
            "content": answer,
            "sources": citations,
            "created_at": assistant_msg.created_at
        }

companion_service = CompanionService()
