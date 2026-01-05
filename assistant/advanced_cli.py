"""
Advanced CLI Commands - Expose the enhanced AI brain capabilities
Includes: deep reasoning, code generation, task planning, memory management
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .config import AssistantConfig
from .ai_brain_v2 import EnhancedAIBrain, think_and_act
from .memory_system import MemorySystem


class AdvancedCLI:
    """Commands for advanced reasoning, learning, and code generation"""

    def __init__(self, cfg: AssistantConfig):
        self.cfg = cfg
        self.brain = EnhancedAIBrain(cfg)
        self.memory = MemorySystem()

    def cmd_think_deep(self, problem: str) -> str:
        """
        Deep reasoning about a problem.
        Usage: think-deep "Your complex problem here"
        
        Shows:
        - Problem decomposition
        - Multiple solution approaches
        - Evaluation of each option
        - Recommended solution with reasoning
        """
        reasoning = self.brain.think_deeply(problem, use_reasoning=True)
        return f"Deep Reasoning Analysis:\n{reasoning}"

    def cmd_plan_task(self, task: str, max_steps: int = 5) -> str:
        """
        Create a detailed multi-step plan for a task.
        Usage: plan-task "Your task here" [max_steps]
        
        Returns:
        - Step-by-step breakdown
        - Dependencies between steps
        - Reasoning for each step
        - Time estimates
        """
        plan = self.brain.plan_task(task, max_steps)
        
        output = f"Task Plan: {plan['task']}\n"
        output += f"Total Steps: {plan['total_steps']}\n\n"
        
        for step in plan['steps']:
            output += f"Step {step['number']}: {step['title']}\n"
            output += f"  Action: {step['action']}\n"
            output += f"  Depends on: {step['depends_on'] or 'Nothing'}\n\n"
        
        return output

    def cmd_generate_code(self, prompt: str, language: str = "python", context: str = "") -> str:
        """
        Generate code for any programming task.
        Usage: generate-code "prompt" [language] [--context "why"]
        
        Features:
        - Generates code in ANY language
        - Safety validation with override option
        - Code quality review
        - Syntax checking
        
        Examples:
        - generate-code "create a REST API endpoint"
        - generate-code "parse JSON and extract data" javascript
        - generate-code "scan ports" python --context "authorized penetration test"
        """
        result = self.brain.generate_code(prompt, language, context)
        
        output = f"Code Generation for {language.upper()}\n"
        output += f"{'='*50}\n\n"
        
        if result.get("violations"):
            output += "⚠️  SAFETY CONCERNS:\n"
            for violation in result["violations"]:
                output += f"  - {violation}\n"
            output += f"\nTo override: Re-run with --allow-unsafe\n\n"
        
        if result.get("warnings"):
            output += "⚠️  WARNINGS:\n"
            for warning in result["warnings"]:
                output += f"  - {warning}\n\n"
        
        if result.get("code"):
            output += f"Generated Code:\n{result['code']}\n"
            
            if result.get("review"):
                review = result["review"]
                output += f"\nCode Quality Score: {review['score']}/100\n"
                if review["issues"]:
                    output += "Issues:\n"
                    for issue in review["issues"]:
                        output += f"  - {issue}\n"
        
        output += f"\nSafe to execute: {result.get('can_execute', False)}\n"
        return output

    def cmd_learn_fact(self, fact: str, category: str = "general", confidence: float = 0.8) -> str:
        """
        Teach the assistant a fact for long-term memory.
        Usage: learn-fact "what you want to remember" [category] [confidence]
        
        Examples:
        - learn-fact "The capital of France is Paris" geography
        - learn-fact "User prefers Python over JavaScript" preferences
        """
        fact_id = self.memory.add_fact(fact, category, confidence)
        if fact_id > 0:
            return f"✓ Learned: {fact}\n  Category: {category}\n  Confidence: {confidence}"
        else:
            return f"✓ Updated: {fact} (already known)"

    def cmd_memory_list(self, category: Optional[str] = None) -> str:
        """
        List all learned facts.
        Usage: memory-list [category]
        """
        facts = self.memory.get_all_facts(category)
        
        if not facts:
            return "No facts learned yet."
        
        output = f"Learned Facts ({len(facts)} total):\n"
        output += "="*50 + "\n"
        
        for fact in sorted(facts, key=lambda x: x["access_count"], reverse=True):
            output += f"\n[{fact['category'].upper()}] (confidence: {fact['confidence']})\n"
            output += f"  {fact['fact']}\n"
            output += f"  (accessed {fact['access_count']} times)\n"
        
        return output

    def cmd_memory_export(self, output_path: str = ".assistant/memory_export.json") -> str:
        """
        Export all memory for backup or analysis.
        Usage: memory-export [path]
        """
        self.brain.export_learning(output_path)
        return f"✓ Memory exported to: {output_path}"

    def cmd_memory_summary(self) -> str:
        """
        Get summary of all learned information.
        Usage: memory-summary
        """
        summary = self.brain.get_memory_summary()
        
        output = "Memory Summary:\n"
        output += "="*50 + "\n\n"
        output += f"Total Facts: {summary['total_facts']}\n"
        output += f"\nKnowledge Base:\n{summary['knowledge_summary']}\n\n"
        output += f"Short-term Context: {len(summary['short_term_context'])} messages\n"
        output += f"Working Context: {len(summary['working_context'])} active items\n"
        
        return output

    def cmd_recover_from_error(self, error_type: str, context: str) -> str:
        """
        Get suggested recovery from a known error type.
        Usage: recover-from-error "error_type" "context"
        """
        recovery = self.brain.recover_from_error(error_type, context)
        
        if recovery:
            return f"Suggested Recovery:\n{recovery}"
        else:
            return f"No known recovery for '{error_type}' yet. This pattern will be learned."

    def cmd_generate_template(self, language: str, pattern: str) -> str:
        """
        Get code template for common patterns.
        Usage: template "language" "pattern"
        
        Patterns:
        - function: Basic function template
        - class: Class definition template
        - api_call: HTTP API call
        - exception_handling: Try/except pattern
        """
        template = self.brain.code_generator.get_template(language, pattern)
        return f"Template for {language} - {pattern}:\n{template}"

    def cmd_review_code(self, code: str) -> str:
        """
        Review code quality and get suggestions.
        Usage: review-code <code>
        """
        review = self.brain.code_reviewer.review(code)
        
        output = f"Code Review for {review['language']}\n"
        output += "="*50 + "\n"
        output += f"Quality Score: {review['score']}/100\n\n"
        
        if review["issues"]:
            output += "Issues Found:\n"
            for issue in review["issues"]:
                output += f"  ✗ {issue}\n"
        
        if review["suggestions"]:
            output += "\nSuggestions:\n"
            for suggestion in review["suggestions"]:
                output += f"  • {suggestion}\n"
        
        if not review["issues"] and not review["suggestions"]:
            output += "No issues found! Code looks good.\n"
        
        return output
