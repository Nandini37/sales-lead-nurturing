"""
DeepEval evaluation script for agent performance
"""
import pytest
from deepeval import evaluate
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, ContextualRelevancyMetric
from deepeval.test_case import LLMTestCase
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from agents.router_agent import RouterAgent
from agents.tools.t2sql_tool import T2SQLTool
from agents.tools.rag_tool import DocumentRAGTool
import json
import logging

logger = logging.getLogger(__name__)


# Test cases for evaluation
T2SQL_TEST_CASES = [
    {
        "input": "How many leads are in the database?",
        "expected_output": "A number representing the count of leads",
        "context": "Database query about lead count"
    },
    {
        "input": "Show me all leads with status 'Not Connected'",
        "expected_output": "List of leads with Not Connected status",
        "context": "Filtering leads by status"
    },
    {
        "input": "Find leads who enquired about Altura with budget greater than 500000",
        "expected_output": "List of leads matching the criteria",
        "context": "Complex query with multiple filters"
    }
]

RAG_TEST_CASES = [
    {
        "input": "What are the facilities and amenities in this property?",
        "expected_output": "Information about property facilities and amenities",
        "context": "Property brochure information"
    },
    {
        "input": "What unit types are available?",
        "expected_output": "List of available unit types",
        "context": "Property unit information"
    },
    {
        "input": "What is the location and connectivity?",
        "expected_output": "Location details and connectivity information",
        "context": "Property location information"
    }
]


def evaluate_t2sql():
    """Evaluate T2SQL tool performance"""
    logger.info("Evaluating T2SQL tool...")
    
    test_cases = []
    for test_case in T2SQL_TEST_CASES:
        try:
            # Execute query
            result = T2SQLTool.execute_query(test_case["input"])
            
            if result.get('success'):
                actual_output = T2SQLTool.format_response(
                    test_case["input"],
                    result
                )
            else:
                actual_output = f"Error: {result.get('error', 'Unknown error')}"
            
            # Create test case
            llm_test_case = LLMTestCase(
                input=test_case["input"],
                actual_output=actual_output,
                expected_output=test_case["expected_output"],
                context=test_case["context"]
            )
            test_cases.append(llm_test_case)
            
        except Exception as e:
            logger.error(f"Error in T2SQL test case: {e}")
            continue
    
    # Evaluate with metrics
    metrics = [
        AnswerRelevancyMetric(threshold=0.7),
        FaithfulnessMetric(threshold=0.7)
    ]
    
    results = []
    for test_case in test_cases:
        for metric in metrics:
            try:
                metric.measure(test_case)
                results.append({
                    "test_case": test_case.input,
                    "metric": metric.__class__.__name__,
                    "score": metric.score,
                    "reason": metric.reason,
                    "success": metric.success
                })
            except Exception as e:
                logger.error(f"Error evaluating metric: {e}")
                results.append({
                    "test_case": test_case.input,
                    "metric": metric.__class__.__name__,
                    "error": str(e)
                })
    
    return results


def evaluate_rag():
    """Evaluate Document RAG tool performance"""
    logger.info("Evaluating Document RAG tool...")
    
    test_cases = []
    for test_case in RAG_TEST_CASES:
        try:
            # Execute RAG query
            result = DocumentRAGTool.query_and_answer(test_case["input"])
            
            if result.get('success'):
                actual_output = result.get('answer', 'No answer generated')
            else:
                actual_output = f"Error: {result.get('error', 'Unknown error')}"
            
            # Create test case
            llm_test_case = LLMTestCase(
                input=test_case["input"],
                actual_output=actual_output,
                expected_output=test_case["expected_output"],
                context=test_case["context"]
            )
            test_cases.append(llm_test_case)
            
        except Exception as e:
            logger.error(f"Error in RAG test case: {e}")
            continue
    
    # Evaluate with metrics
    metrics = [
        AnswerRelevancyMetric(threshold=0.7),
        FaithfulnessMetric(threshold=0.7),
        ContextualRelevancyMetric(threshold=0.7)
    ]
    
    results = []
    for test_case in test_cases:
        for metric in metrics:
            try:
                metric.measure(test_case)
                results.append({
                    "test_case": test_case.input,
                    "metric": metric.__class__.__name__,
                    "score": metric.score,
                    "reason": metric.reason,
                    "success": metric.success
                })
            except Exception as e:
                logger.error(f"Error evaluating metric: {e}")
                results.append({
                    "test_case": test_case.input,
                    "metric": metric.__class__.__name__,
                    "error": str(e)
                })
    
    return results


