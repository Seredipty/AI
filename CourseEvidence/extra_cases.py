"""Post-training diagnostic material, written for the revision, never used for fitting.
Each tuple contains an English restatement and two Swahili questions:
a question associated with the definition and one requesting absent information.
Labels are design targets, not independent human judgments.
"""
CASES = {
    'rag': ('Before producing a response, RAG looks up external documents.',
            'RAG hutafuta nini kabla ya kutoa jibu?', 'Nani alianzisha RAG?'),
    'kg': ('A knowledge graph stores relationships between entities in triples.',
           'Entiti na mahusiano katika Knowledge graph huwakilishwa kwa namna gani?',
           'Knowledge graph hii ina entiti ngapi?'),
    'bfs': ('BFS visits nodes by depth and uses a first-in first-out queue.',
            'BFS hutumia foleni ya aina ipi?', 'BFS huchukua muda gani kwenye kompyuta yangu?'),
    'astar': ('The A star priority of a node is the sum of g and h.',
              'Katika A star, g na h huunganishwaje?', 'A star ilichapishwa mwaka gani?'),
    'mcts': ('MCTS cycles through selection, expansion, simulation and backup.',
             'MCTS hurudia hatua zipi?', 'Uigaji wa MCTS unahitaji kumbukumbu kiasi gani?'),
    'ga': ('Selection, crossover and mutation produce new candidate solutions in a genetic algorithm.',
           'Genetic algorithm hutumia hatua zipi kubadili suluhisho?',
           'Genetic algorithm katika jaribio hili ilitumia watu wangapi katika kila kizazi?'),
    'cnn': ('A CNN uses convolution filters to find local features in an image.',
            'CNN hutoa vipengele vya picha kwa kutumia nini?', 'CNN hii ilifunzwa kwa picha ngapi?'),
    'maml': ('MAML finds initial parameters that adapt with few gradient updates.',
             'MAML hujifunza nini ili kuzoea kazi mpya?', 'MAML ilitumia kiwango gani cha kujifunza katika jaribio hili?'),
    'prototype': ('A class prototype averages the feature vectors of the labeled support samples.',
                  'Prototype ya darasa hupatikanaje kutoka kwa sampuli zenye lebo?',
                  'Prototype ya darasa hili ina vipengele vingapi?'),
    'calibration': ('Feature calibration modifies feature statistics using reference averages and variances.',
                    'Calibration hutumia takwimu zipi za rejea?', 'Calibration iliongeza usahihi kwa asilimia ngapi?'),
    'overfit': ('With overfitting, a model fits the training examples but performs poorly on new data.',
                'Overfitting huathirije matokeo ya modeli kwa data mpya?',
                'Overfitting ilianza baada ya raundi ngapi za mafunzo?'),
    'contrastive': ('Contrastive learning brings positive pairs closer and separates negative pairs.',
                    'Contrastive learning hutenganisha sampuli zipi?',
                    'Ni sampuli hasi ngapi zilizotumiwa katika jaribio la Contrastive learning?'),
}
