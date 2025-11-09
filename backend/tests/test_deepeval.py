"""
Pytest test for DeepEval evaluation
"""
import pytest
import json
import os
from tests.run_eval import run_evaluation


@pytest.mark.django_db
def test_deepeval_evaluation():
    """Run DeepEval evaluation and save results"""
    results = run_evaluation()
    
    # Verify results file was created
    assert os.path.exists("agent_evaluation_scores.json")
    
    # Verify results structure
    assert "t2sql_results" in results
    assert "rag_results" in results
    assert "router_results" in results
    assert "summary" in results
    
    # Load and verify saved results
    with open("agent_evaluation_scores.json", 'r') as f:
        saved_results = json.load(f)
    
    assert saved_results["summary"] is not None
    
    print("\n=== DeepEval Evaluation Results ===")
    print(json.dumps(saved_results["summary"], indent=2))

