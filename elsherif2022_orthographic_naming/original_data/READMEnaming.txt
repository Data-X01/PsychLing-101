##ELSHERIF ET AL. (2019b) DATASETS

Provided here are the dataset for the word and pseudoword naming afor words and pseudowords in the control group. 
The data here are the raw data and the analyses were cleaned using the script 01Maskedprimingnaming.R. 
A full overview of the data preparation and cleaning is provided in the manuscript. For this experiment, we only assessed
RT for which the participant gave the correct response.
Also, the PCA values came from the FA_input_control.csv. 
These results were standardised to make them similar across tasks and these individual differences scores
are from the project:  Do dyslexia and stuttering share a processing deficit? 
n the Dyslexiastammermaster.csv. 
Please read the readme.txt for full description.

PCA Key (File name = FA_input_controlzscore.csv):
Subject = participant number 
Zvocab = The standard score for vocabulary (see manuscript for more information)
CTOPP_phoneme_elision = Comprehensive Test of Phonological Processing accuracy
Zmemory = The standard score for memory (see manuscript for more information)
Phoneme_reversal_acc = Participant's accuracy for phoneme reversal
ZReadingFluency = The standard score for reading fluency (see manuscript for more information)
TIWRE= participant's accuracy to read irregular words in test of word reading efficiency
Spelling= participant's accuracy to correctly spell words
GSRT = participant's accuracy to correctly answer questions based on comprehension in Gray Silent Reading Test
ZPrintexposure = The standard score for print exposure (see manuscript for more information)
LD_Stroop = participant's inverse efficiency score (see manuscript for more information)
to correctly merge font colour and word
Naming_Stroop = participant's inverse efficiency score (see manuscript for more information)
to name font colour, not the word
Raven = participant's accuracy to correctly answer questions based on non-verbal intelligence in Raven's standard matrices

Experiment Key (File name = namingmaster.csv):
Subject = subject number
Phonological_precision= Values for the PCA component that defines phonological precision
Orthographic_precision= Values for the PCA component that defines orthographic precision
Semantic_coherence = Values for the PCA component that defines semantic coherence
Block_no = block number
NHD = Neighbourhood density of the prime and target (1 = Dense vs. 0 = Sparse)
P_block = paired block
prime = prime word/pseudoword
targetype = the lexicality type of the target (1 = Word vs. 0 = Pseudoword)
primetype = the lexicality type of the prime (1 = Word vs. 0 = Pseudoword)
relatedness = whether the prime is related or not to the target (1 = Related vs. 0 = Unrelated)
target = target word or pseudoword
accuracy = Coding of the participant's response on the target trial (0 = incorrect vs. 1 = correct)
RT = naming latencies on the target trial
trial_no = trial number for that specific target with respect to paired block
TrialList = Trial number for each specific item
item = Target unique number
Removal = the removal of this item as a result of having accuracy below 50%
Placing people in high and low groups for each PCA was completed in R