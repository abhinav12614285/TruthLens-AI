# Data and results

## Dataset preparation

The current pipeline combines Fake.csv and True.csv, joins titles and article
text where available, removes empty or invalid records, strips known source
clues and removes duplicate or conflicting texts. It creates stratified
70/15/15 splits using a fixed random seed.

The checked-in pipeline report records 44,898 input rows and 39,100 cleaned
rows. The split counts are 27,368 training, 5,866 validation and 5,866 test.
These figures describe the existing run. Re-run the pipeline before reporting
new results. The exact-text overlap check found no shared texts across splits.
Near duplicates and shared events can still occur.

The raw file provenance and licence have not been documented here. Record the
original download URL, version, licence and any redistribution restrictions
before submission. The source column currently uses the available subject
field, which may not identify the publisher.

## Evaluation

The prediction evaluator reports accuracy, precision, recall, F1 and a
confusion matrix with fake as the positive class. For full-system evaluation,
supported and contradicted verdicts are scored against the claim label.
Unverified verdicts are abstentions. Failed, partial and unavailable responses
are counted separately. Report coverage alongside metrics on decided claims
and the correct fraction across all claims.

No full-system score has been measured for the current project. Style scores
describe the classifier's learned patterns and do not establish factual truth.
Review error rows and record the changes before comparing two evaluation runs.

## Fresh claims

Collect 100 recent English claims from fact-check publishers and review each
source, rating, date and claim wording. Keep the reviewed set out of training.
Mixed ratings require a human decision and should be excluded from binary
scoring when ambiguous. See the fresh test set README for commands.
