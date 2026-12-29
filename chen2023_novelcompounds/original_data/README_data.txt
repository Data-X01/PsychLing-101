study1_data_novel_compound_diathesis.csv contains participants' interpretation data and single word features (study 1).
study2_data_novel_compound_diathesis.csv contains participants' interpretation data, interpretation time data, and single word features (study 2).

participant_anon: anonymized participant ID	

word: novel noun-noun compound word

agentivity: the likelihood of a noun being the agent over the likelihood of being the patient/theme in a sentence. "low": modifier's agentivity is lower compared to head's agentivity; "high": modifier's agentivity is higher compared to head's agentivity

response: participant's choices in study 1 and study 2. "0" corresponds to "[head] that is managed by [modifier]"; "1" corresponds to "[head] that focuses on [modifier]". "no sensible interpretation" refers to the corresponding choice. If the response was "other", the specific answer is included (e.g. "a movement that aircrafts make"). "no sensible interpretation" and "other" were removed from the dataset of study 2.

IT: interpretation time (ms) of study 2 (including IT removed for data analysis of study 2)

modifier: the modifier in the novel noun-noun compound word

head: the head in the novel noun-noun compound word	

modifier_length: word length of the modifier

modifier_log_freq: log frequency of the modifier

modifier_bigram: letter bigram frequency of the modifier

head_length: word length of the head

head_log_freq: log frequency of the head

head_bigram: letter bigram frequency of the head

freq_sum: sum of modifier's and head's word frequencies	

length_sum: sum of modifier's and head's word lengths	

bigram_sum: sum of modifier's and head's letter bigram frequencies	

w2v_sim: w2v similarity between modifier and head
