# Language evaluation data: sources and licenses

`lang_eval.jsonl` contains 200 labeled sentences (100 ky, 50 ru, 30 kk, 20 en).
The labels identify the source language, not a human rating of TilKit's
prediction. 194 sentences reproduce the original `# text =` lines of the
following Universal Dependencies test treebanks (first unique nonempty
sentences in source order). Text has not been reworded; JSON escaping and
language/provenance fields have been added. The exact source blob SHA and
sentence ID are recorded per row. The remaining six Kyrgyz sentences were
provided by the project initiator in the beta 4 issue/specification, for
regression testing.

| Source / attribution | Text count | License |
|---|---:|---|
| [UD Kyrgyz-KTMU](https://github.com/UniversalDependencies/UD_Kyrgyz-KTMU), İbrahim Benli and treebank contributors; acknowledgment: Assoc. Prof. Bakyt Sharshembaev. [Source file](https://github.com/UniversalDependencies/UD_Kyrgyz-KTMU/blob/master/ky_ktmu-ud-test.conllu) | 94 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [UD Russian-PUD](https://github.com/UniversalDependencies/UD_Russian-PUD), PUD/CoNLL 2017, DFKI translators, Google and UD contributors. [Source file](https://github.com/UniversalDependencies/UD_Russian-PUD/blob/master/ru_pud-ud-test.conllu) | 50 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [UD Kazakh-KTB](https://github.com/UniversalDependencies/UD_Kazakh-KTB), Aibek Makazhanov, Jonathan North Washington, Francis Tyers and contributors. See Tyers & Washington (2015), *Towards a Free/Open-source Universal-dependency Treebank for Kazakh*; Makazhanov et al. (2015), *Syntactic Annotation of Kazakh*. [Source file](https://github.com/UniversalDependencies/UD_Kazakh-KTB/blob/master/kk_ktb-ud-test.conllu) | 30 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [UD English-PUD](https://github.com/UniversalDependencies/UD_English-PUD), PUD/CoNLL 2017, DFKI, Google and UD contributors. [Source file](https://github.com/UniversalDependencies/UD_English-PUD/blob/master/en_pud-ud-test.conllu) | 20 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| Six user-provided regression examples, TilKit beta 4 specification | 6 | User-provided text for regression testing; no third-party license inferred |

See each linked upstream README and contributor/attribution section for the
original source credits. CC BY-SA text retains its respective upstream license;
the MIT source-code license does **not** cover those texts. Do not strip
attribution. These evaluation fixtures are not a bundled training corpus.

`lang_smoke_authored.jsonl` is an additional 200-example AI-assisted authored
smoke set, including the six user-specified examples. It is not an independent
human-reviewed corpus and is not used for the headline evaluation score.
Neither fixture is a statistically representative or independently held-out
assessment: the heuristics were adjusted during beta 4 development. Native
speakers should construct and label a new blind, diverse evaluation set.
