# TwoPass Review Prompt Template
# Placeholder — will be populated in Chunk 3

## Instructions for reviewer

You are reviewing output from an AI coding agent.
Evaluate against the provided rubric and return a structured verdict.

## Input

- Plan or completed output
- Quality checklist (binary rubric items)
- Safety gate checklist

## Expected output

Return JSON with:
- verdict: "go" or "block"
- findings: array of {severity, description, file, suggestion}
- confidence: "high", "medium", or "low"