def evaluate_router_agent():
    """Evaluate Router Agent performance"""
    logger.info("Evaluating Router Agent...")
    
    test_cases = [
        {
            "input": "How many leads are in the database?",
            "expected_route": "t2sql"
        },
        {
            "input": "What are the facilities and amenities?",
            "expected_route": "rag"
        },
        {
            "input": "Show me leads with budget between 300k and 500k",
            "expected_route": "t2sql"
        }
    ]
    
    results = []
    for test_case in test_cases:
        try:
            result = RouterAgent.query(test_case["input"])
            
            route_correct = result.get('route') == test_case["expected_route"]
            
            results.append({
                "test_case": test_case["input"],
                "expected_route": test_case["expected_route"],
                "actual_route": result.get('route'),
                "correct": route_correct,
                "has_result": bool(result.get('result'))
            })
            
        except Exception as e:
            logger.error(f"Error in router test case: {e}")
            results.append({
                "test_case": test_case["input"],
                "error": str(e)
            })
    
    return results


def run_evaluation():
    """Run complete evaluation suite"""
    logger.info("Starting DeepEval evaluation...")
    
    all_results = {
        "t2sql_results": [],
        "rag_results": [],
        "router_results": [],
        "summary": {}
    }
    
    try:
        # Evaluate T2SQL
        t2sql_results = evaluate_t2sql()
        all_results["t2sql_results"] = t2sql_results
        
        # Calculate T2SQL scores
        t2sql_scores = [r.get('score', 0) for r in t2sql_results if 'score' in r]
        all_results["summary"]["t2sql_avg_score"] = sum(t2sql_scores) / len(t2sql_scores) if t2sql_scores else 0
        all_results["summary"]["t2sql_success_rate"] = sum(1 for r in t2sql_results if r.get('success', False)) / len(t2sql_results) if t2sql_results else 0
        
    except Exception as e:
        logger.error(f"Error in T2SQL evaluation: {e}")
        all_results["t2sql_results"] = [{"error": str(e)}]
    
    try:
        # Evaluate RAG
        rag_results = evaluate_rag()
        all_results["rag_results"] = rag_results
        
        # Calculate RAG scores
        rag_scores = [r.get('score', 0) for r in rag_results if 'score' in r]
        all_results["summary"]["rag_avg_score"] = sum(rag_scores) / len(rag_scores) if rag_scores else 0
        all_results["summary"]["rag_success_rate"] = sum(1 for r in rag_results if r.get('success', False)) / len(rag_results) if rag_results else 0
        
    except Exception as e:
        logger.error(f"Error in RAG evaluation: {e}")
        all_results["rag_results"] = [{"error": str(e)}]
    
    try:
        # Evaluate Router
        router_results = evaluate_router_agent()
        all_results["router_results"] = router_results
        
        # Calculate Router accuracy
        correct_routes = sum(1 for r in router_results if r.get('correct', False))
        all_results["summary"]["router_accuracy"] = correct_routes / len(router_results) if router_results else 0
        
    except Exception as e:
        logger.error(f"Error in Router evaluation: {e}")
        all_results["router_results"] = [{"error": str(e)}]
    
    # Save results
    output_file = "agent_evaluation_scores.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    logger.info(f"Evaluation complete. Results saved to {output_file}")
    
    return all_results


if __name__ == "__main__":
    import django
    import os
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
    django.setup()
    
    results = run_evaluation()
    print("\n=== Evaluation Summary ===")
    print(json.dumps(results["summary"], indent=2))

