# Error analysis on the first 100 claims

False SUPPORTS = gold REFUTES but the system said SUPPORTS (too trusting). False REFUTES = gold SUPPORTS but the system said REFUTES (too strict). Judges and the jury give one verdict per debate (2 per claim), baselines one per claim.

## Errors per system

| System | Items | Errors | False SUPPORTS | False REFUTES | Invalid |
|---|---|---|---|---|---|
| judge_gemini | 200 | 7 | 0 | 7 | 0 |
| judge_gpt_oss | 200 | 12 | 0 | 12 | 0 |
| judge_qwen | 200 | 9 | 0 | 9 | 0 |
| jury | 200 | 9 | 0 | 9 | 0 |
| B1_gemini | 100 | 13 | 5 | 8 | 0 |
| B2_gemini | 100 | 4 | 2 | 2 | 0 |
| B1_gpt_oss | 100 | 14 | 3 | 11 | 0 |
| B2_gpt_oss | 100 | 2 | 0 | 2 | 0 |
| B1_qwen | 100 | 18 | 8 | 10 | 0 |
| B2_qwen | 100 | 6 | 5 | 1 | 0 |
| B3_no_fever | 100 | 6 | 3 | 3 | 0 |
| B3_with_fever | 100 | 1 | 0 | 1 | 0 |

## Debate judge vs the same model alone with the evidence (B2)

Every debate is paired with the B2 answer of the same model on the same claim.

| Model | Only debate right (B2 said false SUPPORTS) | Only debate right (B2 said false REFUTES) | Only B2 right (judge said false SUPPORTS) | Only B2 right (judge said false REFUTES) | Both wrong |
|---|---|---|---|---|---|
| gemini | 4 | 1 | 0 | 4 | 3 |
| gpt_oss | 0 | 0 | 0 | 8 | 4 |
| qwen | 10 | 0 | 0 | 7 | 2 |

## Wrong verdicts: who argued the side that persuaded the judge

| Judge | gemini argued the wrong side | gpt_oss argued the wrong side |
|---|---|---|
| gemini | 4 | 3 |
| gpt_oss | 7 | 5 |
| qwen | 4 | 5 |

## Hard claims (18)

Claims where at least one system that saw the evidence was wrong (B1 left out). For judges, the debate is given as which model argued PRO.

| Claim | Gold | Evidence (start) | Wrong systems |
|---|---|---|---|
| Islamabad has fifteen universities. | SUPPORTS | The city is home to sixteen universities, including the Quaid-e-Azam University and NUST. | 12: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B2_gemini, B2_gpt_oss, B2_qwen, B3_no_fever, B3_with_fever |
| UNESCO's City of Literature program was launched in May of 2004. | SUPPORTS | UNESCO's City of Literature program is part of its Creative Cities Network which was launched in 200 | 10: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B2_gemini, B2_gpt_oss |
| Rupert Murdoch is the Chairman of News Corporation. | SUPPORTS | Murdoch thus had full control as Chairman and CEO of global media holding company News Corporation,  | 8: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro) |
| Sausage Party was directed by two men. | SUPPORTS | Sausage Party is a 2016 adult computer-animated comedy film directed by Greg Tiernan and Conrad Vern / Conrad Vernon (born July 11, 1968) is an American director, storyboard artist, writer, and voice act | 4: judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gpt_oss_pro) |
| Humphrey Bogart does acting. | SUPPORTS | Humphrey DeForest Bogart ([ˈboʊgɑrt] December 25, 1899January 14, 1957) was an American screen and s / Bogart began acting in 1921 after a hitch in the U.S. Navy in World War I and little success in vari | 4: judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gpt_oss (gpt_oss_pro), jury (gemini_pro) |
| Parkinson's disease has afflicted Davis Phinney. | SUPPORTS | People with parkinsonism who have increased the public's awareness of the condition include actor Mi | 3: judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), jury (gpt_oss_pro) |
| See You on the Other Side was involved with a cinematic production team. | REFUTES | The album is best known for the involvement of renowned production team 'The Matrix', best known for | 3: B2_gemini, B2_qwen, B3_no_fever |
| Quay had its first public showing at a nonprofit movie theater. | SUPPORTS | The film premiered at the Film Forum theatre in New York City on 19 August 2015. / Film Forum is a nonprofit movie theater at 209 West Houston Street in Hudson Square, Manhattan. | 2: judge_gpt_oss (gemini_pro), judge_gpt_oss (gpt_oss_pro) |
| A.J. Styles is a heavyweight. | SUPPORTS | While in TNA, Styles held the NWA World Heavyweight Championship three times and the TNA World Heavy / In 2014, he signed with New Japan Pro-Wrestling (NJPW) and won the IWGP Heavyweight Championship in  | 1: judge_qwen (gemini_pro) |
| Antigua and Barbuda was named in honor of Christopher Columbus. | REFUTES | The country's name was given by Christopher Columbus in 1493 after discovering the island, in honor  | 1: B2_gemini |
| Jake Gyllenhaal had been signed to star in Jarhead but withdrew before production could begin. | REFUTES | Jarhead is a 2005 American biographical war drama film based on U.S. Marine Anthony Swofford's 2003  | 1: B2_qwen |
| The Republic of China and the People's Republic of China claim to be the official governments of China. | REFUTES | Governed by the Communist Party of China, it exercises jurisdiction over 22 provinces, five autonomo / The Communist Party of China (CPC) is the founding and ruling political party of the People's Republ | 1: B2_qwen |
| Bonaire was excluded from the Netherlands Antilles until 2010. | REFUTES | Bonaire was part of the Netherlands Antilles until the country's dissolution in 2010, when the islan | 1: B2_qwen |
| The New England Patriots lost five Super Bowls. | REFUTES | The team owns the record for most Super Bowls reached (seven) and won (five) by a head coach–quarter | 1: B2_qwen |
| John Perry Barlow is still a member of the Grateful Dead. | REFUTES | The other official members of the band are Tom Constanten (keyboards; 1968–1970), John Perry Barlow  | 1: B3_no_fever |
| Joe Walsh was inducted in 2001. | SUPPORTS | As a member of the Eagles, Walsh was inducted into the Rock and Roll Hall of Fame in 1998, and into  | 1: B3_no_fever |
| The Cretaceous is an event. | REFUTES | The Cretaceous ([pronkrᵻˈteɪʃəs],) is a geologic period and system that spans 79 million years from  / It is the last period of the Mesozoic Era. | 1: B3_no_fever |
| Quay premiered in the 2010s. | SUPPORTS | The film premiered at the Film Forum theatre in New York City on 19 August 2015. | 1: B3_no_fever |
