from elasticsearch_dsl import analyzer, char_filter


# Custom analyzer with better replacement and no stopword removal.
# Surrounding brackets and trailing punctuation are removed since we are
# using a whitespace tokenizer.
# Also converts dashes to simple dash for casrn matching.

better_pattern = r'(?!\w)[(]|[.,);:](?!\w)'
dash_pattern = r'—|\u2010|\u2011|\u2012|\u2013|\u2014|\u2015|\u2212'

better_filter = char_filter(
    'better_filter',
    type = 'pattern_replace',
    pattern = better_pattern,
    replacement = ''
)

dash_filter = char_filter(
    'dash_filter',
    type = 'pattern_replace',
    pattern = dash_pattern,
    replacement = '-'
)

better_analyzer = analyzer(
    'better_analyzer',
    tokenizer = 'whitespace',
    filter = ['lowercase', 'snowball'],
    char_filter = [better_filter, dash_filter, 'html_strip']
)
