# Presentation content

## 1. TruthLens AI

An English news and claim analysis application that separates writing style
from factual evidence.

## 2. Data preparation

The existing run cleaned 44,898 articles to 39,100. The stratified split
contains 27,368 training, 5,866 validation and 5,866 test articles.
Exact text overlap was zero across splits.

## 3. System design

Streamlit sends text or a URL to FastAPI. The API extracts article text,
calls the style and fact-checking modules, and combines their outputs.
The user sees the evidence, sources and explanation.

## 4. Evaluation

Show accuracy, precision, recall and F1 alongside the confusion matrix.
For the full system, also show coverage, abstentions and unavailable requests.
Insert measured results from the evaluation run when available.

## 5. Demonstration

Show text submission, URL extraction, evidence links and an unverified result.
Use the labeled preview specimens if live modules are unavailable.

## 6. Limitations and next steps

Style alone cannot establish truth. Fresh-claim review, full-system testing,
five-user feedback and deployment verification remain open until completed.
