"""
Advanced Reasoning Engine - Provides chain-of-thought reasoning, 
multi-step planning, and self-reflection capabilities
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from datetime import datetime

from .config import AssistantConfig
from .memory_system import MemorySystem


class ReasoningError(RuntimeError):
    """Raised when reasoning operations fail"""
    pass


class ReasoningChain:
    """Represents a chain-of-thought reasoning process"""

    def __init__(self, task: str, memory: MemorySystem):
        self.task = task
        self.memory = memory
        self.steps: List[Dict[str, Any]] = []
        self.current_step = 0
        self.confidence_score = 0.0
        self.start_time = datetime.now()

    def add_step(self, step_type: str, content: str, reasoning: str, confidence: float = 0.8) -> None:
        """Add a reasoning step to the chain"""
        self.steps.append({
            "number": len(self.steps) + 1,
            "type": step_type,  # "problem_analysis", "option_generation", "evaluation", "decision", "reflection"
            "content": content,
            "reasoning": reasoning,
            "confidence": confidence,
            "timestamp": datetime.now().isoformat()
        })
        self.current_step = len(self.steps)

    def get_chain_summary(self) -> str:
        """Get human-readable summary of reasoning chain"""
        summary = f"Reasoning for: {self.task}\n"
        summary += f"Steps: {len(self.steps)}\n"
        for step in self.steps:
            summary += f"\n[Step {step['number']}: {step['type'].upper()}]\n"
            summary += f"Content: {step['content']}\n"
            summary += f"Reasoning: {step['reasoning']}\n"
        return summary

    def export_chain(self) -> Dict[str, Any]:
        """Export chain as structured data"""
        return {
            "task": self.task,
            "steps": self.steps,
            "total_steps": len(self.steps),
            "confidence_score": self.confidence_score,
            "duration_seconds": (datetime.now() - self.start_time).total_seconds()
        }


class AdvancedReasoner:
    """
    Advanced reasoning engine that performs:
    - Chain-of-thought problem decomposition
    - Multi-step planning
    - Option evaluation
    - Self-reflection and learning
    - Error recovery based on past patterns
    """

    def __init__(self, memory: MemorySystem, cfg: AssistantConfig):
        self.memory = memory
        self.cfg = cfg
        self.current_reasoning: Optional[ReasoningChain] = None

    def decompose_problem(self, problem: str) -> ReasoningChain:
        """
        Decompose a complex problem into steps.
        Returns a ReasoningChain with analysis.
        """
        chain = ReasoningChain(problem, self.memory)

        # Step 1: Problem Analysis
        chain.add_step(
            step_type="problem_analysis",
            content=problem,
            reasoning="Breaking down the problem into its core components and identifying constraints.",
            confidence=0.9
        )

        # Step 2: Goal Clarification
        chain.add_step(
            step_type="goal_clarification",
            content=f"Primary goal: Solve '{problem}'",
            reasoning="Defining what success looks like and what constraints we must respect.",
            confidence=0.85
        )

        self.current_reasoning = chain
        return chain

    def generate_options(self, problem: str, max_options: int = 3) -> List[str]:
        """
        Generate multiple approaches to solve a problem.
        Uses past decisions to inform new options.
        """
        options = []

        # Check similar past decisions
        similar = self.memory.get_similar_decisions(problem[:30], limit=3)
        if similar and similar[0]["success"]:
            options.append(f"Proven approach: {similar[0]['decision']}")

        # Generate original approaches
        options.append(f"Direct approach: Analyze the problem systematically and find the solution.")
        options.append(f"Iterative approach: Test hypotheses and refine based on feedback.")
        if len(options) < max_options:
            options.append(f"Collaborative approach: Break into subproblems and solve independently.")

        return options[:max_options]

    def evaluate_option(self, option: str, criteria: List[str]) -> Dict[str, Any]:
        """
        Evaluate an option against multiple criteria.
        Returns scores and reasoning.
        """
        scores = {}
        for criterion in criteria:
            # Default scoring - can be enhanced with ML
            if criterion == "safety":
                scores[criterion] = 0.95  # Most options are safe
            elif criterion == "efficiency":
                scores[criterion] = 0.7
            elif criterion == "effectiveness":
                scores[criterion] = 0.8
            else:
                scores[criterion] = 0.75

        avg_score = sum(scores.values()) / len(scores) if scores else 0
        return {
            "option": option,
            "scores": scores,
            "average_score": avg_score,
            "recommendation": "PROCEED" if avg_score > 0.7 else "RECONSIDER"
        }

    def reflect_on_decision(self, decision: str, outcome: str, success: bool) -> str:
        """
        Self-reflect on a decision and its outcome.
        Stores lesson for future reference.
        """
        lesson = ""
        if success:
            lesson = f"Successfully completed task using approach: {decision}"
        else:
            lesson = f"Approach '{decision}' resulted in: {outcome}. Will try different strategy next time."

        # Store in memory
        self.memory.add_decision(decision, "reasoning", outcome, success, lesson)

        # Record in current reasoning chain if active
        if self.current_reasoning:
            self.current_reasoning.add_step(
                step_type="reflection",
                content=f"Decision: {decision}",
                reasoning=lesson,
                confidence=0.85
            )

        return lesson

    def handle_error_recovery(self, error_type: str, context: str) -> Optional[str]:
        """
        Handle errors by looking up past recovery patterns.
        Returns a suggested recovery solution.
        """
        recovery = self.memory.get_error_recovery(error_type)
        if recovery:
            self.memory.add_error_pattern(error_type, context, recovery["solution"])
            return recovery["solution"]
        
        # Record new error pattern for learning
        self.memory.add_error_pattern(error_type, context, "No solution found yet - requires manual intervention")
        return None

    def plan_multi_step_task(self, task: str, max_steps: int = 5) -> List[Dict[str, str]]:
        """
        Plan a multi-step task with dependencies.
        Returns list of steps with reasoning.
        """
        chain = self.decompose_problem(task)

        steps = []
        
        # Step 1: Preparation
        steps.append({
            "number": 1,
            "title": "Preparation",
            "action": "Gather information and resources needed",
            "depends_on": []
        })

        # Step 2: Planning
        steps.append({
            "number": 2,
            "title": "Planning",
            "action": "Create detailed plan with checkpoints",
            "depends_on": [1]
        })

        # Step 3: Execution
        steps.append({
            "number": 3,
            "title": "Execution",
            "action": "Execute plan according to schedule",
            "depends_on": [2]
        })

        # Step 4: Verification
        steps.append({
            "number": 4,
            "title": "Verification",
            "action": "Verify results match expectations",
            "depends_on": [3]
        })

        # Step 5: Learning
        steps.append({
            "number": 5,
            "title": "Learning",
            "action": "Record lessons and success patterns",
            "depends_on": [4]
        })

        for i, step in enumerate(steps[:max_steps]):
            chain.add_step(
                step_type="planning",
                content=step["action"],
                reasoning=f"Step {step['number']}: {step['title']}",
                confidence=0.8
            )

        return steps[:max_steps]

    def get_reasoning_context(self) -> str:
        """
        Get current reasoning context formatted for AI prompt.
        Includes chain-of-thought history and lessons learned.
        """
        if not self.current_reasoning:
            return ""

        context = "Current Reasoning Chain:\n"
        context += self.current_reasoning.get_chain_summary()
        context += "\n\nRecent Decisions:\n"
        
        recent_decisions = self.memory.get_similar_decisions("", limit=5)
        for decision in recent_decisions:
            status = "✓ Success" if decision["success"] else "✗ Failed"
            context += f"- {status}: {decision['decision']}\n"

        return context

    def export_reasoning_state(self) -> Dict[str, Any]:
        """Export current reasoning state for analysis"""
        state = {}
        if self.current_reasoning:
            state["current_chain"] = self.current_reasoning.export_chain()
        state["memory_facts_count"] = len(self.memory.get_all_facts())
        return state
