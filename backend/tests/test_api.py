import sys
import pytest
from pathlib import Path

# Add backend directory to sys.path
backend_path = Path(__file__).resolve().parent.parent
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture(scope="session")
def project_id():
    """
    Pytest fixture that ensures a benchmark sample project is seeded and returns its ID.
    Works seamlessly with pytest test runner.
    """
    res = client.post("/api/projects/seed-sample")
    assert res.status_code == 200
    data = res.json()
    assert "project_id" in data
    return data["project_id"]

def test_system_status():
    """Test 1: System health and database connectivity"""
    response = client.get("/api/system/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"]["connected"] is True
    print("\n✓ System status test passed: Database connected successfully.")

def test_seed_sample_project(project_id):
    """Test 2: Benchmark corpus seeding (Table 1 papers from synopsis)"""
    assert project_id is not None
    # Verify papers in project
    res = client.get(f"/api/papers?project_id={project_id}")
    assert res.status_code == 200
    papers = res.json()
    assert len(papers) >= 5
    print(f"✓ Benchmark sample seeding verified: {len(papers)} papers indexed.")

def test_companion_query(project_id):
    """Test 3: Module 1 - Research AI Companion RAG query"""
    query_payload = {
        "project_id": project_id,
        "query": "What are the common limitations of automated literature review and retrieval systems?"
    }
    response = client.post("/api/companion/query", json=query_payload)
    assert response.status_code == 200
    data = response.json()
    assert "content" in data
    assert len(data.get("sources", [])) > 0
    print(f"✓ Module 1 (Companion RAG) test passed: Retrieved {len(data['sources'])} sources.")

def test_generate_review(project_id):
    """Test 4: Module 2 - Literature Review Generator & Comparative Matrix"""
    payload = {
        "project_id": project_id,
        "focus_topic": "Retrieval-Augmented Literature Synthesis"
    }
    response = client.post("/api/reviews/generate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data.get("comparison_matrix", [])) >= 5
    print(f"✓ Module 2 (Literature Review) test passed: Matrix generated with {len(data['comparison_matrix'])} papers.")

def test_analyze_gaps(project_id):
    """Test 5: Module 3 - Explainable Research Gap Finder (XAI)"""
    payload = {
        "project_id": project_id
    }
    response = client.post("/api/gaps/analyze", json=payload)
    assert response.status_code == 200
    gaps = response.json()
    assert len(gaps) >= 3
    for g in gaps:
        assert "xai_reasoning" in g
        assert len(g.get("evidence_papers", [])) > 0
    print(f"✓ Module 3 (Explainable Gap Finder) test passed: {len(gaps)} gaps identified with XAI evidence.")

def test_paper_assistant(project_id):
    """Test 6: Module 4 - Research Paper Assistant (IEEE/ACM drafting & LaTeX export)"""
    payload = {
        "project_id": project_id,
        "title": "Empirical Verification of Explainable Research Gap Finding in Academic Systems",
        "target_venue": "IEEE / ACM Conference"
    }
    response = client.post("/api/drafts/generate", json=payload)
    assert response.status_code == 200
    draft = response.json()
    assert draft.get("abstract") is not None
    assert draft.get("introduction") is not None
    assert draft.get("problem_formulation") is not None
    assert draft.get("full_latex_document") is not None
    print(f"✓ Module 4 (Research Paper Assistant) test passed: Draft compiled for '{draft['title']}'.")

if __name__ == "__main__":
    print("--- RUNNING LUMORA COMPREHENSIVE INTEGRATION TESTS ---")
    test_system_status()
    # Direct script execution fallback for project_id
    res = client.post("/api/projects/seed-sample")
    pid = res.json()["project_id"]
    test_seed_sample_project(pid)
    test_companion_query(pid)
    test_generate_review(pid)
    test_analyze_gaps(pid)
    test_paper_assistant(pid)
    print("\n🎉 ALL 4 MODULES AND BACKEND DATABASE TESTS PASSED WITH 100% SUCCESS!")
