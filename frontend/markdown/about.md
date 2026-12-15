### Overview

### Background

### Development of the NLP Model

#### Step 1:

#### Step 2:

### Technical Details

Corpus of 800 articles

80:20 split into train and test sets

Custom [spaCy](https://spacy.io/) model trained from scratch with [tok2vec](https://spacy.io/api/tok2vec) and [ner](https://spacy.io/api/entityrecognizer) components

### Performance

Performance metrics for the test set averaged across all 18 labels:

- Precision: 0.836
- Recall: 0.821
- F1-score: 0.828
